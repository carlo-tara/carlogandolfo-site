"""SEO/GEO audit del sito via hal_seo (gate di regressione, zero rete).

Uso: python3 scripts/seo_audit.py          → tabella verdict per pagina
     exit 1 se una pagina published non è pass (gate per build/deploy).

Le keyword qui migrate → docs.meta.keyword nel DB (progetto dinamico).
"""
import importlib
import json
import re
import sys
from pathlib import Path

HAL_SEO = "/var/www/hal_seo"
sys.path.insert(0, HAL_SEO)
server = importlib.import_module("app.server")  # pacchetto in HAL_SEO

# ── focus keyword per pagina: UNICA FONTE, migrerà in docs.meta.keyword ──
KEYWORDS = {
    "home": "strategia",
    "approccio": "strumenti",
    "carlo": "Carlo Gandolfo",
    "contatto": "contatto",
    "scritti": "scritti",
    "sostenibilita": "PMI",
    "strategia-non-slogan": "strategia",
}
SITEMAP = "https://carlogandolfo.it/sitemap.xml"
SITE = __file__.rsplit("/scripts/", 1)[0]


def grab(pat, html):
    m = re.search(pat, html, re.DOTALL)
    return m.group(1).strip() if m else ""


def main_text(html):
    m = re.search(r"<main.*?</main>", html, re.DOTALL) or re.search(
        r"<article.*?</article>", html, re.DOTALL
    )
    seg = m.group(0) if m else html
    seg = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", seg, flags=re.DOTALL)
    return re.sub(r"<[^>]+>", " ", seg)


def run():
    dist = Path(SITE, "dist")
    robots = (dist / "robots.txt").read_text()
    llms_p = dist / "llms.txt"
    llms = llms_p.read_text() if llms_p.exists() else None
    ok = True
    for name, kw in KEYWORDS.items():
        rel = "index.html" if name == "home" else f"{name}/index.html"
        h = Path(SITE, rel).read_text()
        mc = server._TOOLS["meta_check"](
            {
                "title": grab(r"<title>(.*?)</title>", h),
                "description": grab(r'<meta name="description" content="(.*?)"', h),
                "keyword": kw,
                "body": main_text(h),
                "html": h,
                "canonical": grab(r'<link rel="canonical" href="(.*?)"', h),
                "sitemap": SITEMAP,
            }
        )
        gc = server._TOOLS["geo_check"](
            {"html": h, "robots_txt": robots, "llms_txt": llms}
        )
        sc = server._TOOLS["schema_check"]({"html": h})
        passed = (
            mc["verdict"] == "pass"
            and gc["verdict"] == "pass"
            and sc["verdict"] == "pass"
        )
        ok = ok and passed
        print(
            f"{'✓' if passed else '✗'} {name:20s} meta={mc['verdict']}({mc['score']}) "
            f"geo={gc['verdict']} schema={sc['verdict']}"
        )
        for lbl, res in (("meta", mc), ("geo", gc), ("schema", sc)):
            issues = [
                x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
                for x in (res.get("issues") or [])
            ]
            if lbl == "meta":
                issues = [
                    f"{k}:{v.get('status')}"
                    for k, v in (res.get("checks") or {}).items()
                    if v.get("status") == "fail"
                ] + issues
            if issues:
                print(f"    {lbl}: {issues[:5]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(run())
