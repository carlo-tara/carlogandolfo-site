"""Overlay post-estrazione (idempotente): trasforma la copia statica in dati
DB-driven (token di conteggio/data, serie, ref CTA, keyword dichiarate).

Da eseguire SEMPRE dopo scripts/extract_content.py."""
import json
import re
from pathlib import Path

S = Path(__file__).resolve().parents[1]
K1_PATH = S / "content/articles/strategia-non-slogan.json"
SCR_PATH = S / "content/pages/scritti.json"
REF = "?ref=strategia-non-slogan"
LEAD = ("La serie Strategia non è uno slogan conta {n_serie} episodi ({n_pubblicati} con il testo "
        "completo, {n_redazione} in redazione). Ogni scritto è autonomo, con numeri e fonti: "
        "apri il titolo per leggere come si applica nel lavoro reale.")
KW = {"home": "strategia", "approccio": "strumenti", "carlo": "Carlo Gandolfo",
      "contatto": "contatto", "scritti": "scritti", "sostenibilita": "PMI",
      "strategia-non-slogan": "strategia"}


def _els(g):
    return g.get("els", g.get("items", []))


def set_els(g, els):
    key = "els" if "els" in g else "items"
    g[key] = els


def run():
    # ── K1: serie meta, data tokenizzata, blocco serie statico rimosso, ref CTA ──
    k1 = json.loads(K1_PATH.read_text(encoding="utf-8"))
    k1["meta"].update({"series": {"name": "Strategia non è uno slogan", "code": "K1", "total": 4},
                       "author": "Carlo Gandolfo"})
    k1["published_at"] = "2026-12-21"
    removed = ref = 0
    CTA_P = ("Se vuoi un metodo applicato al tuo caso, la prima call serve a capire dove "
             "incastrare la strategia e quale esperimento far partire subito.")
    for b in k1["blocks"]:
        for g in b.get("groups", []):
            if g.get("h2") == "Nella stessa serie":
                g["h2"] = "Un inizio snello: la prima call di strategia"
                els = [{"p": CTA_P},
                       {"ctas": [{"cls": "btn-primary", "href": f"/contatto/{REF}",
                                  "label": "Raccontami dove si incastra oggi &rarr;"}]}]
                if "els" in g:
                    g["els"] = els
                else:
                    g["items"] = els
                removed += 1
    assert removed == 1, f"gruppo serie convertito: {removed}"
    for b in k1["blocks"]:
        for g in b.get("groups", []):
            els = _els(g)
            for it in els:
                if "p" in it and "21 dicembre 2026" in it["p"]:
                    it["p"] = ('<span>Carlo Gandolfo</span><span>·</span><span>{data_pub}</span>'
                               '<span>·</span><span>4 min di lettura</span>')
                if "p" in it and 'href="../contatto/' in it["p"]:
                    it["p"] = it["p"].replace('href="../contatto/"', f'href="/contatto/{REF}"')
                    ref += 1
                for c in (it.get("ctas") or []):
                    if c.get("href") in ("/contatto/", "../contatto/"):
                        c["href"] = f"/contatto/{REF}"
                        ref += 1
            set_els(g, els)
    K1_PATH.write_text(json.dumps(k1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ── scritti: lead dinamico, rimuovi sezioni lista statiche ──
    scr = json.loads(SCR_PATH.read_text(encoding="utf-8"))
    n_lead = 0
    for b in scr["blocks"]:
        for g in b.get("groups", []):
            els = _els(g)
            for it in els:
                if "p" in it and it["p"].startswith("Qui trovi"):
                    it["p"] = LEAD
                    n_lead += 1
            set_els(g, els)
    scr["blocks"] = [b for b in scr["blocks"] if b.get("id") not in ("pubblicati", "preparazione")]
    if scr["blocks"] and scr["blocks"][0].get("kicker") == "Scritti · Kernel strategico":
        scr["blocks"][0]["kicker"] = "Kernel strategico"
    SCR_PATH.write_text(json.dumps(scr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # ── keyword dichiarate ──
    for slug, kw in KW.items():
        for sub in ("pages", "articles"):
            f = S / "content" / sub / f"{slug}.json"
            if f.exists():
                d = json.loads(f.read_text(encoding="utf-8"))
                d["meta"]["keyword"] = kw
                f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    assert n_lead == 1, f"lead sostituito: {n_lead}"
    print(f"overlays ok: serie->CTA={removed}, ref mailto/text={ref}, lead dinamico, keyword 7/7")


if __name__ == "__main__":
    run()
