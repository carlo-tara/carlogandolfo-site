# Session learnings — carlogandolfo.it

> Changelog dei pattern appresi, in formato `learn` (scope `project`). Solo incrementale.

## 2027-01-02 — deploy read-only (Railway)

- **SQLite committato come artefatto read-only deve restare in journal mode DELETE.**
  Con `PRAGMA journal_mode=WAL` il server apre il DB in `mode=ro` ma SQLite crea/scrive
  `-wal`/`-shm`: sul mount read-only di Railway → `attempt to write a readonly database`
  → 500 su tutte le pagine. Fix in `scripts/build.py` (commit 58c39b2).
- **gunicorn su FS read-only richiede `--no-control-socket`.** Di default crea `.gunicorn/`
  nella cwd (`/srv/site` non scrivibile per l'utente `site`) → crash del master.
- **Dal sandbox HAL `carlogandolfo.it` non risolve** (nessun DNS outbound, curl exit 6):
  `000` non significa sito giù. Verificare sempre sul dominio di servizio
  `carlogandolfo-site-production-*.up.railway.app`.
- **Il tooling file non indicizza `dist/`** (global `file_scan_exclusions`):
  `read_file`/`edit_file`/`write_file` falliscono; edit via `python3` in terminal.
- **L'output del terminal tronca file con glifi Unicode**: `cat`/`sed` mostrano solo
  l'ultima riga; verificare dimensioni con `wc -c` e contenuto dumpando su file.
- **Disciplina anti round-trip (SL-0102-08)** stato:canone sev:P3 [harness][metodo] — alla
  seconda occorrenza dello stesso errore cambiare metodo (help del tool, grep/wc, fallback);
  integrità file verificata solo per conte (byte/linee/hash), non per anteprima del terminal;
  ancora di stato (HEAD, versione skill) aggiornata in agent-progress dopo ogni mutazione.
  Appreso da: riflessione su lag segnalato dall'utente (2027-01-02). [learn:safe]

- **Prima di proporre una promozione L0/L1, grep del reference di destinazione**
  stato:canone sev:P2 [harness][learn] — «virgole Laya», «output a frammenti» e
  «conta non guardare» che avevo candidato a L0 sono **gia' canone** in
  `tool-pitfalls.md` (righe 18/129/50 della copia hub). Se la regola esiste gia'
  li', la voce locale si marca *rinforzo / 2a evidenza*, non si ripropone.
  Appreso da: valutazione promozioni 2027-01-02. [learn:safe]
- **La promozione si consegna come brief versionato, non come patch a caldo**
  stato:canone sev:P2 [harness][learn][git] — da consumer non si tocca `agents/`
  del canonico. Il formato che attraversa il confine: `docs/hal-promotion-brief.md`
  con patch gia' scritta nel target, evidenze SL datate, issue separata per gli
  script e «procedura per chi riceve» (version bump + changelog + `/sync !`).
  Appreso da: preparazione brief 2027-01-02. [learn:safe]


- **Diagnostica Zed ≠ ruff (SL-0102-11)** stato:canone sev:P2 [harness][zed] — il
  language server vede `Optional` e import non risolvibili che ruff ignora: su richiesta
  «errori» controllare gate E diagnostics sui file; import runtime-opzionali →
  `importlib.import_module`. Appreso da: fix script 2027-01-02 (8ccfce3). [learn:safe]
- **Repo pubblico: ispezione prima del tracking (SL-0102-12)** stato:canone sev:P2
  [harness][git] — prima di tracciare una cartella nuova verificare visibilita remota,
  dimensione e tipi: 20 MB di foto personali con EXIF sono rimasti fuori dal git
  (.gitignore mirato). Appreso da: commit _lab 2027-01-02 (dc4e68c). [learn:safe]


- **Laya: stdout ≠ verdetto salvato (SL-0102-13)** stato:canone sev:P3 [laya] — con
  secondo pass ensemble la CLI echeggia il verdetto del primo; l'oracolo e'
  `laya_calls.response_json` (`$.selected`). Voto inatteso → query di riscontro,
  non ipotesi. Appreso da: /commit push 2027-01-02. [learn:safe]
- **Push: uscita pulita ≠ atterraggio (SL-0102-14)** stato:canone sev:P3 [harness][git] —
  ls-remote unico oracolo post-push; su ramo condiviso la sessione parallela puo'
  riscrivere HEAD locale (retry = ri-commit); fetch/push mai nello stesso batch.
  Appreso da: commit hub a760b6a 2027-01-02. [learn:safe]
