# carlogandolfo.it — renderer dinamico Flask+SQLite. Nessun nginx: l'edge
# (TLS, HTTP/2, brotli, cache) e' del CDN; qui solo l'app.
# Build: python scripts/build.py rigenera site.db + dist/ + sitemap/llms.

FROM python:3.13-slim AS build
WORKDIR /src
COPY requirements.txt ./
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
COPY . .
RUN python scripts/build.py

FROM python:3.13-slim
RUN useradd -r -u 1001 -d /srv/site site
WORKDIR /srv/site
COPY --from=build /install /usr/local
COPY --from=build --chown=site:site /src/app ./app
COPY --from=build --chown=site:site /src/site.db ./site.db
COPY --from=build --chown=site:site /src/dist ./dist
COPY --from=build --chown=site:site /src/robots.txt /src/sitemap.xml /src/llms.txt ./
COPY --from=build --chown=site:site /src/assets ./assets
RUN chown -R site:site /srv/site
USER site
# PORT iniettata da Railway
CMD gunicorn -w 2 -b 0.0.0.0:${PORT:-8080} --access-logfile - app.server:app
