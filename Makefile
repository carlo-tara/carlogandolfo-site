# carlogandolfo.it — Platform API (Makefile alla radice, a-harness)
# Specchio riproducibile dei gate: un solo punto di invocazione per QA e commit.
# N/A documentati in .agents/skills/harness-carlogandolfo-it/SKILL.md.

PY := $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)

# Tool opzionali: cercati nel PATH e poi nella venv; assenti → SKIP (mai FAIL silenzioso).
RUFF := $(shell command -v ruff 2>/dev/null)
ifeq ($(RUFF),)
RUFF := $(shell test -x .venv/bin/ruff && echo .venv/bin/ruff)
endif
PYRIGHT := $(shell command -v pyright 2>/dev/null)
ifeq ($(PYRIGHT),)
PYRIGHT := $(shell test -x .venv/bin/pyright && echo .venv/bin/pyright)
endif

PORT ?= 8080

.PHONY: help build test-unit test-int test-e2e lint types check-static check-secrets pre-commit check-standards ready-for-review serve

help:
	@echo "Target: build | test-unit | test-int | test-e2e | lint | types | check-static |"
	@echo "        check-secrets | pre-commit | check-standards | ready-for-review | serve"

## Build deterministica: content/*.json → dist/{site.db, static/, sitemap.xml, llms.txt} + gate hal_seo
build:
	$(PY) scripts/build.py

## QA strutturale del sito (meta keyword/og/blocchi, DB, static, gate hal_seo via test_client)
test-unit: build

## Coperto dal gate hal_seo in build (test_client): niente suite separate — N/A documentato
test-int:
	@echo "SKIP test-int (N/A: copertura hal_seo in build — vedi SKILL harness-carlogandolfo-it)"

## Nessun browser e2e nel repo: verifica deploy Railway manuale — N/A documentato
test-e2e:
	@echo "SKIP test-e2e (N/A: check di deploy documentati in README §Deploy)"

lint:
	@if [ -z "$(RUFF)" ]; then echo "SKIP lint (ruff non installato)"; else $(RUFF) check scripts dist/app; fi

types:
	@if [ -z "$(PYRIGHT)" ]; then echo "SKIP types (pyright non installato)"; else $(PYRIGHT) scripts dist/app; fi

check-static: lint types

## Scan base dei versionati: .env veri, .pem, chiavi private nel contenuto
check-secrets:
	@bad=$$(git ls-files | grep -E '(^|/)\.env$$|(^|/)\.env\.(local|prod|production)$$|\.pem$$' || true); \
	if [ -n "$$bad" ]; then echo "FAIL possibili segreti versionati: $$bad"; exit 1; fi; \
	if git ls-files -z | xargs -0 grep -lIE -- '-----BEGIN [A-Z ]*PRIVATE KEY-----' >/dev/null 2>&1; then \
		echo "FAIL chiave privata in file versionati"; exit 1; fi; \
	echo "OK check-secrets (basic)"

pre-commit: check-secrets test-unit

check-standards: pre-commit check-static

ready-for-review: check-standards test-unit test-int test-e2e

## Dev server Flask (read-only su site.db)
serve:
	PORT=$(PORT) $(PY) dist/app/server.py
