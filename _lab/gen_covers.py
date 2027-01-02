"""Genera le copertine cartapesta in SVG nativo (860x1179, ratio di brand pannello).

Puro pictogramma: nessun testo/lettera (vincolo di brand SVG cartapesta).
Rastertizzazione attiva via use case image-gen (lane Token Plan media,
allow-list del gate T1-01,vedi gen_article_panels.py); l'SVG resta la variante
'modello brandizzato' deterministica e il fallback offline del sito.
"""
import itertools
import math
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent / "art"
OUT.mkdir(exist_ok=True)

INK = "#16333B"
SAND_BG = "#E9E1D2"
PAPER = "#F5EDE4"
PAPER_2 = "#FCF9F1"
AQUA_D = "#4FB5BC"
AQUA_L = "#84CED1"
FOAM = "#B4C69C"
CUBAN = "#C1A58D"
NIAGARA = "#5586A4"


def blob(cx, cy, rx, ry, wob, seed):
    """Contorno chiuso a 'placca di carta' con bordi irregolari."""
    rnd = random.Random(seed)
    n = 26
    pts = []
    for i in range(n):
        a = (i / n) * 2 * math.pi
        rr = 1 + (rnd.random() - 0.5) * wob
        pts.append((cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr))
    d = f"M {pts[0][0]:.1f},{pts[0][1]:.1f} "
    for i in range(1, n + 1):
        p, c = pts[i - 1], pts[i % n]
        mx, my = (p[0] + c[0]) / 2, (p[1] + c[1]) / 2
        d += f"Q {mx + (rnd.random() - 0.5) * wob * rx * 0.9:.1f},{my + (rnd.random() - 0.5) * wob * ry * 0.9:.1f} {c[0]:.1f},{c[1]:.1f} "
    return d + "Z"


def sheet(x, y, w, h, wob, seed):
    rnd = random.Random(seed)
    pts = []

    def edge(x1, y1, x2, y2, n):
        for j in range(n):
            t = j / n
            pts.append(
                (
                    x1 + (x2 - x1) * t + (rnd.random() - 0.5) * wob * 2,
                    y1 + (y2 - y1) * t + (rnd.random() - 0.5) * wob * 2,
                )
            )

    edge(x, y, x + w, y, 9)
    edge(x + w, y, x + w, y + h, 7)
    edge(x + w, y + h, x, y + h, 9)
    edge(x, y + h, x, y, 7)
    pts.append(pts[0])
    d = f"M {pts[0][0]:.1f},{pts[0][1]:.1f} "
    for p, c in itertools.pairwise(pts):
        mx, my = (p[0] + c[0]) / 2 + (rnd.random() - 0.5) * wob, (p[1] + c[1]) / 2 + (
            rnd.random() - 0.5
        ) * wob
        d += f"Q {mx:.1f},{my:.1f} {c[0]:.1f},{c[1]:.1f} "
    return d + "Z"


HEAD = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 1179" role="img" aria-label="{aria}">'
    "<defs>"
    '<linearGradient id="bg" x1="0" y1="0" x2="0.6" y2="1">'
    '<stop offset="0" stop-color="#F5EDE4"/><stop offset="1" stop-color="{SAND_BG}"/></linearGradient>'
    '<linearGradient id="aqua" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="{AQUA_L}"/><stop offset="0.55" stop-color="{AQUA_D}"/>'
    '<stop offset="1" stop-color="#2f8a90"/></linearGradient>'
    '<filter id="grain" x="-10%" y="-10%" width="120%" height="120%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="3" seed="{seed}" result="n"/>'
    '<feColorMatrix in="n" type="matrix" values="0 0 0 0 0.10  0 0 0 0 0.07  0 0 0 0 0.04  0 0 0 0.6 0" result="g"/>'
    '<feComposite operator="in" in="g" in2="SourceGraphic" result="m"/>'
    '<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="m"/></feMerge>'
    "</filter>"
    '<filter id="rel" x="-30%" y="-30%" width="160%" height="160%">'
    '<feDropShadow dx="6" dy="10" stdDeviation="10" flood-color="#382a1a" flood-opacity="0.25"/></filter>'
    "</defs>"
    '<rect width="860" height="1179" fill="url(#bg)"/>'
    '<ellipse cx="430" cy="1020" rx="360" ry="46" fill="{CUBAN}" opacity="0.18"/>'
)


