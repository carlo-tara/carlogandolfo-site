# carlogandolfo.it — sito

Sito multipage **dinamico** di **Carlo Gandolfo** (Fractional Strategist & PO):
contenuto in `content/` (JSON strutturato), DB SQLite locale, renderer Flask.
Nessun CMS, nessuna feature CDN-obbligatoria: l'edge è a perdere.

## Come funziona

```
content/*.json ──scripts/build.py──▶ site.db + dist/ + sitemap.xml + llms.txt
site.db        ──app/server.py (Flask/gunicorn)──▶ HTML (template Jinja)
```

- `content/`: **unica fonte dei contenuti**: ogni pagina e un elenco di sezioni
  `{cls,id,aria,container,inner}`; la struttura e la sequenza di sezioni (template),
  il contenuto e l'inner HTML (wrapper e classi composite conservati: layout fedele
  al baseline, verifica struttura `diff = 0` su 5/7 pagine, 2 diverse by-design). `settings.global.json` (identità,
  nav, footer, booking_url, analytics), `pages/*.json` (home, approccio, carlo,
  contatto, scritti, sostenibilita), `articles/*.json` (gli scritti, con
  `published_at` e `meta.series`), `_ld/*.json` (JSON-LD delle pagine statiche).
- `app/server.py`: rotte `/` e `/<slug>/`; redirect canonici (`.html` e
  index.html → forma directory, www → apice) in `before_request`; header di
  sicurezza e `Cache-Control` per layer; 404 custom; `/healthz`. SQLite aperto
  read-only, connessione riusata per worker.
- `app/templates/`: `base.html` (chrome comune), `page.html` / `article.html`
  / `listing.html` (strutture), `blocks.html` (macro: head/section/items).
  La lista `/scritti/` e la sezione "Nella stessa serie" sono **generate dal DB**.
- `scripts/build.py`: valida meta (keyword/og/blocchi), rigenera `site.db`,
  `sitemap.xml`, `llms.txt`, gli asset content-hashati in `dist/` con
  `manifest.json` (css minimizzato, font/images versionati, `app.js`).
  Poi esegue il **gate hal_seo** (meta_check/geo_check/schema_check via
  test_client): build FAIL se una pagina pubblicata non passa (stub → WARN).
- `scripts/extract_content.py` + `scripts/overlays.py`: one-shot che ha
  popolato `content/` dalle pagine statiche legacy (ri-eseguibili; gli overlay
  applicano le modifiche DB-driven: token serie/data, lead dinamico, keyword,
  CTA-A con `?ref=`).
- `scripts/seo_audit.py`: audit sulle pagine statiche legacy (storicizzato).

## Deploy

- **Railway**: `railway.json` (builder DOCKERFILE, healthcheck `/healthz`);
  il Dockerfile multi-stage esegue `build.py` in build, runtime non-root,
  bind su `$PORT`.
- **Cloudflare** davanti (o qualunque CDN): DNS proxy + SSL Full(strict) +
  Cache Rules "rispetta i Cache-Control dell'origin"; la cache vive negli
  header, non nella dashboard CDN. `?ref=` è client-side (app.js) quindi
  la query string non frammenta nulla lato server.
- Analytics: **Umami** self-hosted (fonte vera, cookieless) + beacon Cloudflare
  Web Analytics opzionale. UI Umami dietro Cloudflare Access.

## Locale

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build.py          # build + QA gate
PORT=8080 .venv/bin/python app/server.py   # dev
# oppure container:
docker build -t carlogandolfo-dyn . && docker run -p 8080:8080 carlogandolfo-dyn
```

## Legacy (da rimuovere dopo il deploy)

Le cartelle delle pagine statiche alla radice del repo (`index.html`,
`approccio/`, `carlo/`, `contatto/`, `scritti/`, `sostenibilita/`,
`strategia-non-slogan/`) sono la **sorgente storica** della
separazione struttura/contenuto e il baseline del test di parità (5/7 pagine
identiche al testo statico, 2 diverse by-design: liste generate). Non sono
più servite: il nuovo Dockerfile non le copia. Vanno eliminate una volta
verificato il deploy Railway.

## Nota SEO/GEO (già incorporata nei contenuti)

Tutte le pagine passano hal_seo: meta=100/geo=pass/schema=pass (le pagine),
WARN sugli stub in redazione. `llms.txt` in formato valido, `robots.txt` con
consenso AI esplicito (allow bot citanti / deny bot solo-training),
JSON-LD per tipo, breadcrumb, date degli articoli dal DB.
