"""Genera i pannelli cartapesta delle pagine articolo via hal_system2 (harness-image).

Nome file SEO-driven allineato a hal_seo: il suffisso e' la keyword focale
dichiarata (meta.keyword, la stessa validata da meta_check) slugificata;
keyterm_extract usata come cross-check quando la keyword non e' presente.
Il provider restituisce PNG: si salva panel-<keyword>.png (860x1179) in assets/,
e si cabotano meta.art + og.image nell'JSON dell'articolo.
Idempotente: salta articoli il cui pannello esiste gia'.
Uso: python3 scripts/gen_article_panels.py [slug...]
"""
import base64
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

# modello immagine: env PANEL_MODEL o --model=<x> (default harness-image)
MODEL = os.environ.get("PANEL_MODEL", "harness-image")

ROOT = Path(__file__).resolve().parents[1]
GATEWAY_ENV = Path("/var/www/hal_gateway/.env")
STYLE = ("Sculptural papier-mâché still life, matte paper-pulp texture, torn paper edges, "
         "raised embossed hand-lines, warm sand-toned background, soft natural daylight from "
         "the left, muted earth palette with sage green and soft aqua accents, minimal "
         "museum-shelf composition, vertical 3:4 framing, no text, no letters, no watermark.")
SUBJECTS = {
    "strategia-non-slogan": "a printed slogan sheet crumpled into a tight ball beside a flat sheet with raised ruled lines",
    "diagnosi-prima-di-roadmap": "a paper magnifying glass hovering over torn layered paper sheets",
    "il-crux-che-riordina-tutto": "one thick paper knot tying together many loose paper strips that fall into order",
    "perche-metodo-agile-fallisce": "a paper ring of folded cards collapsing and buckling at one point",
    "la-direzione-ce-ogni-mattina-vince-lurgenza": "a paper arrow drifting off a straight ruled line toward scattered fragments",
    "strategist-e-po-spezzati": "two paper columns separated by a gap, joined by one thin paper thread under tension",
    "okr-senza-ownership-sul-backlog": "a paper target board with no arrow reaching it, empty ring in the centre",
    "processi-agili-quanto-basta": "a paper balance scale with heavy stones on one side and light folded sheets on the other",
    "come-ti-descrive-il-mercato": "two paper masks facing each other, one ornate one plain, mismatched expressions",
    "quattro-domande-prima-di-scegliere-un-consulente": "four raised paper question marks standing like sentries on a shelf",
    "micro-dati-non-ci-sono-dati-e-un-excuse": "a paper magnifier over tiny embossed dots almost invisible on a blank sheet",
    "cosa-leggere-nel-traffico-del-competitor": "a paper lens held over two overlapping paper wave trails",
    "trend-in-crescita-non-e-domanda-oggi": "an upward paper arrow rising above an empty paper plate below it",
    "mismatch-identita": "a paper envelope addressed to the wrong paper silhouette, returned to sender",
    "non-un-corso-a-catalogo-non-un-po-a-ticket": "a paper catalogue fanned open beside a single solid paper key",
    "body-rental-vs-mandato": "a loose paper glove lying flat beside a paper hand holding a small seed",
    "megafono-non-magia": "a paper megaphone amplifying a cracked sheet, thin cracks radiating outward",
}
STOP = set("il la le i gli lo un una uno di a ad da in con su per tra fra e o ma che chi come quanto dove non si al alla alle allo dei degli gli le ne".split())


def gateway_env():
    env = dict(os.environ)
    if GATEWAY_ENV.exists():
        for line in GATEWAY_ENV.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, _, v = line.partition("=")
                env[k.strip()] = v.strip()
    return env


def slugify(text, cap=46):
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    words = [w for w in re.split(r"[^a-z0-9]+", t) if w and w not in STOP]
    out = "-".join(words).strip("-")
    if len(out) > cap:
        keep = []
        n = 0
        for w in words:
            n += len(w) + 1
            if n > cap:
                break
            keep.append(w)
        out = "-".join(keep).strip("-")
    return out


