"""Costruisce le pagine di anteprima dell'esperimento (solo _lab/, non tocca il sito).

Replica il macro sec() di app/templates/blocks.html e la sezione art-cover di
article.html, unendo: blocchi esistenti dell'articolo + copertina cartapesta (SVG
860x1179) + approfondimento nuovo con figure renderizzate da JS. Ogni grafico porta il
proprio titolo significativo in charts.js (cfg.title), senza etichette di resa.
"""
import json
import pathlib
import re

LAB = pathlib.Path(__file__).resolve().parent
ART = LAB.parent / "content" / "articles"

MESE = {
    "01": "gennaio",
    "02": "febbraio",
    "03": "marzo",
    "04": "aprile",
    "05": "maggio",
    "06": "giugno",
    "07": "luglio",
    "08": "agosto",
    "09": "settembre",
    "10": "ottobre",
    "11": "novembre",
    "12": "dicembre",
}


def data_pub(d):
    p = (d.get("published_at") or "").split("-")
    return f"{int(p[2])} {MESE[p[1]]} {p[0]}" if len(p) == 3 else ""


def sec(b):
    attrs = ""
    if b.get("cls"):
        attrs += f' class="{b["cls"]}"'
    if b.get("id"):
        attrs += f' id="{b["id"]}"'
    if b.get("aria"):
        attrs += f' aria-labelledby="{b["aria"]}"'
    cont = b.get("container") or "wrap"
    return f'<section{attrs}><div class="{cont}">{b.get("inner", "")}</div></section>'


CFG = {
    "strategia-non-slogan": {
        "alt": "Palla di carta accartocciata (lo slogan) accanto a un foglio disteso con righe d\u2019azione in rilievo",
        "mode": "full",
        "read": 8,
    },
    "diagnosi-prima-di-roadmap": {
        "alt": "Lente d\u2019ingrandimento di carta sopra strati di carta strappata, con un punto critico evidenziato",
        "mode": "full",
        "read": 6,
    },
}

SHELL = """<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="../assets/styles.css">
<style>
  .lab-note {{ font: 500 12px/1.5 'Barlow', sans-serif; letter-spacing: .12em; text-transform: uppercase;
    color: var(--accent, #0F5E6E); background: rgba(79,181,188,.12); border: 1px dashed var(--aqua-deep, #4FB5BC);
    border-radius: 10px; padding: 10px 14px; margin: 26px auto 0; max-width: 940px; }}
  .fig-group {{ margin: 30px 0 6px; }}
  .fig-grid {{ display: grid; grid-template-columns: 1fr; gap: 18px; }}
  @media (min-width: 1080px) {{ .fig-grid {{ grid-template-columns: 1fr 1fr; }} }}
  .fig-card {{ background: #FFFFFF; border: 1px solid var(--border, #EAE4D6); border-radius: 16px; padding: 18px 18px 12px; }}
  .fig-card svg {{ width: 100%; height: auto; display: block; }}
  .fig-tag {{ font: 700 11px/1 'Barlow', sans-serif; letter-spacing: .14em; text-transform: uppercase;
    color: var(--accent, #0F5E6E); margin-bottom: 12px; display: inline-flex; gap: 7px; align-items: center; }}
  .fig-tag::before {{ content: ''; width: 9px; height: 9px; border-radius: 3px; background: var(--aqua-deep, #4FB5BC); }}
  .fig-tag.carta {{ color: var(--turf-ink, #7A5B44); }}
  .fig-tag.carta::before {{ background: var(--cuban-sand, #C1A58D); }}
  .cg-title {{ font-family: 'Fraunces', serif; }}
  .cg-lab, .cg-val, .cg-src {{ font-family: 'Barlow', sans-serif; }}
  /* copertina: flottata a destra del primo paragrafo (lede), non centrata */
  .art-cover-float {{ float: right; width: min(330px, 40%); margin: 6px 0 22px 26px; }}
  .art-cover-float img {{ width: 100%; height: auto; display: block; border-radius: 14px;
    aspect-ratio: 1 / 1; object-fit: cover; object-position: 50% 30%;
    border: 1px solid var(--border, #EAE4D6); box-shadow: 4px 6px 0 rgba(22,51,59,.14); }}
  /* la copertina flottante vive nell'header accanto a meta, risposta e primo
     testo; le sezioni colorate successive tornano sotto l'immagine */
  main > section:nth-of-type(n+2) {{ clear: both; }}
  .page-head {{ padding-bottom: 1.5rem; border-bottom: 0; }}
  main > section:nth-of-type(2) {{ padding-top: 1.5rem; }}
  main > section:nth-of-type(2) {{ padding-top: 1.5rem; }}
  .page-head .art-meta {{ clear: left; }}
  @media (max-width: 880px) {{ .art-cover-float {{ float: none; width: min(420px, 100%); margin: 0 auto 22px; }} }}
  /* interlinea tra paragrafi più stretta, in anteprima */
  main p, main .sec-p {{ margin: .05rem 0 .6rem; }}
  main .m3-supp {{ margin-top: .15rem; }}
  main .m3-list li {{ margin-bottom: .9rem; }}
  main h2 {{ margin: 1.6rem 0 .4rem; }}
  main h3 {{ margin: 1.15rem 0 .15rem; }}
  main .m3-quote {{ margin: .8rem 0 1rem; }}
</style>
</head>
<body class="lay-asym preview">
<div class="lab-note">Anteprima di sperimentazione · contenuto non ancora pubblicato · foglio di stile del sito reale</div>
<main id="contenuto">
{blocks}
</main>
<script src="charts.js"></script>
<script>
  document.querySelectorAll('.fig-block').forEach(function (b) {{
    var cfg = CG.DATA[b.dataset.fig];
    if (!cfg) return;
    var wrap = document.createElement('div');
    wrap.className = 'fig-group';
    var card = document.createElement('div');
    card.className = 'fig-card';
    var body = document.createElement('div');
    card.appendChild(body);
    var kind = cfg.type || (cfg.rows ? 'barre' : 'trend');
    (kind === 'barre' ? CG.barre : kind === 'strati' ? CG.strati : CG.trend)(body, cfg);
    wrap.appendChild(card);
    b.replaceWith(wrap);
  }});
</script>
</body>
</html>
"""


def build(slug):
    cfg = CFG[slug]
    d = json.loads((ART / f"{slug}.json").read_text(encoding="utf-8"))
    out = []
    for i, b in enumerate(d["blocks"]):
        inner = (b.get("inner") or "").replace("{data_pub}", data_pub(d))
        inner = re.sub(r"lettura:\s*\d+\s*min", f"lettura: {cfg['read']} min", inner)
        if i == 0:  # copertina accanto al primo paragrafo, flottata a destra
            fig = (
                f'<figure class="art-cover-float"><img src="art/cover-{slug}.svg" width="860" height="1179" '
                f'alt="{cfg["alt"]}"></figure>'
            )
            inner = inner.replace('<p class="m3-supp"', fig + '<p class="m3-supp"', 1)
        bb = dict(b, inner=inner)
        out.append(sec(bb))
        if cfg["mode"] == "head":
            break

    out.append((LAB / f"approfondimento-{slug}.html").read_text(encoding="utf-8"))
    meta = d.get("meta", {})
    html = SHELL.format(
        title=meta.get("title", slug),
        desc=(meta.get("description") or "")[:155],
        blocks="\n".join(out),
    )
    p = LAB / f"preview-{slug}.html"
    p.write_text(html, encoding="utf-8")
    print("scritto", p.name, f"{len(html)} byte")


if __name__ == "__main__":
    for slug in CFG:
        build(slug)
