"""One-shot v3: estrae content/*.json dalle pagine HTML statiche legacy.

Modello: ogni <section> diventa un block {cls, id, aria, container, inner}.
STRUTTURA = successione di sezioni + classi wrapper; CONTENUTO = inner HTML
(garantisce layout e classi composite). v2 (blocchi tipati) perdeva wrapper e
classi → impaginazione rotta. href/src relativi normalizzati; id e ancore
(#risultati) conservati.
"""
import json
import re
from pathlib import Path

S = Path(__file__).resolve().parents[1]


def block_end(seg, start, tag):
    depth = 0
    for m in re.finditer(rf"<(/?){re.escape(tag)}\b[^>]*>", seg[start:], re.IGNORECASE):
        if m.group(1):
            depth -= 1
            if depth == 0:
                return start + m.start()
        else:
            depth += 1
    raise ValueError(f"{tag} non chiuso")


def norm(inner):
    def fix(m, kind):
        v = m.group(2).strip()
        if v.startswith(("http", "mailto:", "#", "/", "data:", "tel:")):
            return m.group(0)
        return f'{m.group(1)}="{kind}{"/" + v if not v.startswith(kind) else v}"'

    inner = re.sub(r'(href)="([^"]*)"', lambda m: fix(m, "/"), inner)
    inner = re.sub(r'(src)="\.\./assets/', r'\1="/assets/', inner)
    inner = re.sub(r'(src)="(?!/|data:)([^"]*)"', r'\1="/\2"', inner)
    return inner


def attrs_of(opener):
    def g(name):
        m = re.search(name + r'="([^"]*)"', opener)
        return m.group(1).strip() if m else None

    return g


def parse_section(sec):
    g = attrs_of(sec[: sec.index(">") + 1])
    block = {
        "cls": g("class"),
        "id": g("id"),
        "aria": (g("aria-labelledby") or g("aria-label")),
        "container": None,
        "inner": None,
    }
    m = re.search(r'<div\b[^>]*class="[^"]*\bwrap\b[^"]*"[^>]*>', sec)
    if m:
        end = block_end(sec, m.start(), "div")
        block["container"] = attrs_of(m.group(0))("class")
        block["inner"] = norm(sec[m.end() : end])
    else:
        c0 = sec.index(">") + 1
        c1 = sec.rindex("</section>")
        block["inner"] = norm(sec[c0:c1])
    return block


META_KEYS = ("title", "description")


def meta_of(h, slug):
    def m1(pat):
        mm = re.search(pat, h, re.DOTALL)
        return mm.group(1).strip() if mm else ""

    return {
        "title": m1(r"<title>(.*?)</title>"),
        "description": m1(r'<meta name="description" content="(.*?)"'),
        "og": {
            "type": m1(r'<meta property="og:type" content="(.*?)"') or "website",
            "image": m1(r'<meta property="og:image" content="(.*?)"').replace(
                "https://carlogandolfo.it", ""
            ),
            "image_alt": m1(r'<meta property="og:image:alt" content="(.*?)"'),
        },
        "robots": m1(r'<meta name="robots" content="(.*?)"') or "index, follow",
        "twitter": {
            "card": m1(r'<meta name="twitter:card" content="(.*?)"') or "summary",
            "title": m1(r'<meta name="twitter:title" content="(.*?)"')
            or m1(r"<title>(.*?)</title>"),
            "description": m1(r'<meta name="twitter:description" content="(.*?)"'),
        },
        "schema": f"_ld/{slug}.json",
    }


PAGES = {
    "home": "index.html",
    "approccio": "approccio/index.html",
    "carlo": "carlo/index.html",
    "contatto": "contatto/index.html",
    "scritti": "scritti/index.html",
    "sostenibilita": "sostenibilita/index.html",
    "strategia-non-slogan": "strategia-non-slogan/index.html",
}


def main():
    for slug, rel in PAGES.items():
        h = (S / rel).read_text(encoding="utf-8")
        body = re.search(r"<body([^>]*)>", h)
        body_cls = (attrs_of(body.group(0))("class") or "") if body else ""
        main_m = re.search(r"<main.*?</main>", h, re.DOTALL)
        if not main_m:
            raise ValueError(f"{slug}: <main> non trovato in {rel}")
        main_seg = main_m.group(0)
        blocks = []
        for m in re.finditer(r"<section\b[^>]*>", main_seg):
            end = block_end(main_seg, m.start(), "section")
            blocks.append(parse_section(main_seg[m.start() : end]))
        kind = (
            "home"
            if slug == "home"
            else "listing"
            if slug == "scritti"
            else "article"
            if slug == "strategia-non-slogan"
            else "page"
        )
        doc = {
            "kind": kind,
            "slug": slug,
            "status": "published",
            "sort": None,
            "body_class": body_cls,
            "meta": meta_of(h, slug),
            "blocks": blocks,
        }
        dest = (
            S
            / "content"
            / ("articles" if kind == "article" else "pages")
            / f"{slug}.json"
        )
        dest.write_text(
            json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"{slug}: {len(blocks)} blocchi → {dest.relative_to(S)}")


if __name__ == "__main__":
    main()
