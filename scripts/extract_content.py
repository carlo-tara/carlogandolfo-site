"""One-shot (v2): estrae content/*.json dalle pagine HTML statiche attuali.

Struttura: doc = {kind, slug, status, body_class, meta, blocks[]}
  block(head)   = {type:"head", id, cls, container, kicker, kicker_cls, h1, splash,
                   groups:[{h2:None, items:[...]}], figure}
  block(section)= {type:"section", id, cls, container, groups:[{h2, h2_id, items}]}
  item = p{p,cls} | h3 | list{list,cls,ordered} | steps{steps:[{tag,num,h3,paras}]}
         | cards{cards:[{h3,paras}], cls} | pillars{pillars:[{tag,num,h3,paras}]}
         | esg{esg:[{cls,label,h3,paras}]} | quote{quote:{text,src}} | faq{faq:{q,a}}
         | ctas{ctas:[{cls,href,label}]} | answer | callout | teasers{teasers:[...]}
         | bio_card
La struttura (tag/classi) vive nei template; qui solo testo + pattern.
"""
import json
import re
from pathlib import Path

S = Path(__file__).resolve().parents[1]

def plain(el):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", el)).strip()

def inner(el):
    return re.sub(r"\s+", " ", el).strip()

def attrs_class(attrs):
    m = re.search(r'class="([^"]*)"', attrs)
    return m.group(1) if m else ""

def fixhref(h):
    h = h.replace("../", "/").replace("./", "/")
    return h if h[:1] in "/#hm" else "/" + h

def block_end(seg, start, tag):
    depth = 0
    for m in re.finditer(rf"<(/?){re.escape(tag)}\b[^>]*>", seg[start:], re.I):
        if m.group(1):
            depth -= 1
            if depth == 0:
                return start + m.start()
        else:
            depth += 1
    raise ValueError(f"tag {tag} non chiuso @ {start}")

OPEN = re.compile(r"<(p|h3|ul|ol|blockquote|details|div)\b([^>]*)>", re.I)
DIV_TYPES = ("steps", "grid3", "grid", "two-col", "pillars", "partner-callout",
             "cta-row", "answer", "esg-card", "teasers", "bio-card")

def stream_items(seg, i, j):
    """Elementi ordinati (p/h3/list/div-typed) tra i e j, annidamenti appiattiti."""
    items, pos = [], i
    for m in OPEN.finditer(seg, i, j):
        if m.start() < pos:
            continue
        tag, attrs = m.group(1).lower(), m.group(2)
        cls = attrs_class(attrs)
        if tag == "div":
            if not cls.startswith(DIV_TYPES):
                if 'id="prenota"' in attrs:
                    end = block_end(seg, m.start(), "div")
                    items.append(("raw", m.group(0), seg[m.end():end]))
                    pos = end
                    continue
                continue  # wrapper: lascia che gli interni siano visti dal loop
            end = block_end(seg, m.start(), "div")
            items.append(("div", cls, seg[m.end():end]))
            pos = end
        else:
            end = block_end(seg, m.start(), tag)
            items.append((tag, cls, seg[m.end():end]))
            pos = end
    return items

def parse_steps(seg):
    out = []
    for m in re.finditer(r"<(article|div) class=\"step[^\"]*\"[^>]*>", seg):
        body = seg[m.end():block_end(seg, m.start(), m.group(1))]
        num = re.search(r'class="step-num[^"]*"[^>]*>(.*?)</p>', body, re.S)
        h3 = re.search(r"<h3[^>]*>(.*?)</h3>", body, re.S)
        paras = [inner(x.group(2)) for x in re.finditer(r"<p([^>]*)>(.*?)</p>", body, re.S)
                 if "step-num" not in x.group(1)]
        out.append({"tag": m.group(1), "num": inner(num.group(1)) if num else None,
                    "h3": plain(h3.group(1)) if h3 else None, "paras": paras})
    return out

def parse_cards(seg):
    out = []
    for m in re.finditer(r'<div class="card[^"]*"[^>]*>', seg):
        body = seg[m.end():block_end(seg, m.start(), "div")]
        h3 = re.search(r"<h3[^>]*>(.*?)</h3>", body, re.S)
        paras = [inner(x.group(1)) for x in re.finditer(r"<p[^>]*>(.*?)</p>", body, re.S)
                 if "card-label" not in x.group(0)[:80] or True]
        label = re.search(r'class="card-label[^"]*"[^>]*>(.*?)</', body, re.S)
        out.append({"label": inner(label.group(1)) if label else None,
                    "h3": plain(h3.group(1)) if h3 else None, "paras": paras})
    return out

def parse_esg(seg):
    out = []
    for m in re.finditer(r'<div class="(esg-card [a-z]+|fit-card)[^"]*"', seg):
        body = seg[m.end():block_end(seg, m.start(), "div")]
        h3 = re.search(r"<h3[^>]*>(.*?)</h3>", body, re.S)
        label = re.search(r'class="(?:esg-label|art-kicker)[^"]*"[^>]*>(.*?)</', body, re.S)
        paras = [inner(x.group(1)) for x in re.finditer(r"<p[^>]*>(.*?)</p>", body, re.S)]
        out.append({"cls": m.group(1), "label": plain(label.group(1)) if label else None,
                    "h3": plain(h3.group(1)) if h3 else None, "paras": paras})
    return out