def cover_strategia():
    s = HEAD.format(
        SAND_BG=SAND_BG,
        AQUA_L=AQUA_L,
        AQUA_D=AQUA_D,
        CUBAN=CUBAN,
        seed="4",
        aria="Palla di carta accartocciata accanto a un foglio disteso con righe in rilievo",
    )
    # ombre a terra
    s += f'<ellipse cx="262" cy="806" rx="188" ry="34" fill="{CUBAN}" opacity="0.28"/>'
    # — palla di slogan accartocciata —
    s += f'<path d="{blob(255, 620, 190, 182, 0.06, 7)}" fill="{PAPER_2}" stroke="{INK}" stroke-width="3" filter="url(#rel)"/>'
    rnd = random.Random(11)
    cx, cy = 255, 620
    for i in range(16):
        a1 = rnd.uniform(0, 2 * math.pi)
        a2 = a1 + rnd.uniform(1.2, 2.4)
        r1 = rnd.uniform(60, 175)
        r2 = rnd.uniform(60, 175)
        p1 = (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1 * 0.96)
        p2 = (cx + math.cos(a2) * r2, cy + math.sin(a2) * r2 * 0.96)
        mx = (p1[0] + p2[0]) / 2 + rnd.uniform(-46, 46)
        my = (p1[1] + p2[1]) / 2 + rnd.uniform(-46, 46)
        s += (
            f'<path d="M {p1[0]:.0f},{p1[1]:.0f} Q {mx:.0f},{my:.0f} {p2[0]:.0f},{p2[1]:.0f}" '
            f'fill="none" stroke="#7A5B44" stroke-opacity="0.5" stroke-width="{rnd.choice([2, 2.4, 3]):.1f}" stroke-linecap="round"/>'
        )
    s += f'<path d="M {cx - 120},{cy - 96} Q {cx - 20},{cy - 150} {cx + 90},{cy - 104}" fill="none" stroke="#FFFFFF" stroke-opacity="0.65" stroke-width="9" stroke-linecap="round"/>'
    # brandelli strappati
    s += f'<path d="{sheet(120, 350, 96, 30, 3, 21)}" fill="{CUBAN}" stroke="{INK}" stroke-width="2.4" transform="rotate(-14 168 365)" filter="url(#rel)"/>'
    s += f'<path d="{sheet(470, 300, 70, 24, 3, 23)}" fill="{FOAM}" stroke="{INK}" stroke-width="2.2" transform="rotate(9 505 312)" filter="url(#rel)"/>'
    # — foglio-piano con righe d'azione in rilievo —
    s += f'<path d="{sheet(430, 470, 330, 470, 4, 5)}" fill="{PAPER}" stroke="{INK}" stroke-width="3" filter="url(#rel)"/>'
    widths = [252, 214, 236, 178, 208, 140]
    y = 540
    for i, w in enumerate(widths):
        s += (
            f'<rect x="{470 + 3}" y="{y + 6}" width="{w}" height="26" rx="6" fill="{CUBAN}" opacity="0.45"/>'
            f'<path d="{sheet(470, y, w, 26, 2.2, 30 + i)}" fill="url(#aqua)" stroke="{INK}" stroke-width="2.4" filter="url(#grain)"/>'
        )
        s += (
            f'<path d="M {482},{y + 13} l6,7 l12,-15" fill="none" stroke="{PAPER_2}" '
            f'stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        y += 62
    s += f'<rect x="470" y="{y + 16}" width="150" height="13" rx="5" fill="{INK}" opacity="0.75"/>'
    s += "</svg>"
    return s


def cover_diagnosi():
    s = HEAD.format(
        SAND_BG=SAND_BG,
        AQUA_L=AQUA_L,
        AQUA_D=AQUA_D,
        CUBAN=CUBAN,
        seed="11",
        aria="Lente d\u2019ingrandimento di carta sopra cinque strati di carta strappata",
    )
    # — pila di strati (dal basso) —
    stack = [
        (150, 700, 560, 92, CUBAN, 0.9),
        (165, 606, 530, 92, FOAM, 0.95),
        (180, 512, 500, 92, NIAGARA, 0.85),
        (195, 418, 470, 92, PAPER, 1.0),
    ]
    for i, (x, y, w, h, col, op) in enumerate(stack):
        s += f'<path d="{sheet(x + 6, y + 9, w, h, 4, 40 + i)}" fill="{CUBAN}" opacity="0.30"/>'
        s += (
            f'<path d="{sheet(x, y, w, h, 4, 50 + i)}" fill="{col}" fill-opacity="{op}" '
            f'stroke="{INK}" stroke-width="2.8" filter="url(#rel)"/>'
        )
        for r in range(3):
            s += (
                f'<line x1="{x + 40}" x2="{x + w - 60}" y1="{y + 26 + r * 18}" y2="{y + 27 + r * 18}" '
                f'stroke="{INK}" stroke-opacity="0.22" stroke-width="2.2" stroke-dasharray="12 8"/>'
            )
    # strato superiore che si "alza" come una pagina girata
    s += f'<path d="{sheet(215, 300, 430, 108, 5, 61)}" fill="{SAND_BG}" stroke="{INK}" stroke-width="2.6" transform="rotate(-4 430 354)" filter="url(#rel)"/>'
    s += '<path d="M 260,352 Q 350,332 430,348 T 600,340" fill="none" stroke="#7A5B44" stroke-opacity="0.4" stroke-width="2.6" stroke-dasharray="14 9"/>'
    # — lente di carta —
    s += (
        f'<g transform="translate(492 268) rotate(30)">'
        f'<rect x="66" y="-24" width="210" height="48" rx="24" fill="{INK}" filter="url(#rel)"/>'
        f'<rect x="66" y="-24" width="210" height="30" rx="15" fill="#2c4a54"/></g>'
    )
    s += f'<circle cx="430" cy="190" r="120" fill="{AQUA_L}" opacity="0.22"/>'
    s += (
        f'<circle cx="430" cy="190" r="132" fill="none" stroke="{INK}" stroke-width="26" filter="url(#rel)"/>'
        f'<circle cx="430" cy="190" r="132" fill="none" stroke="{AQUA_D}" stroke-width="15"/>'
    )
    s += f'<path d="{blob(432, 186, 128, 128, 0.05, 71)}" fill="none" stroke="{INK}" stroke-opacity="0.35" stroke-width="2"/>'
    s += '<path d="M 366,120 Q 412,86 464,104" fill="none" stroke="#FFFFFF" stroke-opacity="0.75" stroke-width="12" stroke-linecap="round"/>'
    # "punto critico" rilevato sotto la lente
    s += f'<circle cx="432" cy="196" r="27" fill="#B85C4A" opacity="0.9" stroke="{INK}" stroke-width="2.6" filter="url(#grain)"/>'
    s += f'<path d="M 420,184 L 444,208 M 444,184 L 420,208" stroke="{PAPER_2}" stroke-width="4" stroke-linecap="round"/>'
    # briciole di carta
    for i, (x, y, w, h, col, rot) in enumerate(
        [
            (120, 900, 60, 22, FOAM, -8),
            (690, 860, 74, 26, CUBAN, 12),
            (600, 960, 52, 20, AQUA_D, -5),
            (210, 980, 44, 16, PAPER, 7),
        ]
    ):
        s += f'<path d="{sheet(x, y, w, h, 2.5, 80 + i)}" fill="{col}" stroke="{INK}" stroke-width="2" transform="rotate({rot} {x} {y})"/>'
    s += "</svg>"
    return s


(OUT / "cover-strategia-non-slogan.svg").write_text(cover_strategia(), encoding="utf-8")
(OUT / "cover-diagnosi-prima-di-roadmap.svg").write_text(
    cover_diagnosi(), encoding="utf-8"
)
print("copertine scritte in", OUT)
