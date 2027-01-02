# ToDo — carlogandolfo.it

| P | p | id | item |
| - | - | -- | ---- |
| P1 | [ ] | `cg-domain-check` | Verificare `https://carlogandolfo.it/*` da una rete con DNS: il deploy 58c39b2 è verde sul dominio di servizio (`carlogandolfo-site-production-*.up.railway.app`), ma dal sandbox HAL il dominio custom non risolve (Cloudflare, curl exit 6). |
| P2 | [ ] | `cg-legacy-purge` | Rimuovere le cartelle legacy in radice (`index.html`, `approccio/`, `scritti/`, `strategia/`, `sostenibilita/`, `assets/` se duplicata) solo dopo la verifica del dominio → closes `cg-domain-check`. |
| P2 | [ ] | `hal-consumers-list` | (owner, HAL) Aggiungere `/var/www/carlogandolfo/carlogandolfo_it` a `agents/consumers.list` in `hal_gateway` perché il repo entri nell'allineamento periodico del contratto fence. |
| P3 | [ ] | `promo-l0l1` | #hal RESIDUO promozione L0/L1 (grosso chiuso 2027-01-02: a-harness 1.13.x ha assorbito §Container [SL-0102-01/02/03]; tool-pitfalls ha §file_scan_exclusions e guardie rm). Restano: (a) riga «000/DNS selettivo ≠ guasto» (SL-0102-06) nel canonico; (b) fix agent-commit.sh su path ignored+deleted (SL-0102-05, famiglia HT-024). |
| P3 | [ ] | `dev-deps` | Pillow vive solo nel `.venv` (gen_article_panels.py usa import dinamico): se gli script copertine diventano routine, aggiungere `requirements-dev.txt` dedicato agli strumenti di sviluppo. |
