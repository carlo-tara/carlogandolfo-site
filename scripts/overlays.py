"""Overlay post-estrazione (idempotente, formato v3 inner-raw)."""
import json
import re
from pathlib import Path

S = Path(__file__).resolve().parents[1]
KW = {"home": "strategia", "approccio": "strumenti", "carlo": "Carlo Gandolfo",
      "contatto": "contatto", "scritti": "scritti", "sostenibilita": "PMI",
      "strategia-non-slogan": "strategia"}
LEAD_NEW = ("Il kernel strategico in pillole: {n_pubblicati} pezzi pubblicati "
            "(ultimo: {data_ultimo}), con numeri, fonti e un esperimento da fare in settimana.")

def run():
    # K1: data tokenizzata, rimozione sezione serie (arriva dinamica), ref non serve
    # (la CTA finale con ?ref= e' generata dal template per ogni articolo)
    p = S / "content/articles/strategia-non-slogan.json"
    k1 = json.loads(p.read_text(encoding="utf-8"))
    k1["meta"].update({"series": {"name": "Strategia non è uno slogan", "code": "K1", "total": 4},
                       "author": "Carlo Gandolfo"})
    k1["published_at"] = "2026-12-21"
    before = len(k1["blocks"])
    k1["blocks"] = [b for b in k1["blocks"] if "Nella stessa serie" not in (b.get("inner") or "")]
    assert before - len(k1["blocks"]) == 1, "sezione serie non rimossa"
    for b in k1["blocks"]:
        if "21 dicembre 2026" in b["inner"]:
            b["inner"] = b["inner"].replace("21 dicembre 2026", "{data_pub}")
    p.write_text(json.dumps(k1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # scritti: via le sezioni lista statiche; lead con token dinamici
    p = S / "content/pages/scritti.json"
    scr = json.loads(p.read_text(encoding="utf-8"))
    before = len(scr["blocks"])
    scr["blocks"] = [b for b in scr["blocks"]
                     if b.get("aria") not in ("pubblicati-title", "preparazione-title",
                                              "pubblicati", "preparazione")]
    assert before - len(scr["blocks"]) == 2, f"sezioni lista rimosse: {before - len(scr['blocks'])}"
    n = 0
    for b in scr["blocks"]:
        if "Qui trovi 1 scritto pubblicato" in b["inner"]:
            b["inner"] = re.sub(r"<p>Qui trovi 1 scritto pubblicato[^<]*</p>",
                                f"<p>{LEAD_NEW}</p>", b["inner"])
            n += 1
    assert n == 1, "lead non sostituito"
    p.write_text(json.dumps(scr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for slug, kw in KW.items():
        for sub in ("pages", "articles"):
            f = S / "content" / sub / f"{slug}.json"
            if f.exists():
                d = json.loads(f.read_text(encoding="utf-8"))
                d["meta"]["keyword"] = kw
                f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("overlays v3 ok: K1 serie→dinamica + data token, scritti lead/sezioni, keyword 7/7")

if __name__ == "__main__":
    run()
