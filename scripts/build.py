"""Build del sito dinamico: content/ -> site.db + dist/ + sitemap/llms + QA gate.

Fonti:  content/settings.global.json, content/pages/*.json, content/articles/*.json,
        content/_ld/<slug>.json (JSON-LD pre-esistente), assets/.
Output: dist/{site.db, static/ (asset content-hashati + manifest), sitemap.xml,
        llms.txt} — dist/ è l'unità di deploy commitata.
Gate:   hal_seo (se importabile) su OGNI pagina published renderizzata via
        test_client: meta<90 o geo/schema != pass => build FAIL. Stub => WARN.
Deterministico: stesso input => stesso db/dist.
"""
import hashlib
import json
import re
import shutil
import sqlite3
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
SITE = ROOT / "dist"  # deploy unit: fonti + output, tutta commitata
STATIC = SITE / "static"  # output generato, spazzato a ogni build
DB = SITE / "site.db"
HAL_SEO = "/var/www/hal_seo"

SCHEMA = """
CREATE TABLE settings (key TEXT PRIMARY KEY, data JSON NOT NULL);
CREATE TABLE docs (
  id INTEGER PRIMARY KEY,
  kind TEXT NOT NULL CHECK (kind IN ('home','page','article','listing')),
  slug TEXT NOT NULL UNIQUE,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','published')),
  sort INTEGER,
  stub INTEGER NOT NULL DEFAULT 0,
  body_class TEXT NOT NULL DEFAULT '',
  published_at TEXT,
  updated_at TEXT,
  blocks JSON NOT NULL,
  meta JSON NOT NULL,
  ld JSON
);
CREATE INDEX idx_docs_pub ON docs(status, kind, published_at);
"""