def parse_pillars(seg):
    out = []
    for m in re.finditer(r'<(article|div) class="pillar"[^>]*>', seg):
        body = seg[m.end():block_end(seg, m.start(), m.group(1))]
        num = re.search(r'class="(?:pillar|step)-num[^"]*"[^>]*>(.*?)</', body, re.S)
        h3 = re.search(r"<h3[^>]*>(.*?)</h3>", body, re.S)
        paras = [inner(x.group(1)) for x in re.finditer(r"<p[^>]*>(.*?)</p>", body, re.S)
                 if "-num" not in x.group(0)]
        out.append({"tag": m.group(1), "num": plain(num.group(1)) if num else None,
                    "h3": plain(h3.group(1)) if h3 else None, "paras": paras})
    return out

def parse_teasers(seg):
    out = []
    for m in re.finditer(r'<a class="teaser" href="([^"]+)"[^>]*>(.*?)</a>', seg, re.S):
        h3 = re.search(r"<h3[^>]*>(.*?)</h3>", m.group(2), re.S)
        ps = re.findall(r"<p[^>]*>(.*?)</p>", m.group(2), re.S)
        out.append({"href": fixhref(m.group(1)), "h3": plain(h3.group(1)) if h3 else None,
                    "paras": [inner(p) for p in ps]})
    return out

def parse_bio(seg):
    img = re.search(r"<img ([^>]*)>", seg)
    g = lambda n: ((re.search(n + r'="([^"]*)"', img.group(1)) or [None, ""])[1] if img else "")
    role = re.search(r'class="bio-role[^"]*"[^>]*>(.*?)</p>', seg, re.S)
    paras = [inner(x.group(1)) for x in re.finditer(r"<p[^>]*>(.*?)</p>", seg, re.S)
             if "bio-role" not in x.group(0)]
    return {"img": g("src").replace("../assets/", "/assets/"), "alt": g("alt"),
            "role": inner(role.group(1)) if role else None, "paras": paras}

