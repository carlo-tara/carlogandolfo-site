# carlogandolfo.it — deploy unit in dist/ (contesto della build = dist/).
# L'immagine NON builda più il sito: dist/ contiene già l'artefatto committato
# (site.db in journal mode DELETE + static/ + app/). Qui si installa solo il runtime.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /srv/site

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia l'unità di deploy; --chown evita che il file resti di root.
COPY --chown=site:site . .

RUN useradd --create-home --shell /usr/sbin/nologin site || true
USER site

# --no-control-socket: gunicorn di default crea .gunicorn/ nella cwd, che
# l'utente non-privilegiato del container potrebbe non trovare scrivibile
# (permessi sul mount della working dir) → errore "Permission denied" nei log.
EXPOSE 8080
CMD gunicorn -w 2 -b 0.0.0.0:${PORT:-8080} --no-control-socket --access-logfile - app.server:app
