# ToDo — carlogandolfo.it

| P | p | id | item |
| - | - | -- | ---- |
| P1 | [ ] | `cg-domain-check` | Verificare `https://carlogandolfo.it/*` da una rete con DNS: il deploy 58c39b2 è verde sul dominio di servizio (`carlogandolfo-site-production-*.up.railway.app`), ma dal sandbox HAL il dominio custom non risolve (Cloudflare, curl exit 6). |
| P2 | [ ] | `cg-legacy-purge` | Rimuovere le cartelle legacy in radice (`index.html`, `approccio/`, `scritti/`, `strategia/`, `sostenibilita/`, `assets/` se duplicata) solo dopo la verifica del dominio → closes `cg-domain-check`. |
| P2 | [ ] | `hal-consumers-list` | (owner, HAL) Aggiungere `/var/www/carlogandolfo/carlogandolfo_it` a `agents/consumers.list` in `hal_gateway` perché il repo entri nell'allineamento periodico del contratto fence. |
