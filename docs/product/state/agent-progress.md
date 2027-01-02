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

| ts               | phase     | event    | detail | make_exit |
| ---------------- | --------- | -------- | ------ | --------- |
| 2027-01-02T01:00 | dist      | accepted | Spostato l'intero sito pubblicabile in `dist/` (git mv: app, assets, robots, sitemap, llms, Dockerfile, railway.json, requirements); build scrive `site.db`/`static/` in dist | — |
| 2027-01-02T01:10 | dist      | done     | Dockerfile single-stage (contesto dist, `.dockerignore`); build.py/server.py/Makefile/README/glossario/L2 aggiornati; `.gitignore` senza più dist/site.db | — |
| 2027-01-02T01:20 | ready     | gate     | `make build` PASS + gate hal_seo; smoke Flask :8731 (healthz/robots/sitemap/llms/home/css 200, redirect 301); `docker build dist` ok; smoke container :8732 ok; nota: porta 8123 occupata da processo esterno | 0 |