def sha8(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def minify_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    css = re.sub(r";}", "}", css)
    return css.strip()


def build_assets():
    """Hash asset -> dist/static/, rewrite url() nel css, manifest. Ritorna mappa
    '/assets/<rel>' -> '/static/<hashed>' per il rewriting dei contenuti."""
    if STATIC.exists():
        shutil.rmtree(STATIC)
    (STATIC / "fonts").mkdir(parents=True)
    manifest, rewrite = {}, {}

    for f in sorted((SITE / "assets" / "fonts").glob("*.woff2")):
        h = sha8(f)
        name = f"{f.stem}.{h}.woff2"
        shutil.copy2(f, STATIC / "fonts" / name)
        rewrite[f"/assets/fonts/{f.name}"] = f"/static/fonts/{name}"

    css = (SITE / "assets" / "styles.css").read_text(encoding="utf-8")
    for f in sorted((SITE / "assets" / "fonts").glob("*.woff2")):
        css = css.replace(f"fonts/{f.name}", f"fonts/{f.stem}.{sha8(f)}.woff2")
    css_min = minify_css(css)
    css_hash = hashlib.sha256(css_min.encode()).hexdigest()[:10]
    (STATIC / f"styles.{css_hash}.css").write_text(css_min, encoding="utf-8")
    manifest["styles.css"] = f"styles.{css_hash}.css"

    appjs = (SITE / "assets" / "app.js").read_bytes()
    js_hash = hashlib.sha256(appjs).hexdigest()[:10]
    (STATIC / f"app.{js_hash}.js").write_bytes(appjs)
    manifest["app.js"] = f"app.{js_hash}.js"

    for f in sorted((SITE / "assets").glob("*.jpg")):
        h = sha8(f)
        name = f"{f.stem}.{h}.jpg"
        shutil.copy2(f, STATIC / name)
        manifest[f"/assets/{f.name}"] = name
        rewrite[f"/assets/{f.name}"] = f"/static/{name}"

    (STATIC / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest, rewrite


def apply_rewrites(obj, mapping):
    if isinstance(obj, str):
        for a, b in mapping.items():
            obj = obj.replace(a, b)
        return obj
    if isinstance(obj, dict):
        return {k: apply_rewrites(v, mapping) for k, v in obj.items()}
    if isinstance(obj, list):
        return [apply_rewrites(v, mapping) for v in obj]
    return obj


def gen_ld_article(doc, settings):
    site, person = settings["site"], settings["person"]
    url = site["url"] + "/" + doc["slug"] + "/"
    og = doc["meta"].get("og", {})
    return {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": doc["meta"]["title"].split(" | ")[0],
        "description": doc["meta"]["description"],
        "inLanguage": "it-IT",
        "author": {
            "@type": "Person",
            "name": person["name"],
            "jobTitle": person["jobTitle"],
        },
        "publisher": {
            "@type": "Organization",
            "name": site["name"],
            "url": site["url"],
        },
        "datePublished": doc.get("published_at"),
        "dateModified": doc.get("updated_at"),
        "image": site["url"] + og.get("image", site.get("og_image", "")),
        "mainEntityOfPage": url,
    }


def load_docs():
    docs = []
    for sub in ("pages", "articles"):
        for f in sorted((CONTENT / sub).glob("*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            if d.get("kind") == "home":
                d["slug"] = ""
            docs.append(d)
    return docs


def validate(docs, settings):
    errs, warns = [], []
    slugs = {d["slug"] for d in docs}
    for d in docs:
        m = d.get("meta", {})
        t, desc = m.get("title", ""), m.get("description", "")
        kw = m.get("keyword", "")
        if not t or not desc:
            errs.append(f"{d['slug']}: title/description mancanti")
        if not 10 <= len(t) <= 60:
            warns.append(f"{d['slug']}: title {len(t)} char")
        if not 50 <= len(desc) <= 160:
            warns.append(f"{d['slug']}: description {len(desc)} char")
        if d["kind"] != "home" and not kw:
            warns.append(f"{d['slug']}: keyword mancante")
        if not d.get("blocks"):
            errs.append(f"{d['slug']}: blocks vuoti")
        if d["kind"] == "article" and not d.get("published_at"):
            errs.append(f"{d['slug']}: article senza published_at")
        for href in re.findall(r'href="(/[^"#]*)"', json.dumps(d.get("blocks", []))):
            if (
                href.rstrip("/")
                and href.strip("/") not in slugs
                and not href.startswith("/static")
            ):
                warns.append(f"{d['slug']}: link interno orfano {href}")
    return errs, warns


def gen_sitemap(docs, settings):
    urls = [d for d in docs if d["status"] == "published" and (not d.get("stub"))]
    base = settings["site"]["url"]
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://sitemaps.org/schemas/sitemap/0.9">',
    ]
    for d in urls:
        loc = base + ("/" if d["kind"] == "home" else f"/{d['slug']}/")
        lm = d.get("updated_at") or d.get("published_at") or date.today().isoformat()
        out.append(f"  <url><loc>{loc}</loc><lastmod>{lm}</lastmod></url>")
    out.append("</urlset>\n")
    (SITE / "sitemap.xml").write_text("\n".join(out), encoding="utf-8")


def gen_llms(docs, settings):
    site, person = settings["site"], settings["person"]
    lines = [
        f"# {person['name']} — {site['tagline']}",
        "",
        f"{person['name']}, {person['jobTitle']}: strategia verificata sul campo per PMI e scale-up, Milano e da remoto.",
        "",
        "## Pagine",
        "",
    ]
    for d in docs:
        if (
            d["status"] != "published"
            or d["kind"] in ("article", "listing")
            or d.get("stub")
        ):
            continue
        url = site["url"] + ("/" if d["kind"] == "home" else f"/{d['slug']}/")
        title = d["meta"]["title"].split(" | ")[0]
        lines.append(f"- [{title}]({url})")
    arts = [d for d in docs if d["kind"] == "article" and not d.get("stub")]
    if arts:
        lines += ["", "## Scritti", ""]
        for d in arts:
            url = site["url"] + f"/{d['slug']}/"
            lines.append(f"- [{d['meta']['title'].split(' | ')[0]}]({url})")
    (SITE / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_db(docs, settings):
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    # journal_mode resta DELETE (default): il DB è un artefatto read-only e viene
    # aperto dal server con mode=ro; in WAL la connessione read-only fallisce su
    # filesystem senza i file -wal/-shm (deploy Railway) → 500.
    con.execute(
        "INSERT INTO settings(key,data) VALUES('global',?)",
        (json.dumps(settings, ensure_ascii=False),),
    )
    for i, d in enumerate(docs):
        ld_file = CONTENT / d["meta"].get("schema", "_ld/none")
        ld = (
            json.loads(ld_file.read_text(encoding="utf-8"))
            if ld_file.exists()
            else None
        )
        if ld is None and d["kind"] == "article":
            ld = gen_ld_article(d, settings)
        pub = d.get("published_at") or date.today().isoformat()
        con.execute(
            """INSERT INTO docs(kind,slug,status,sort,stub,body_class,published_at,updated_at,blocks,meta,ld)
               VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (
                d["kind"],
                d["slug"],
                d["status"],
                d.get("sort"),
                1 if d.get("stub") else 0,
                d.get("body_class", ""),
                pub,
                d.get("updated_at") or pub,
                json.dumps(d["blocks"], ensure_ascii=False),
                json.dumps(d["meta"], ensure_ascii=False),
                json.dumps(ld, ensure_ascii=False) if ld else None,
            ),
        )
    con.commit()
    con.close()


def qa_gate():
    # Guardia: il DB è un artefatto read-only committato: se è in WAL (write-version
    # 2 nei byte 18-19 dell'header) SQLite pretende di creare -wal/-shm accanto al
    # file, che il mount read-only del deploy non consente di creare → 500 in produzione.
    if DB.exists():
        hdr = DB.read_bytes()[:20]
        if len(hdr) >= 20 and int.from_bytes(hdr[18:20], "big") == 2:
            print(
                "[gate] CRITICO: dist/site.db è in journal_mode=WAL: rerun del build."
            )
            return False
    if not Path(HAL_SEO).exists():
        print("[gate] hal_seo non disponibile: QA saltato (WARN)")
        return True
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "site_server",
        SITE / "app" / "server.py",
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("QA gate: impossibile caricare dist/app/server.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["site_server"] = mod
    spec.loader.exec_module(mod)
    site_app = mod.app
    if HAL_SEO not in sys.path:
        sys.path.insert(0, HAL_SEO)
    # hal_seo dispatcher: import dinamico perche' il pacchetto 'app' vive in
    # HAL_SEO, aggiunto a sys.path sopra (non e' risolvibile staticamente)
    seo = importlib.import_module("app.server")

    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = con.execute(
        "SELECT slug,stub,meta FROM docs WHERE status='published'"
    ).fetchall()
    robots = (SITE / "robots.txt").read_text()
    llms = (SITE / "llms.txt").read_text()
    client = site_app.test_client()
    site_url = mod.settings()["site"]["url"]
    ok = True
    for slug, stub, meta_json in rows:
        path = "/" if slug == "" else f"/{slug}/"
        r = client.get(path)
        html = r.get_data(as_text=True)
        body = re.sub(
            r"<[^>]+>",
            " ",
            re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.DOTALL),
        )
        meta = json.loads(meta_json)
        mc = seo._TOOLS["meta_check"](
            {
                "title": meta["title"],
                "description": meta["description"],
                "keyword": meta.get("keyword", ""),
                "html": html,
                "body": body,
                "canonical": site_url + path,
                "sitemap": str(SITE / "sitemap.xml"),
            }
        )
        gc = seo._TOOLS["geo_check"](
            {"html": html, "robots_txt": robots, "llms_txt": llms}
        )
        sc = seo._TOOLS["schema_check"]({"html": html})
        tag = (
            "WARN"
            if stub
            else (
                "FAIL"
                if (
                    mc["score"] < 90
                    or gc.get("verdict") == "fail"
                    or sc.get("verdict") == "fail"
                )
                else "ok"
            )
        )
        if tag == "FAIL":
            ok = False
        print(
            f"[gate] {tag:4s} {path:35s} meta={mc['score']} geo={gc.get('verdict')} schema={sc.get('verdict')}"
        )
    con.close()
    return ok


def main():
    settings = json.loads(
        (CONTENT / "settings.global.json").read_text(encoding="utf-8")
    )
    docs = load_docs()
    manifest, rewrite = build_assets()
    docs = [apply_rewrites(d, rewrite) for d in docs]
    settings = apply_rewrites(settings, rewrite)
    errs, warns = validate(docs, settings)
    for w in warns:
        print("[warn]", w)
    if errs:
        for e in errs:
            print("[error]", e)
        sys.exit(1)
    write_db(docs, settings)
    gen_sitemap(docs, settings)
    gen_llms(docs, settings)
    print(
        f"[build] {len(docs)} doc -> dist/site.db; {len(manifest)} asset -> dist/static/"
    )
    passed = qa_gate()
    if not passed:
        print("[build] QA gate FALLITO")
        sys.exit(2)
    print("[build] QA gate PASS")


if __name__ == "__main__":
    main()
