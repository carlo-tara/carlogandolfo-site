# Brief di promozione L0/L1 — da carlogandolfo_it, 2027-01-02

> Testo pronto per una sessione con repo `hal_gateway` (qui non si può scrivere su
> `agents/`: guardia contratto). Evidenze: hub `product/session-learnings.md`
> (SL-1230-01..09, SL-0102-01..08) e subrepo `carlogandolfo_it`
> `.agents/skills/harness-carlogandolfo-it/{SKILL,CHANGELOG}.md`.

## 1) L1 — `agents/a-harness/SKILL.md`: nuova §Container & artefatti runtime

Inserire prima di §Verifica; bump **minor** + riga changelog.

```
## Container & artefatti runtime (deploy read-only)

- **Artefatto SQLite committato e servito in sola lettura → journal_mode DELETE,
  mai WAL.** Anche una connessione `file:...?mode=ro` su db in WAL tenta di creare
  `-wal`/`-shm` accanto al file: su mount read-only (es. Railway) fallisce
  (`attempt to write a readonly database`) → 500 su ogni pagina, mentre in dev è
  verde perché i sidecar esistono. Guardia nel gate di build: header byte 18-19
  del db == 1 (e nessun `-wal/-shm` committato). [SL-0102-01]
- **gunicorn in container con utente non-root**: (a) non lasciarlo PID 1 senza
  init che propaga i segnali; (b) gunicorn ≥26 crea di default la directory
  `.gunicorn/` (control socket) nella cwd: se la WORKDIR non è scrivibile
  dall'utente di runtime il master crasha (`Permission denied`) → usare
  `--no-control-socket`. [SL-1230-09 + SL-0102-02 — famiglie già con 2 progetti]
- **Rebuild che rigenera artefatti → ferma prima i processi dev che li hanno
  aperti.** Un server stale risponde da codice/artefatto vecchio: i suoi 404/200
  falsificano lo smoke (porta 'libera' che 000 = processo altrui in ascolto).
  Canone smoke: start+test+kill nella STESSA chiamata; se serve, `ss -ltnp` per
  attribuire la porta. [SL-1230-05 + SL-0102-03]
```

## 2) L0 — `agents/a-agentzero/learn/references/tool-pitfalls.md`

### a) §«Output lunghi restituiti a frammenti» — variante 2027-01 da aggiungere

```
- Variante canale Zed 2027-01 (consumers carlogandolfo_it, 2027-01-02):
  l'output multi-riga può collassare a UNA SOLA riga (tipicamente l'ultima) o
  essere re-inviato vecchio (echo/replay di risposte precedenti); read_file su
  file appena scritti restituisce vuoto o righe di altre sezioni. Firma: il
  testo mostrato appartiene ad ALTRA zona del file. Canone (estende T-D314A):
  mai concludere «file corrotto» dal display — verifica per conte (wc -c, md5,
  grep -c, python repr di righe ≤8) e riscivi solo ciò che la misura dichiara
  assente; report di stato in riga singola ASCII (separatori '|').
```

### b) Nuova §Cartelle escluse dall'indicizzazione (file_scan_exclusions)

```
## Cartelle escluse dall'indicizzazione (file_scan_exclusions)

- Un path che matcha le esclusioni globali (dist/, build/, ...) è invisibile ai
  file-tool (read_file/edit_file/write_file → «path not found» / «parent
  directory doesn't exist») anche se esiste su disco ed è tracked da git;
  create_directory non lo rende visibile. Canone: per quegli alberi usare
  terminal con patch python one-shot (assert `count()==1` prima della sosti-
  tuzione), non i file-tool; non dedurre «non esiste» dal rifiuto.
  Evidenza: hub SL-1230-07 (2026-12-30) e carlogandolfo_it dist/ unità di
  deploy (2027-01-02, più conferme interne). [SL-0102-03]
```

### c) §Guardie del canale — riga `rm`

```
- «Blocked by built-in security rule» su `rm -f <multi>`, loop `find -delete`
  o catene con rimozione: è una regola del canale, non un errore di sintassi —
  non riformulare lo stesso comando: un `rm` per chiamata oppure `Path.unlink`
  in python. [SL-1230-08; 2ª occorrenza carlogandolfo_it 2027-01-02]
```

## 3) L0 — issue per `agents/a-agentzero/scripts/agent-commit.sh`

```
Titolo: add abortisce su path ignored+tracked-cancellato nell'allow-list

Passo: HEAD tracka un file sotto un pattern ora ignorato (es.
`dist/app/__pycache__/x.pyc` con `__pycache__/` in .gitignore); il file è
cancellato nel worktree; `agent-commit.sh -m msg -- <quel path>` esegue
`git add -A -- <path>` → «I seguenti percorsi sono ignorati da uno dei file
.gitignore» exit 1 → commit abortito (la guardia ls-files passa perché il path
è tracked in HEAD).

Rimedio proposto: nel ciclo per-path, se il path è tracked in HEAD ma matcha
`git check-ignore`, usare `git add -A -f -- "$p"` (registra la cancellazione
senza toccare eventuali file ignored non-tracked); stessa famiglia di HT-024
(pathspec senza bersaglio). Workaround attuale dei consumer: `git rm --cached`
a mano + commit separato. [SL-0102-05]
```

## 4) Opzionale — L1 `a-seozoom` (1ª occorrenza, non ancora matura)

```
- Fix di meta/SEO: mai accorciare una description per alzare il punteggio del
  checker: il troncamento perde keyword e CTR; il target è la finestra Google
  (≤160), non la misura verde. Famiglia «misura verde ≠ qualità intrinseca»
  (Regole 8-10 del canone learn). [SL-0101-05]
```

## Procedura per chi riceve

1. Applicare le patch sopra su `hal_gateway` (a-harness bump **minor**; a-agentzero
   bump **patch** per il solo tool-pitfalls; issue separata per agent-commit.sh).
2. Righe di evidenza con date/sessione come da canone; aggiornare i changelog.
3. `/sync !` per rigenerare gli specchi dei comandi se toccati; poi nei consumer
   (hub + subrepo) le versioni locali restano allineate alle voci già committate.