def to_items(stream):
    out = []
    for tag, cls, body in stream:
        if tag == "raw":
            out.append({"raw": {"open": cls, "html": body}})
        elif tag == "p":
            out.append({"p": inner(body), "cls": cls or None})
        elif tag == "h3":
            out.append({"h3": plain(body)})
        elif tag in ("ul", "ol"):
            lis = [inner(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", body, re.S)]
            out.append({"list": lis, "cls": cls or None, "ordered": tag == "ol"})
        elif tag == "blockquote":
            src = re.search(r'<span class="q-src">([^<]*)</span>', body)
            txt = re.sub(r"<span class=.q-src.>.*?</span>", "", body, flags=re.S)
            out.append({"quote": {"text": inner(txt), "src": src.group(1).strip() if src else None}})
        elif tag == "details":
            q = re.search(r"<summary>(.*?)</summary>", body, re.S)
            ps = re.findall(r"<p[^>]*>(.*?)</p>", body, re.S)
            out.append({"faq": {"q": inner(q.group(1)) if q else "", "a": [inner(p) for p in ps]}})
        elif tag == "div":
            if cls.startswith("steps"):
                out.append({"steps": parse_steps(body)})
            elif cls.startswith("grid3"):
                out.append({"cards": parse_cards(body)})
            elif cls.startswith("two-col"):
                out.append({"esg": parse_esg(body)})
            elif cls.startswith("pillars"):
                out.append({"pillars": parse_pillars(body)})
            elif cls.startswith("cta-row"):
                ctas = [{"cls": c.replace("btn ", ""), "href": fixhref(h), "label": inner(t)}
                        for c, h, t in re.findall(r'<a class="btn ([^"]*)" href="([^"]+)"[^>]*>(.*?)</a>', body, re.S)]
                out.append({"ctas": ctas})
            elif cls.startswith("partner-callout"):
                out.append({"callout": inner(body)})
            elif cls.startswith("answer"):
                out.append({"answer": inner(body)})
            elif cls.startswith("teasers"):
                out.append({"teasers": parse_teasers(body)})
            elif cls.startswith("bio-card"):
                out.append({"bio_card": parse_bio(body)})
            elif tag == "raw":
                out.append({"raw": {"open": cls, "html": body}})
            else:
                out.append({"p": inner(body), "cls": None})
    return out

def parse_section(sec):
    tag_open = re.match(r"<section([^>]*)>", sec)
    attrs = tag_open.group(1) if tag_open else ""
    sid = re.search(r'id="([^"]+)"', attrs)
    scls = re.search(r'class="([^"]+)"', attrs)
    aria = re.search(r'aria-labelledby="([^"]+)"', attrs)
    cont = re.search(r'<div class="(wrap[^"]*)"', sec)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", sec, re.S)
    if h1:
        splash = re.search(r'<span class="splash">([^<]*)</span>', h1.group(1))
        kick = re.search(r'<(p|span) class="(hero-tag|art-kicker)[^"]*"[^>]*>(.*?)</\1>', sec, re.S)
        fig = figure_of(sec)
        items = to_items(stream_items(sec, h1.end(), len(sec)))
        grid = re.search(r'<div class="(hero-grid|hero-split)"', sec)
        return {"type": "head", "id": aria.group(1) if aria else None,
                "aria": aria.group(1) if aria else None,
                "cls": (scls.group(1) if scls else None),
                "container": cont.group(1) if cont else "wrap",
                "grid": grid.group(1) if grid else None,
                "kicker": inner(kick.group(3)) if kick else None,
                "kicker_cls": kick.group(2) if kick else None,
                "h1": plain(h1.group(1)),
                "splash": splash.group(1).strip() if splash else None,
                "figure": fig, "groups": [{"h2": None, "h2_id": None, "els": items}]}
    groups = []
    cuts = list(re.finditer(r"<h2\b([^>]*)>(.*?)</h2>", sec, re.S))
    cursor = sec.index(">", sec.index("<section")) + 1
    for k, c in enumerate(cuts):
        pre = to_items(stream_items(sec, cursor, c.start()))
        if pre:
            groups.append({"h2": None, "h2_id": None, "els": pre})
        hid = re.search(r'id="([^"]+)"', c.group(1))
        end = cuts[k + 1].start() if k + 1 < len(cuts) else sec.rindex("</section>")
        groups.append({"h2": inner(c.group(2)), "h2_id": hid.group(1) if hid else None,
                       "els": to_items(stream_items(sec, c.end(), end))})
        cursor = end
    if not groups:
        groups.append({"h2": None, "h2_id": None, "els": to_items(stream_items(sec, cursor, sec.rindex("</section>")))})
    return {"type": "section", "id": sid.group(1) if sid else None,
            "aria": aria.group(1) if aria else None,
            "cls": scls.group(1) if scls else None,
            "container": cont.group(1) if cont else "wrap", "groups": groups}

def figure_of(seg):
    m = re.search(r"<figure[^>]*>(.*?)</figure>", seg, re.S)
    if not m:
        return None
    img = re.search(r"<img ([^>]*)>", m.group(1))
    a = img.group(1) if img else ""
    g = lambda n: ((re.search(n + r'="([^"]*)"', a) or [None, ""])[1])
    cap = re.search(r"<figcaption[^>]*>(.*?)</figcaption>", m.group(1), re.S)
    return {"src": g("src").replace("../assets/", "/assets/"), "alt": g("alt"),
            "w": g("width") or None, "h": g("height") or None, "loading": g("loading") or None,
            "caption": plain(cap.group(1)) if cap else None,
            "cls": attrs_class(m.group(0)[7:m.group(0).index(">")]) or "hero-panel"}

def meta_of(h, slug):
    def m1(pat):
        mm = re.search(pat, h, re.S)
        return mm.group(1).strip() if mm else ""
    return {
        "title": m1(r"<title>(.*?)</title>"),
        "description": m1(r'<meta name="description" content="(.*?)"'),
        "og": {"type": m1(r'<meta property="og:type" content="(.*?)"') or "website",
               "image": m1(r'<meta property="og:image" content="(.*?)"').replace("https://carlogandolfo.it", ""),
               "image_alt": m1(r'<meta property="og:image:alt" content="(.*?)"')},
        "robots": m1(r'<meta name="robots" content="(.*?)"') or "index,follow",
        "twitter": {"card": m1(r'<meta name="twitter:card" content="(.*?)"') or "summary",
                    "title": m1(r'<meta name="twitter:title" content="(.*?)"') or m1(r"<title>(.*?)</title>"),
                    "description": m1(r'<meta name="twitter:description" content="(.*?)"')},
        "schema": f"_ld/{slug}.json",
    }

PAGES = {"home": "index.html", "approccio": "approccio/index.html", "carlo": "carlo/index.html",
         "contatto": "contatto/index.html", "scritti": "scritti/index.html",
         "sostenibilita": "sostenibilita/index.html", "strategia-non-slogan": "strategia-non-slogan/index.html"}

def main():
    for slug, rel in PAGES.items():
        h = open(S / rel).read()
        main_seg = re.search(r"<main.*?</main>", h, re.S).group(0)
        blocks = [parse_section(m.group(0)) for m in re.finditer(r"<section\b[^>]*>.*?</section>", main_seg, re.S)]
        body_cls = re.search(r'<body[^>]*class="([^"]*)"', h)
        kind = ("home" if slug == "home" else "listing" if slug == "scritti"
                else "article" if slug == "strategia-non-slogan" else "page")
        doc = {"kind": kind, "slug": slug, "status": "published", "sort": None,
               "body_class": body_cls.group(1) if body_cls else "",
               "meta": meta_of(h, slug), "blocks": blocks}
        dest = S / "content" / ("articles" if kind == "article" else "pages") / f"{slug}.json"
        dest.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{slug}: {len(blocks)} blocchi → {dest.relative_to(S)}")

if __name__ == "__main__":
    main()
