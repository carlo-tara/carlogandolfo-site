# Changelog

Tutte le modifiche rilevanti a **harness-carlogandolfo-it** sono documentate in questo file.

Formato basato su [Keep a Changelog](https://keepachangelog.com/it/1.0.0/) e versionamento semantico [SemVer](https://semver.org/lang/it/).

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
