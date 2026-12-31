"""Genera i pannelli cartapesta delle pagine articolo via hal_system2 (harness-image).

Richiama il gateway HAL (mcp_registry) con la chiave da hal_gateway/.env, decodifica
l'image_url restituito, lo ritaglia a 860x1179 (stesso formato dei pannelli statici)
e salva in assets/panel-art-<slug>.jpg + meta.art nel JSON dell'articolo.
Idempotente: salta gli articoli il cui pannello esiste gia'.
Uso: python3 scripts/gen_article_panels.py [slug...]
"""
import io
import json
import os
import subprocess
import sys
from pathlib import Path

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


def gateway_env():
    env = dict(os.environ)
    if GATEWAY_ENV.exists():
        for line in GATEWAY_ENV.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, _, v = line.partition("=")
                env[k.strip()] = v.strip()
    return env


def call_image(prompt):
    args = json.dumps({"model": "harness-image",
                       "prompt": f"{prompt}. {STYLE}",
                       "timeout": 180})
    r = subprocess.run(["python3", "/var/www/hal_gateway/mcp_registry.py", "call", "hal_system2",
                        "system2_chat", args, "--purpose",
                        "pannelli cartapesta per pagine articolo (serie immagini sito)"],
                       capture_output=True, text=True, env=gateway_env(),
                       cwd="/var/www/hal_gateway", timeout=300)
    out = r.stdout or r.stderr
    try:
        data = json.loads(out)
    except Exception:
        return None, out[:200]
    blob = json.dumps(data)
    # cerca un data URL immagine nel payload
    import re as _re
    m = _re.search(r'data:image/(png|jpeg|jpg|webp);base64,([A-Za-z0-9+/=]+)', blob)
    if m:
        import base64
        return base64.b64decode(m.group(2)), None
    return None, "nessun image_url nel payload"


def main(slugs):
    from PIL import Image
    made, failed = [], []
    paths = sorted((ROOT / "content/articles").glob("*.json"))
    for p in paths:
        d = json.loads(p.read_text(encoding="utf-8"))
        slug = d["slug"]
        if slugs and slug not in slugs:
            continue
        dest = ROOT / "assets" / f"panel-art-{slug}.jpg"
        if dest.exists():
            continue
        prompt = SUBJECTS.get(slug)
        if not prompt:
            print("senza soggetto, salto:", slug)
            continue
        png, err = call_image(prompt)
        if png is None:
            print(f"ERRORE {slug}: {err}")
            failed.append(slug)
            break  # provider down: inutile proseguire
        img = Image.open(io.BytesIO(png)).convert("RGB")
        w, h = img.size
        target = 860 / 1179
        cur = w / h
        if cur > target:
            nw = int(h * target); x = (w - nw) // 2; img = img.crop((x, 0, x + nw, h))
        else:
            nh = int(w / target); y = max(0, (h - nh) // 2); img = img.crop((0, y, w, y + nh))
        img = img.resize((860, 1179), Image.LANCZOS)
        img.save(dest, quality=84, optimize=True)
        d["meta"]["art"] = {"image": f"/assets/panel-art-{slug}.jpg",
                            "alt": f"Scultura di cartapesta: {prompt}.",
                            "caption": "Cartapesta scultorea — serie immagini del sito."}
        d["meta"]["og"]["image"] = d["meta"]["art"]["image"]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("generato:", dest.name)
        made.append(slug)
    print(f"fatte {len(made)}, fallite {len(failed)}")
    return 0 if not failed else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
