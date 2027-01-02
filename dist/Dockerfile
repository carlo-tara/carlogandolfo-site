# carlogandolfo.it — deploy unit in dist/ (contesto della build = dist/).
# L'immagine NON builda più: serve il contenuto già rigenerato da
# scripts/build.py (make build) e committato qui con dist/.
FROM python:3.13-slim

RUN useradd -r -u 1001 -d /srv/site site
WORKDIR /srv/site

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=site:site . .

USER site
CMD gunicorn -w 2 -b 0.0.0.0:${PORT:-8080} --access-logfile - app.server:app
