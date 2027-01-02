---
name: harness-carlogandolfo-it
extends: a-harness
version: 1.4.2
extends-version: 1.13.2
description: >-
  Delta harness per il sito dinamico carlogandolfo.it (subrepo autonomo, stack
  content/JSON → build.py → site.db + dist/ + gate hal_seo, Flask/gunicorn):
  Platform API Makefile alla radice, N/A documentati (test-int/e2e, parity),
  progress docs/product/state/agent-progress.md, glossario docs/glossary.md.
  Usare quando: lavoro ingegneristico su questo repo (build, gate, commit,
  deploy, debito di lint) o quando serve la catena L0→L1→L2 del sito.
  Invocabile come skill L2 di harness di progetto.
---

# harness-carlogandolfo-it — L2

Eredita da `a-harness` (L1 → L0 `a-agentzero`) procedure, gate e rituali; qui vivono
solo i **delta di progetto**. Catena di caricamento all'avvio: L0 → L1 → L2.

## Progetto

| Campo           | Valore                                                                                                                                                                                                                                                     |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Repo            | `/var/www/carlogandolfo/carlogandolfo_it` — repo git autonomo; hub brand: `/var/www/carlogandolfo` (consumer HAL, suo L2: `.agents/harness-carlogandolfo`)                                                                                                 |
| Stack           | `content/*.json` → `scripts/build.py` → `dist/{site.db, static/, sitemap.xml, llms.txt}`; serving: Flask (`dist/app/server.py`, gunicorn), deploy Docker single-stage + Railway (Root Directory = `dist`), CDN Cloudflare                                  |
| Fonte contenuti | `content/` (pagine, articoli, `_ld/`, `settings.global.json`).                                                                                                                                                                                             |
| Deploy unit     | `dist/` committata: fonti (`app/`, `assets/`, `robots.txt`) + riferimenti docker (`Dockerfile`, `railway.json`, `requirements.txt`) + artefatti di build (`site.db`, `static/`, `sitemap.xml`, `llms.txt`) — gli artefatti si rigenerano solo con la build |
| Profilo         | minimal (nessun test framework: il gate è la build)                                                                                                                                                                                                        |

## Percorsi locali

| Percorso                                   | Uso                                                  |
| ------------------------------------------ | ---------------------------------------------------- |
| `Makefile`                                 | Platform API — unico punto di invocazione dei gate   |
| `docs/glossary.md`                         | linguaggio onnicomprensivo del progetto              |
| `docs/product/state/agent-progress.md`     | progress di sessione (formato L1 `session-progress`) |
| `.agents/skills/harness-carlogandolfo-it/` | questa L2 (SKILL + CHANGELOG)                        |

## Platform API (target → comando reale)

| Target                     | Comando                                    | Nota                                                                                                                                                                                                                                                                                                         |
| -------------------------- | ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `make build` / `test-unit` | `scripts/build.py`                         | valida meta (keyword/og/blocchi), rigenera gli artefatti dentro `dist/` (DB, asset content-hashati in `static/`, sitemap, llms), verifica il journal di `site.db` (DELETE, mai WAL), esegue il **gate hal_seo** (meta_check/geo_check/schema_check via test_client): FAIL se una pagina pubblicata non passa |
| `make lint` / `types`      | ruff (PATH utente) / pyright con **GUARD** | lint esegue ed è oggi **rossa** per 25 segnalazioni di stile pregresse su `app/`+`scripts/` (14 auto-fixabili con `--fix`; debito preesistente, non introdotto dal bootstrap); pyright assente → SKIP                                                                                                        |
| `make check-secrets`       | scan base dei versionati                   | `.env`, `.pem`, chiavi private nel contenuto                                                                                                                                                                                                                                                                 |
| `make pre-commit`          | `check-secrets` + `test-unit`              | gate di commit: la build verde è il prerequisito                                                                                                                                                                                                                                                             |
| `make ready-for-review`    | `check-standards` + target test            | include i N/A dichiarati (echo SKIP, non silenzio)                                                                                                                                                                                                                                                           |
| `make serve`               | `dist/app/server.py`                       | dev, `PORT ?= 8080`                                                                                                                                                                                                                                                                                          |

## N/A documentati

- `test-int`: nessuna suite separata — la copertura server-side la fa il gate hal_seo
  dentro `build.py` (Flask test_client). Aggiungere suite solo se compare logica di
  route non banale (oggi: redirect canonici, cache header, 404).
- `test-e2e`: nessun browser; la verifica end-to-end è il ciclo Railway documentato in
  `README §Deploy` (healthcheck `/healthz`).
- Parità con le pagine legacy: baseline `diff = 0` su 5/7 pagine (2 diverse by-design,
  liste generate da DB) — documentato in `README`, non è un target make; le cartelle
  legacy si eliminano dopo il deploy verificato.

## Politica di autonomia

- **Auto** (con gate verde): edit di `content/**`, `dist/app/**`, `scripts/`, esecuzione di
  `make build/test-unit/lint`, aggiornamento di `docs/product/state/agent-progress.md`.
