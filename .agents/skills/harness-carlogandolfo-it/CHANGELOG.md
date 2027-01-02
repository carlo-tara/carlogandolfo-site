# Changelog

Tutte le modifiche rilevanti a **harness-carlogandolfo-it** sono documentate in questo file.

Formato basato su [Keep a Changelog](https://keepachangelog.com/it/1.0.0/) e versionamento semantico [SemVer](https://semver.org/lang/it/).

## [1.4.2] - 2027-01-02

### Aggiunto (/learn !)
- §Metodo += due regole da errori reali del turno /commit push: verdetto Laya
  in disaccordo col voto si risolve sull'oracolo `laya_calls.response_json`
  (stdout = primo pass, DB = secondo), e push su repo condiviso va verificato
  con ls-remote con retry = ri-commit perche' una sessione parallela puo'
  riscrivere il ramo locale (fetch/push mai nello stesso batch).
- Registro hub: SL-0102-13/14.
- Allineamento L1: extends-version 1.12.6 → 1.13.2 (a-harness ha assorbito la
  promozione §Container & artefatti runtime dal brief); §Invarianti deduplicate a
  puntatore (delta only); ToDo promo-l0l1 ridotta al residuo misurato.


## [1.4.1] - 2027-01-02

### Aggiunto (/learn !)
- §Metodo += due regole: «diagnostica Zed ≠ ruff» (gate e diagnostics vanno controllati
  entrambi; import runtime-opzionali via `importlib.import_module`) e «_lab/ sandbox
  personale in repo pubblico» (ispezione prima di tracciare una cartella nuova).
- Registro hub: SL-0102-11/12; ToDo: riga dev-deps (Pillow, P3).

## [1.4.0] - 2027-01-02

### Allineato (/document)

- README §Deploy: riparate due frasi troncate a metà (riga «blocca regessioni WAL e…» e
  «verificato solo su…»); chiarito che la verifica è sul dominio Railway perché
  `carlogandolfo.it` è dietro Cloudflare e la DNS del sandbox non risolve.
- README tabella Platform API: la riga `make build`/`test-unit` cita ora anche la guardia
  `journal_mode` del gate.
- SKILL.md §Piattaforma: riga `make build`/`test-unit` allineata (valida meta, rigenera
  artefatti, verifica `site.db` in DELETE).

## [1.3.2] - 2027-01-02

### Aggiunto

- §Metodo: due regole da `/learn !` post-valutazione promozioni — grep del reference di
  destinazione prima di proporre una promozione L0/L1 (le regole gia' canone si marcano
  rinforzo/2ª evidenza), e consegna della promozione come brief versionato
  (`docs/hal-promotion-brief.md`). Registro hub: SL-0102-09/10.

## [1.3.1] - 2027-01-02

### Aggiunto

- §«Metodo (anti round-trip)» in SKILL.md (da `/learn !` post-riflessione lag): fallback
  alla seconda occorrenza dello stesso errore, integrità verificata per conte (byte/hash),
  ancora di stato aggiornata in `agent-progress.md`. Registro hub: SL-0102-08.

## [1.3.0] - 2027-01-02

### Added

- Sezione «Invarianti di deploy»: DB read-only in journal DELETE, gunicorn
  `--no-control-socket`, verifica solo su dominio di servizio (il custom non risolve
  dal sandbox), smoke test con env `PORT`, tooling che non indicizza `dist/`.
- `ToDo.md` (verifica dominio custom, purge legacy, consumers.list HAL) e
  `docs/product/session-learnings.md` (changelog pattern appresi, rito `/learn !`).

## [1.2.0] - 2027-01-02

### Fixed

- **Produzione 500**: `site.db` versionato era in modalità WAL (il build impostava
  `PRAGMA journal_mode=WAL`); aperto in sola lettura sul filesystem di Railway (che è
  read-only) restituiva `attempt to write a readonly database`. Ora `build.py` lascia il
  journal predefinito **DELETE** e fa un `PRAGMA wal_checkpoint` esplicito su DB WAL preesistenti.
- **Gunicorn**: `--no-control-socket` in `dist/Dockerfile` (otherwise `Permission denied:
'/srv/site/.gunicorn'` in the container).
- **Lint**: `make lint` → 0 errors (fixed `subprocess.run(check=False)`, narrowed exceptions,
  real `os`/`Path` imports in `seo_audit.py`/`extract_content.py`, removed unused/contradictory
  noqa, f-strings without placeholders).
- Repo: removed redundant root `.dockerignore` (the build context is `dist/`); `__pycache__`
  everywhere is ignored.

### Documented

- `dist/railway.json`: comment — `startCommand`/`runtime` are ignored when
  `builder=DOCKERFILE`: il comando sta solo nel Dockerfile, nessun doppione nella dashboard
  di Railway.
- Aligned README/SKILL/glossary with lint GREEN and the new build structure.

## [1.1.0] - 2027-01-02

### Cambiato

- `dist/` diventa l'**unità di deploy committata**: fonti spostate dentro con `git mv`
  (`app/`, `assets/`, `robots.txt`, `Dockerfile`, `railway.json`, `requirements.txt`,
  `sitemap.xml`, `llms.txt`) più gli artefatti di build (`site.db`, `static/`).
- `Dockerfile` single-stage: l'immagine non builda più, serve il `dist/` committato
  (contesto = `dist/`, `.dockerignore` esclude i riferimenti). Railway: impostare la
  **Root Directory del servizio = `dist`**.
- `scripts/build.py`: artefatti scritti in `dist/` (asset hashati in `dist/static/`,
  `site.db`/`sitemap.xml`/`llms.txt` in `dist/`); rmtree limitato a `dist/static/`, i
  riferimenti docker non vengono mai toccati.
- `dist/app/server.py`: `ROOT` è la radice di `dist` (identico in dev e Docker
  `/srv/site`), env `SITE_STATIC` sostituisce `SITE_DIST`.
- `Makefile`: `serve` → `dist/app/server.py`; lint/types su `scripts dist/app`.
- `.gitignore`: rimosso l'ignore di `dist/` e `site.db` (ora versionati); restano
  wal/shm, `.venv`, `node_modules`.

## [1.0.0] - 2027-01-02

### Aggiunto

- Skill L2 `harness-carlogandolfo-it` (extends `a-harness` 1.12.6): delta harness per il
  sito dinamico del subrepo autonomo carlogandolfo.it.
- `Makefile` Platform API alla radice: build/test-unit = `scripts/build.py` con gate
  hal_seo; lint/types con GUARD; check-secrets base; pre-commit/ready-for-review; serve.
- `docs/glossary.md` (linguaggio onnicomprensivo) e `docs/product/state/agent-progress.md`.
- Fence `hal-contract` in `AGENTS.md` installato da `hal-contract.py` (canonico
  a-agentzero 1.24.1, tpl 4) — catalogo L1 e regole di ingaggio ereditate nel repo.

### Documentato (debito preesistente, non introdotto dal bootstrap)

- `make lint` rossa: 25 segnalazioni ruff su `app/`+`scripts/` (14 fixabili con `--fix`).
