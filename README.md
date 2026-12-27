# carlogandolfo.it — sito

Sito statico multipage di **Carlo Gandolfo** (Fractional Strategist & PO): nessuna build, nessuna dipendenza runtime oltre nginx.

## Struttura
- `index.html` — home (layout big type)
- `approccio/`, `carlo/`, `contatto/`, `sostenibilita/`, `scritti/` — pagine statiche (layout split, pannello mare)
- `strategia-non-slogan/` — articolo (layout asimmetrico, componenti M3)
- `assets/styles.css` — design system (palette Pantone "Surf & Turf", Material 3)
- `assets/fonts/` — woff2 self-hosted (Barlow, Instrument Serif, Fraunces + italic, subset latin)
- `assets/mare-panel.jpg` — pannello grafico delle hero
- `robots.txt`, `sitemap.xml` — SEO
- `nginx.conf` — server block (clean URL via directory, cache header, gzip, header di sicurezza)

## URL puliti
Ogni pagina vive in una directory con `index.html`: `carlogandolfo.it/approccio/` risolve senza rewrite, su qualunque hosting statico.

## Docker
```bash
docker build -t carlogandolfo-site .
docker run -d --name carlogandolfo-site -p 8100:80 --restart unless-stopped carlogandolfo-site
```

## Tipografia
- Display/titoli: **Fraunces** (ottico, WONK, include l'italic per le citazioni)
- Corpo: **Instrument Serif**
- UI/kicker/bottoni: **Barlow**
