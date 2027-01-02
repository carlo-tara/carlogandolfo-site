# Agent progress

- session_id: 2027-01-02-bootstrap-l2
- started: 2027-01-02T00:00:00+01:00
- slice: eredita-struttura-skill-competenze-l2
- effort: thorough
- profile: minimal
- ownership: harness/act
- forked_from: (nessuna sessione precedente in questo repo)

## Events (append-only — non riscrivere history)

| ts               | phase     | event    | detail                                                                                                                                                                                                                          | make_exit |
| ---------------- | --------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| 2027-01-02T00:00 | bootstrap | accepted | L2 creata: `harness-carlogandolfo-it` (extends a-harness 1.12.6); Makefile Platform API; fence hal-contract via hal-contract.py                                                                                                 | —         |
| 2027-01-02T00:01 | bootstrap | done     | `AGENTS.md` (fence), `Makefile`, `.agents/skills/harness-carlogandolfo-it/{SKILL,CHANGELOG}.md`, `docs/glossary.md`, `docs/product/state/agent-progress.md`                                                                     | —         |
| 2027-01-02T00:02 | ready     | gate     | validazione: `make types` SKIP ok, `make -n ready-for-review` catena ok, `check-secrets` OK; `make lint` ROSSA per debito preesistente (25 ruff, 14 fixabili — non introdotto dal bootstrap); hal-contract dry: `fence current` | lint=1    |

## Sessione 2027-01-02 (2) — dist come unità di deploy

- session_id: 2027-01-02-dist-unita-deploy

| ts               | phase | event    | detail                                                                                                                                                                                                        | make_exit |
| ---------------- | ----- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| 2027-01-02T01:00 | dist  | accepted | Spostato l'intero sito pubblicabile in `dist/` (git mv: app, assets, robots, sitemap, llms, Dockerfile, railway.json, requirements); build scrive `site.db`/`static/` in dist                                 | —         |
| 2027-01-02T01:10 | dist  | done     | Dockerfile single-stage (contesto dist, `.dockerignore`); build.py/server.py/Makefile/README/glossario/L2 aggiornati; `.gitignore` senza più dist/site.db                                                     | —         |
| 2027-01-02T01:20 | ready | gate     | `make build` PASS + gate hal_seo; smoke Flask :8731 (healthz/robots/sitemap/llms/home/css 200, redirect 301); `docker build dist` ok; smoke container :8732 ok; nota: porta 8123 occupata da processo esterno | 0         |

## Sessione 2027-01-02 (3) — debito lint + .dockerignore root

- session_id: 2027-01-02-lint-debt
- rm `git rm .dockerignore` (root, inerte dopo la mossa in dist/); `make lint` 25→0: autofix ruff (I001, alias re.S/re.I, RUF100, SIM905) + fix semantici (Path.read_text al posto di open(), eccezioni ristrette werkzeug/OSError/URLError/ValueError, subprocess check=False + guard isinstance, set letterale, `seo_audit.py` legge robots/llms da `dist/` — era rotto dopo il refactoring); smoke :8741/:8742 redirect/404 invariati; build QA gate PASS.

## Fix down live (2027-01-02)

- Sintomo: `carlogandolfo-site.railway.app` → `/healthz` 200 ma `/` 500
  `sqlite3.OperationalError: attempt to write a readonly database`; nei log
  docker locali anche `Permission denied: /srv/site/.gunicorn`.
- Causa 1 (build.py): `PRAGMA journal_mode=WAL` → il db committato richiedeva
  `-shm`/`-wal` scrivibili; su Railway il volume è readonly → 500. Fix: rimosso
  il PRAGMA (journal_mode resta DELETE, default): db self-contained, read-only ok.
- Causa 2 (dist/Dockerfile): gunicorn ≥26 crea di default il socket di controllo
  in `./.gunicorn/` sotto WORKDIR `/srv/site` (di root, non scrivibile dall'utente
  `site`). Fix: `CMD ... --no-control-socket`.
- Igiene: `dist/app/__pycache__` de-tracciata + pattern `__pycache__/` in
  `.gitignore` (si rigenera a ogni build, sporca lo stato git); rimosso
  `.dockerignore` alla radice (la build usa `dist/.dockerignore`).

## Sessione 2027-01-02 (4) — /learn ! post-riflessione lag

- session_id: 2027-01-02-learn-metodo
- Ancora di stato: HEAD 67ed713 (pushato); skill harness-carlogandolfo-it **1.3.1**.
- consolidamento: §«Metodo (anti round-trip)» in SKILL.md; SL-0102-08 in registro hub e log locale; CHANGELOG 1.3.1.
- osservazioni rigenerate con learn_consolidate.py (hub product/).

## Sessione 2027-01-02 (5) — /learn ! promozioni L0/L1

- session_id: 2027-01-02-learn-promozioni
- Ancora di stato: skill **1.3.2** (non committata, come le modifiche 1.3.1 + ToDo + brief); registro hub: SL-0102-01..10; osservazioni rigenerate.
- consolidamento: §Metodo += «grep prima di proporre promozione» e «promozione = brief versionato»; brief `docs/hal-promotion-brief.md` referenziato in ToDo `promo-l0l1`.

## Sessione 2027-01-02 (6) — /version minor + /document + /commit

- session_id: 2027-01-02-version-document-commit
- Ancora di stato: HEAD af4dffd pushato; skill **1.3.2 → 1.4.0** (minor: guardia journal_mode in gate + allineamento doc).
- /document: verifica coerenza — README §Deploy e tabella Platform API (menzione guardia journal, frase troncata sistemata); SKILL.md §Deploy già allineato; CHANGELOG 1.4.0 inserita in cima (ordine newest-first).
- /commit: allow-list CHANGELOG, SKILL, README, agent-progress; push + verifica Railway.

## Sessione 2027-01-02 (7) — /learn ! Zed vs ruff e sandbox pubblica

- session_id: 2027-01-02-learn-zed-lab
- Ancora di stato: HEAD 8ccfce3 pushato; skill **1.4.0 → 1.4.1** (patch).
- consolidamento: §Metodo += «diagnostica Zed ≠ ruff (diagnostics + importlib)» e «_lab/
  sandbox personale in repo pubblico»; registro hub SL-0102-11/12; ToDo += dev-deps (P3).

## Sessione 2027-01-02 (8) — /learn ! Laya-oracolo e push verificato

- session_id: 2027-01-02-learn-oracolo-push
- Ancora di stato: HEAD 1d20a9f pushato; hub a760b6a; skill **1.4.1 → 1.4.2**.
- consolidamento: SL-0102-13 (stdout Laya ≠ verdetto nel DB) e SL-0102-14
  (push pulito ≠ atterraggio, retry = ri-commit); due bullet in §Metodo. Allineamento L1: extends-version → 1.13.2 (catena verde), §Invarianti deduplicate a puntatore, ToDo promo-l0l1 al residuo (DNS/000 + fix agent-commit.sh).
