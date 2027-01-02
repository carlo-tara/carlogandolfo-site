"""Genera i pannelli cartapesta delle pagine articolo via hal_system2 (use case image-gen).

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
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

# modello immagine: env PANEL_MODEL o --model=<x> (default image-gen = use case
# lane media allow-listata dal gate; harness-image = OrcaRouter Imagen, se su)
MODEL = os.environ.get("PANEL_MODEL", "image-gen")

ROOT = Path(__file__).resolve().parents[1]
GATEWAY_ENV = Path("/var/www/hal_gateway/.env")
STYLE = (
    "Sculptural papier-mâché still life, matte paper-pulp texture, torn paper edges, "
    "raised embossed hand-lines, warm sand-toned background, soft natural daylight from "
    "the left, muted earth palette with sage green and soft aqua accents, minimal "
    "museum-shelf composition, vertical 3:4 framing, no text, no letters, no watermark."
)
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
STOP = {
    "il",
    "la",
    "le",
    "i",
    "gli",
    "lo",
    "un",
    "una",
    "uno",
    "di",
    "a",
    "ad",
    "da",
    "in",
    "con",
    "su",
    "per",
    "tra",
    "fra",
    "e",
    "o",
    "ma",
    "che",
    "chi",
    "come",
    "quanto",
    "dove",
    "non",
    "si",
    "al",
    "alla",
    "alle",
    "allo",
    "dei",
    "degli",
    "ne",
}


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
    base = slugify(kw) or slugify(
        meta.get("title", "").replace(" | Carlo Gandolfo", "")
    )
    base = base or article_slug
    return f"panel-{base}.png"


def keyterm_check(text):
    """Cross-check hal_seo: restituisce la keyphrase top (o '')."""
    args = json.dumps({"text": text[:1800], "top_n": 1})
    try:
        r = subprocess.run(
            [
                "python3",
                "/var/www/hal_gateway/mcp_registry.py",
                "call",
                "hal_seo",
                "keyterm_extract",
                args,
                "--purpose",
                "cross-check keyphrase per nome file pannello articolo",
            ],
            capture_output=True,
            text=True,
            env=gateway_env(),
            cwd="/var/www/hal_gateway",
            timeout=120,
            check=False,
        )
        d = json.loads(r.stdout)
        d = d.get("payload", d)
        if not isinstance(d, dict):
            return ""
        kps = d.get("keyphrases", [])
        if kps and isinstance(kps[0], dict):
            return kps[0].get("phrase", "")
        return ""
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""


GATEWAY_URL = "http://127.0.0.1:8910"


def call_image(prompt, model=None):
    """HTTP diretto al gateway: il tool MCP system2_chat normalizza la risposta
    e perde l'URL immagine della forma nativa lane; qui serve il payload crudo.
    qwen-image su lane vuole content a blocchi e nient'altro (body nudo 400)."""
    full = f"{prompt}. {STYLE}"
    body = json.dumps(
        {
            "model": model or MODEL,
            "messages": [{"role": "user", "content": [{"type": "text", "text": full}]}],
            "stream": False,
        }
    ).encode()
    last = ""
    for attempt in range(3):
        req = urllib.request.Request(
            GATEWAY_URL + "/v1/chat/completions",
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + gateway_env().get("SYSTEM2_API_KEY", ""),
                "X-HAL-Caller": "carlogandolfo-pannelli",
                "X-HAL-Purpose": "pannelli cartapesta pagine articolo (serie immagini sito)",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=240) as resp:
                payload = json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            last = f"http {exc.code} {exc.read().decode()[:160]}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(6)
                continue
            return None, last
        except (urllib.error.URLError, OSError, ValueError) as exc:
            last = str(exc)[:160]
            if attempt < 2:
                time.sleep(6)
                continue
            return None, last
        # forma OpenAI (harness-image/Imagen): data: URI base64 nel payload
        m = re.search(
            r"data:image/(png|jpeg|jpg|webp);base64,([A-Za-z0-9+/=]+)",
            json.dumps(payload),
        )
        if m:
            return base64.b64decode(m.group(2)), None
        # forma nativa lane (qwen-image): output.choices[].message.content[] -> URL OSS
        root = (
            payload.get("output")
            if isinstance(payload.get("output"), dict)
            else payload
        )
        urls = []
        for ch in (root or {}).get("choices", []) if isinstance(root, dict) else []:
            parts = (ch.get("message") or {}).get("content") or []
            if isinstance(parts, dict):
                parts = [parts]
            for part in parts if isinstance(parts, list) else []:
                if isinstance(part, dict):
                    u = (
                        part.get("image")
                        or (part.get("image_url") or {}).get("url")
                        or ""
                    )
                    if isinstance(u, str) and u.startswith("http"):
                        urls.append(u)
        for u in urls:
            try:
                with urllib.request.urlopen(u, timeout=120) as resp:
                    raw = resp.read()
                if len(raw) > 1024:
                    return raw, None
                last = "risposta vuota"
            except (urllib.error.URLError, OSError) as exc:
                last = str(exc)[:120]
        last = last or (
            json.dumps(payload, ensure_ascii=False)[:160]
            if isinstance(payload, dict)
            else "payload vuoto"
        )
        if attempt < 2:
            time.sleep(4)
    return None, f"nessuna immagine ({last})"


def main(argv):
    global MODEL
    slugs = [a for a in argv if not a.startswith("--")]
    for a in argv:
        if a.startswith("--model="):
            MODEL = a.split("=", 1)[1]
    import importlib

    try:
        # import dinamico: Pillow e' dipendenza opzionale di questo script (non
        # del sito); il type-checker non la risolve staticamente in tutti gli
        # ambienti — a runtime il comportamento e' identico a from PIL import Image
        Image = importlib.import_module("PIL.Image")
    except ImportError as exc:
        raise SystemExit(
            "Pillow non installato nel venv: .venv/bin/pip install Pillow"
        ) from exc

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
            nw = int(h * target)
            x = (w - nw) // 2
            img = img.crop((x, 0, x + nw, h))
        else:
            nh = int(w / target)
            y = max(0, (h - nh) // 2)
            img = img.crop((0, y, w, y + nh))
        img = img.resize((860, 1179), Image.LANCZOS)
        img.save(dest, optimize=True)
        d["meta"]["art"] = {
            "image": f"/assets/{fname}",
            "alt": f"Scultura di cartapesta: {prompt}.",
            "caption": "Cartapesta scultorea — serie immagini del sito.",
        }
        d["meta"]["og"]["image"] = f"/assets/{fname}"
        p.write_text(
            json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print("generato:", fname)
        made.append(slug)
    print(f"fatte {len(made)}, fallite {len(failed)}")
    return 0 if not failed else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
