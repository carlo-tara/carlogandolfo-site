"""carlogandolfo.it — renderer dinamico (Flask + SQLite read-only).

Struttura (templates) separata dal contenuto (site.db, generato da
scripts/build.py da content/) dentro l'unità di deploy dist/ — tutto ciò che
viene pubblicato vive lì. Connessione SQLite riusata per worker gunicorn.

Comportamento che era di nginx, ora in app (edge CDN a perdere):
  - /x/index.html e /x.html -> 301 -> /x/   (strict_slashes copre /x -> /x/)
  - www -> apice
  - header di sicurezza + Cache-Control per layer (HTML/asset legacy/hashed)
"""
import json
import os
import sqlite3
from pathlib import Path

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from werkzeug.exceptions import HTTPException
from werkzeug.routing import BuildError

# Il server vive in dist/app/, quindi ROOT (=parents[1]) è la radice del sito
# pubblicato sia in dev sia in Docker (/srv/site): nessun env obbligatorio.
ROOT = Path(__file__).resolve().parents[1]
DB_PATH = os.environ.get("SITE_DB", str(ROOT / "site.db"))
STATIC = os.environ.get("SITE_STATIC", str(ROOT / "static"))
CANONICAL_HOST = os.environ.get("CANONICAL_HOST", "carlogandolfo.it")
MONTHS = {1: "gennaio", 2: "febbraio", 3: "marzo", 4: "aprile", 5: "maggio",
          6: "giugno", 7: "luglio", 8: "agosto", 9: "settembre", 10: "ottobre",
          11: "novembre", 12: "dicembre"}

app = Flask(__name__, template_folder=str(ROOT / "app" / "templates"),
             static_folder=STATIC, static_url_path="/static")

_db = None
_cache = {}


def fmt_data(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m]} {y}"


def get_db():
    global _db
    if _db is None:
        _db = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, check_same_thread=False)
        _db.row_factory = sqlite3.Row
    return _db


def settings():
    s = _cache.get("settings")
    if s is None:
        row = get_db().execute("SELECT data FROM settings WHERE key='global'").fetchone()
        s = json.loads(row["data"])
        _cache["settings"] = s
    return s


@app.context_processor
def inject_asset():
    """Manifest dei nomi content-hash: asset('styles.css') -> URL versionato."""
    mp = _cache.get("manifest")
    if mp is None:
        f = Path(STATIC) / "manifest.json"
        mp = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        _cache["manifest"] = mp

    def asset(path):
        h = mp.get(path)
        return url_for("static", filename=h) if h else path
    return {"asset": asset}


def _sub_tokens(obj, ctx):
    if isinstance(obj, str):
        for k, v in ctx.items():
            obj = obj.replace("{" + k + "}", v)
        return obj
    if isinstance(obj, dict):
        return {k: _sub_tokens(v, ctx) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sub_tokens(v, ctx) for v in obj]
    return obj


def load_doc(slug):
    row = get_db().execute(
        "SELECT * FROM docs WHERE slug = ? AND status = 'published'", (slug,)).fetchone()
    if not row:
        return None
    doc = dict(row)
    doc["blocks"] = json.loads(doc["blocks"])
    doc["meta"] = json.loads(doc["meta"])
    doc["ld"] = json.loads(doc["ld"]) if doc["ld"] else None
    doc["stub"] = bool(doc["stub"])
    return doc


def articles_listed():
    rows = get_db().execute(
        """SELECT slug, published_at, stub,
                  replace(json_extract(meta,'$.title'), ' | Carlo Gandolfo', '') AS title,
                  json_extract(meta,'$.description') AS description,
                  json_extract(meta,'$.series.code') AS code
           FROM docs WHERE kind='article' AND status='published'
           ORDER BY published_at DESC""").fetchall()
    out = [dict(r) for r in rows]
    for d in out:
        d["data_fmt"] = fmt_data(d["published_at"])
    return out


def serie_for(doc):
    name = (doc["meta"].get("series") or {}).get("name")
    if not name:
        return []
    rows = get_db().execute(
        """SELECT slug, published_at, stub,
                  json_extract(meta,'$.series.code') AS code,
                  replace(json_extract(meta,'$.title'), ' | Carlo Gandolfo', '') AS title,
                  json_extract(meta,'$.description') AS description
           FROM docs
           WHERE kind='article' AND status='published'
             AND json_extract(meta,'$.series.name') = ? AND slug != ?
           ORDER BY published_at ASC""", (name, doc["slug"])).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["stub"] = bool(d["stub"])
        d["data_fmt"] = fmt_data(d["published_at"])
        out.append(d)
    return out