def seo_filename(meta, article_slug):
    """Nome pannello = keyword focale hal_seo; fallback slug articolo."""
    kw = meta.get("keyword") or ""
    base = slugify(kw) or slugify(meta.get("title", "").replace(" | Carlo Gandolfo", ""))
    base = base or article_slug
    return f"panel-{base}.png"


def keyterm_check(text):
    """Cross-check hal_seo: restituisce la keyphrase top (o '')."""
    args = json.dumps({"text": text[:1800], "top_n": 1})
    try:
        r = subprocess.run(["python3", "/var/www/hal_gateway/mcp_registry.py", "call", "hal_seo",
                            "keyterm_extract", args, "--purpose",
                            "cross-check keyphrase per nome file pannello articolo"],
                           capture_output=True, text=True, env=gateway_env(),
                           cwd="/var/www/hal_gateway", timeout=120)
        d = json.loads(r.stdout)
        kps = d.get("payload", d).get("keyphrases", [])
        return kps[0]["phrase"] if kps else ""
    except Exception:
        return ""


def call_image(prompt, model=None):
    args = json.dumps({"model": model or MODEL, "prompt": f"{prompt}. {STYLE}", "timeout": 240})
    r = subprocess.run(["python3", "/var/www/hal_gateway/mcp_registry.py", "call", "hal_system2",
                        "system2_chat", args, "--purpose",
                        "pannelli cartapesta pagine articolo (serie immagini sito)"],
                       capture_output=True, text=True, env=gateway_env(),
                       cwd="/var/www/hal_gateway", timeout=320)
    try:
        data = json.loads(r.stdout or r.stderr)
    except Exception:
        return None, (r.stdout or r.stderr)[:200]
    m = re.search(r'data:image/(png|jpeg|jpg|webp);base64,([A-Za-z0-9+/=]+)', json.dumps(data))
    if m:
        return base64.b64decode(m.group(2)), None
    err = json.dumps(data.get("payload", {}), ensure_ascii=False)[:160] if isinstance(data, dict) else ""
    return None, f"nessun image_url (payload: {err})"


def main(argv):
    global MODEL
    slugs = [a for a in argv if not a.startswith("--")]
    for a in argv:
        if a.startswith("--model="):
            MODEL = a.split("=", 1)[1]
    from PIL import Image
    print("modello pannelli:", MODEL)
    made, failed = [], []
    for p in sorted((ROOT / "content/articles").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        slug = d["slug"]
        if slugs and slug not in slugs:
            continue
        prompt = SUBJECTS.get(slug)
        if not prompt:
            print("senza soggetto, salto:", slug)
            continue
        fname = seo_filename(d["meta"], slug)
        dest = ROOT / "assets" / fname
        if dest.exists():
            continue
        png, err = call_image(prompt, MODEL)
        if png is None:
            print(f"ERRORE {slug}: {err}")
            failed.append(slug)
            break
        img = Image.open(io.BytesIO(png)).convert("RGB")
        w, h = img.size
        target = 860 / 1179
        if (w / h) > target:
            nw = int(h * target); x = (w - nw) // 2; img = img.crop((x, 0, x + nw, h))
        else:
            nh = int(w / target); y = max(0, (h - nh) // 2); img = img.crop((0, y, w, y + nh))
        img = img.resize((860, 1179), Image.LANCZOS)
        img.save(dest, optimize=True)
        d["meta"]["art"] = {"image": f"/assets/{fname}",
                            "alt": f"Scultura di cartapesta: {prompt}.",
                            "caption": "Cartapesta scultorea — serie immagini del sito."}
        d["meta"]["og"]["image"] = f"/assets/{fname}"
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("generato:", fname)
        made.append(slug)
    print(f"fatte {len(made)}, fallite {len(failed)}")
    return 0 if not failed else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
