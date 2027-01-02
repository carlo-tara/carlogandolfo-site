# ToDo — carlogandolfo.it

| P | p | id | item |
| - | - | -- | ---- |
| P1 | [ ] | `cg-domain-check` | Verificare `https://carlogandolfo.it/*` da una rete con DNS: il deploy 58c39b2 è verde sul dominio di servizio (`carlogandolfo-site-production-*.up.railway.app`), ma dal sandbox HAL il dominio custom non risolve (Cloudflare, curl exit 6). |
| P2 | [ ] | `cg-legacy-purge` | Rimuovere le cartelle legacy in radice (`index.html`, `approccio/`, `scritti/`, `strategia/`, `sostenibilita/`, `assets/` se duplicata) solo dopo la verifica del dominio → closes `cg-domain-check`. |
| P2 | [ ] | `hal-consumers-list` | (owner, HAL) Aggiungere `/var/www/carlogandolfo/carlogandolfo_it` a `agents/consumers.list` in `hal_gateway` perché il repo entri nell'allineamento periodico del contratto fence. |
| P2 | [ ] | `promo-l0l1` | #hal Promozione a L0/L1 (da sessione carlogandolfo_it 2027-01-02, senza attendere 2 prove — vedi risposta /learn): L1 a-harness §container-read-only: famiglia gunicorn (SL-1230-09 PID1 + SL-0102-02 --no-control-socket = gia 2 progetti) + SL-0102-01 artefatto SQLite committato in journal DELETE (guardia header byte 18-19 nel gate). L0 tool-pitfalls: §file_scan_exclusions (SL-0102-03/SL-1230-07b), §000≠giù/DNS selettivo (SL-0102-06, 2a conferma famiglia SL-1221), §rm bloccato→rm singoli (SL-1230-08, 2a conferma). L0 fix script: agent-commit.sh su path ignored+deleted (SL-0102-05, sorella HT-024). Rinforzi gia coperti a L0 (non nuove voci): virgole laya, output a frammenti. Testo pronto: `docs/hal-promotion-brief.md`. |
| P3 | [ ] | `dev-deps` | Pillow vive solo nel `.venv` (gen_article_panels.py usa import dinamico): se gli script copertine diventano routine, aggiungere `requirements-dev.txt` dedicato agli strumenti di sviluppo. |