def render_doc(slug):
    doc = load_doc(slug)
    if doc is None:
        abort(404)
    st = settings()
    arts = articles_listed()
    y, m, d = (int(x) for x in (doc["published_at"] or "2026-01-01").split("-"))
    ctx = {"n_pubblicati": str(len(arts)),
           "n_serie": str(sum(1 for a in arts if a["code"])),
           "data_ultimo": (arts[0]["data_fmt"] if arts else ""),
           "data_pub": f"{d} {MONTHS[m]} {y}"}
    doc = _sub_tokens(doc, ctx)
    arts = _sub_tokens(arts, ctx)
    meta = doc["meta"]
    path = "/" if doc["kind"] == "home" or not slug else f"/{slug}/"
    return render_template(
        {"article": "article.html", "listing": "listing.html"}.get(doc["kind"], "page.html"),
        site=st["site"], person=st["person"], nav=st["nav"], footer=st["footer"],
        doc=doc, meta=meta, path=path, base=st["site"]["url"] + path,
        body_class=doc.get("body_class") or "",
        use_app_js=slug == "contatto",
        serie=_sub_tokens(serie_for(doc), ctx) if doc["kind"] == "article" else [],
        articles=arts)


@app.route("/")
def home():
    return render_doc("")


@app.route("/<slug>/")
def page(slug):
    return render_doc(slug)


@app.route("/robots.txt")
def robots():
    return send_from_directory(ROOT, "robots.txt", mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap():
    return send_from_directory(ROOT, "sitemap.xml", mimetype="application/xml")


@app.route("/llms.txt")
def llms():
    return send_from_directory(ROOT, "llms.txt", mimetype="text/plain")


@app.route("/assets/<path:name>")
def legacy_assets(name):
    """Fallback: riferimenti /assets/ non content-hashati (cache media)."""
    return send_from_directory(ROOT / "assets", name)


@app.route("/healthz")
def healthz():
    return "ok", 200, {"Cache-Control": "no-store"}


@app.errorhandler(404)
def not_found(_e):
    st = settings()
    meta = {"title": "Pagina non trovata | Carlo Gandolfo",
            "description": st["site"]["description_default"],
            "og": {"type": "website", "image": st["site"]["og_image"],
                   "image_alt": st["site"]["og_image_alt"]},
            "robots": "noindex,follow",
            "twitter": {"card": "summary", "title": "Pagina non trovata", "description": ""}}
    return render_template("404.html", site=st["site"], person=st["person"], nav=st["nav"],
                           footer=st["footer"], path="", body_class="", use_app_js=False,
                           meta=meta, doc={"ld": None, "kind": "page", "slug": "", "published_at": None}), 404


@app.before_request
def canonicalize():
    p = request.path
    if p.endswith("/index.html"):
        return redirect(p[: -len("/index.html")] + "/", code=301)
    if p.endswith(".html"):
        return redirect(p[: -len(".html")] + "/", code=301)
    host = (request.headers.get("X-Forwarded-Host") or request.host).split(":")[0].lower()
    if host.startswith("www."):
        return redirect(f"https://{host[4:]}{p}", code=301)
    if not p.endswith("/") and p != "/":
        bound = app.url_map.bind("x")
        try:
            bound.match(p)              # rotta esistente senza slash: ok cosi'
        except (BuildError, HTTPException):
            try:
                bound.match(p + "/")    # altrimenti 301 alla forma canonica
            except (BuildError, HTTPException):
                return None             # percorso sconosciuto: 404 ordinaria
            return redirect(p + "/", code=301)


@app.after_request
def security(resp):
    p = request.path
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    resp.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    resp.headers.setdefault("Content-Security-Policy",
                            "default-src 'self'; img-src 'self' data:; style-src 'self'; "
                            "script-src 'self'; object-src 'none'; base-uri 'self'; "
                            "form-action 'self'; frame-ancestors 'none'")
    if resp.status_code == 404:
        resp.headers["Cache-Control"] = "no-store"
    elif p.startswith("/static/"):
        resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    elif p.startswith("/assets/"):
        resp.headers["Cache-Control"] = "public, max-age=86400"
    elif resp.status_code == 200:
        resp.headers["Cache-Control"] = "public, max-age=0, s-maxage=3600, stale-while-revalidate=86400"
    return resp


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", "8090")))
