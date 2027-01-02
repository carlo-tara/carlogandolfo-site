import pathlib
import re

k1 = "carlogandolfo_it/_lab/approfondimento-strategia-non-slogan.html"
k2 = "carlogandolfo_it/_lab/approfondimento-diagnosi-prima-di-roadmap.html"


def apply(path, reps):
    s = pathlib.Path(path).read_text(encoding="utf-8")
    for a, b in reps:
        if a not in s:
            print("MISS", path, "::", a[:60])
        s = s.replace(a, b)
    pathlib.Path(path).write_text(s, encoding="utf-8")


r1 = (
    "ricostruisce la distanza tra slogan e strategia in un kernel: diagnosi del problema, politica guida, "
    "azioni coerenti. Il libro raccoglie decenni di analisi di casi, e la diagnosi è il primo pezzo del "
    "&laquo;kernel&raquo; (diagnosi, politica guida, azioni coerenti): le organizzazioni che la formulavano "
    "prima degli obiettivi mostravano esiti positivi circa il doppio più spesso — è il dato &laquo;2×&raquo; "
    "già citato in apertura dell'articolo, che qui vale come promemoria del risultato medio, non come "
    "previsione sul singolo caso. La precedenza della diagnosi non è una preferenza stilistica: è un ordine "
    "empirico, che il metodo su cui lavoro segue alla lettera (diagnosi, crux, politiche guida, quotidiano)."
)
n1 = (
    "ricostruisce la distanza tra slogan e strategia in un kernel: diagnosi del problema, politica guida, "
    "azioni coerenti. Le organizzazioni che formulavano la diagnosi prima degli obiettivi mostravano esiti "
    "positivi circa il doppio più spesso — è il dato &laquo;2×&raquo; già citato in apertura dell'articolo, "
    "qui come promemoria del risultato medio, non come previsione sul singolo caso. La precedenza della "
    "diagnosi non è una preferenza stilistica: è un ordine empirico, che il metodo che uso segue alla lettera."
)

r3 = (
    "Chi deve comprare parla il linguaggio dei problemi, non quello dei manifesti. Una strategia scritta in "
    "forma di slogan non incontra nemmeno il vocabolario di chi la dovrebbe pagare. Qui sotto il grafico con i dati: "
    "a sinistra il mio grafico D3 (dati veri, interattivo), a destra la stessa informazione in versione cartapesta."
)
n3 = (
    "Chi deve comprare parla il linguaggio dei problemi, non quello dei manifesti: il grafico sotto confronta "
    "i due vocabolari."
)

apply(k1, [(r1, n1), (r3, n3)])

r2a = (
    "C'è un concetto dell'economia delle informazioni che spiega bene questo ordine di grandezza: il valore di "
    "un'azione sta nelle opzioni che chiude. Una roadmap tracciata senza diagnosi non chiude nessuna opzione: "
    "le rimanda. E il rinvio ha un prezzo che l'economia del software conosce da decenni."
)
n2a = (
    "Il valore di un'azione sta nelle opzioni che chiude. Una roadmap senza diagnosi non chiude opzioni: le "
    "rimanda, e il rinvio ha un prezzo che l'economia del software conosce da decenni."
)
r2b = (
    "nella domanda che lo precede: quali ricerche esistono già, chi le sta servendo oggi, con quale qualità, e "
    "quale valore posso aggiungere io. Chi salta questo ordine paga il prodotto di due errori: il costo della "
    "pagina sbagliata e il costo di non avere la pagina giusta."
)
n2b = (
    "nella domanda che lo precede: quali ricerche esistono già, chi le serve oggi, con quale qualità. Chi salta "
    "questo ordine paga due volte: la pagina sbagliata, e l'assenza di quella giusta."
)
r2c = (
    "— questo è il trade-off, dichiarato: la diagnosi non produce traffico, e non deve prometterlo. Produce la "
    "condizione perché il traffico successivo non venga sprecato."
)
n2c = ". È il trade-off dichiarato della pratica: la diagnosi non produce traffico, e non deve prometterlo."

r2d = (
    "Due letture, entrambe vere: chi ha bisogno della diagnosi spesso non conosce il nome della pratica, e "
    "l'audit non è il prodotto finale — è la parte che impedisce di comprare lavoro spazzatura. Il valore della "
    "diagnosi non sta nel mercato che ha, ma nelle decisioni che abilita."
)
n2d = (
    "Due letture, entrambe vere: chi ha bisogno della diagnosi spesso non ne conosce il nome; e l'audit non è il "
    "prodotto, è la parte che impedisce di comprare lavoro spazzatura. Il suo valore sta nelle decisioni che abilita."
)

apply(k2, [(r2a, n2a), (r2b, n2b), (r2c, n2c), (r2d, n2d)])

for p in (k1, k2):
    t = re.sub(
        r"<!--.*?-->", "", pathlib.Path(p).read_text(encoding="utf-8"), flags=re.DOTALL
    )
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\s+", " ", t).replace("&laquo;", "«").replace("&raquo;", "»").strip()
    print(p.split("/")[-1], "→", len(t), "caratteri visibili")
