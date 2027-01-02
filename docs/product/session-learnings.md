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