- **Chiedere prima**: toccare i riferimenti docker in `dist/` (`Dockerfile`,
  `railway.json`, `requirements.txt`); push a Railway o trigger di deploy; modifiche a
  `settings.global.json` (identità/nav/footer); eliminazione delle cartelle legacy in
  radice; edit a mano degli artefatti generati in `dist/` (`static/`, `site.db`,
  `sitemap.xml`, `llms.txt`).
- **Mai**: modificare il canonico `/var/www/hal_gateway` (guardia contratto HAL);
  editare i tratti tra i fence `hal-contract` in `AGENTS.md` (rigenerarli con
  `python3 /var/www/hal_gateway/agents/scripts/hal-contract.py [--apply] /var/www/carlogandolfo/carlogandolfo_it`).

## Invarianti di deploy (imparate in sessione, 2027-01-02)

- La famiglia db-read-only (journal DELETE + guardia header nel gate), gunicorn
  `--no-control-socket` e smoke start+test+kill/`ss -ltnp` sono **canone L1**:
  `a-harness` §Container & artefatti runtime (SL-0102-01/02/03). Qui restano le
  specificita' del sito:
- Verifica post-deploy: usare il dominio di servizio `carlogandolfo-site-production-*.up.railway.app`
  (nome con hash, vedi `railway domain`). Da questo sandbox `carlogandolfo.it` non risolve
  (DNS assente, curl exit 6): **000 ≠ sito giù**; il dominio custom passa da Cloudflare e
  va verificato da rete con DNS.
- Smoke test locale: il server legge l'env `PORT` (default 8090), non flag `--port`;
  liberare/riusare la porta prima di rilanciare (server paralleli falsano i 404).
- Tooling: canone L0 (tool-pitfalls §file_scan_exclusions e §output a frammenti/troncamento
  multibyte) — in pratica: `dist/` si modifica solo via terminal/python, e l'integrita'
  dei file si verifica per conte, non per anteprima.

## Metodo (anti round-trip)

- Alla seconda occorrenza dello stesso errore: fermare il retry, leggere usage/help del
  tool, passare al fallback documentato (es. `dist/` bloccata dai file-tool → python
  one-shot via terminal; Laya → solo CLI con path esatto e opzioni senza virgole).
- Integrità file verificata per conte (`wc -c`, `grep -c`, hash), mai per anteprima:
  l'output del terminal a volte mostra solo l'ultima riga e i file «corrotti» erano integri.
- Dopo ogni mutazione rilevante aggiornare l'ancora di stato (HEAD, versione skill)
  in `docs/product/state/agent-progress.md`, così i turni lunghi non ri-derivano lo stato.
- Prima di proporre una promozione L0/L1: grep dei termini chiave nel reference di
  destinazione (le regole «già canone» vanno marcate rinforzo/2ª evidenza, non riproposte).
- La promozione si consegna come brief versionato nel consumer
  (`docs/hal-promotion-brief.md`: patch pronta nel target, evidenze SL, issue separata
  per gli script, procedura per chi riceve) — mai come patch a caldo fuori sede.
- «Errori» in Zed non equivale a gate rosso: il language server segnala `Optional`
  (`spec is None`, `.group(0)` senza guardia) e import non risolvibili che ruff
  ignora — su richiesta di fix controllare ENTRAMBI (gate + strumento diagnostics).
  Per pacchetti risolti solo a runtime (`sys.path`) o dipendenze opzionali usare
  `importlib.import_module` (try/except e installazione nel .venv non liberano il LS).
- `_lab/` è sandbox personale in repo **pubblico**: foto (`_lab/photo/`, EXIF) e
  screenshot (`_lab/shots/`) restano esclusi dal git; prima di tracciare una cartella
  nuova verificare visibilità remota, dimensione e tipi di contenuto.

- Verdetto Laya che non torna col voto: con STRATEGY_C a due pass la stdout puo'
  echeggiare il primo verdetto mentre il DB conserva il secondo — oracolo su
  `laya_calls.response_json` (`$.selected`) prima di dubitare del voto.
- Push su repo condiviso: uscita pulita senza rifiuto non prova l'atterraggio
  (`ls-remote` e' l'oracolo); se il ramo locale e' stato riscritto in parallelo il
  retry e' ri-commit+ri-push; fetch e push dello stesso repo mai nello stesso batch.
## Deleghe (catalogo nel fence)

Lavoro di dominio → skill L1 dal catalogo in `AGENTS.md`, on-demand:

- contenuti/meta/geo → **a-seozoom**; tono e copy → le skill hub `copywriter-carlogandolfo`
  e `carlogandolfo-uiux` (risiedono nel repo hub, non qui); discovery/PRD → **a-product**;
  knowledge/docs → **a-knowledge**.

## Verifica

```bash
make test-unit                    # build + gate hal_seo (il vero QA del sito)
make -n ready-for-review          # ispezione gate senza esecuzione
python3 /var/www/hal_gateway/agents/scripts/hal-contract.py /var/www/carlogandolfo/carlogandolfo_it  # fence: nessun drift
```
