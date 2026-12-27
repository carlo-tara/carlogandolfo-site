FROM nginx:1.27-alpine

LABEL org.opencontainers.image.title="carlogandolfo.it" \
      org.opencontainers.image.description="Sito statico multipage di Carlo Gandolfo (Fractional Strategist & PO) · nginx alpine"

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html robots.txt sitemap.xml /usr/share/nginx/html/
COPY approccio/ /usr/share/nginx/html/approccio/
COPY sostenibilita/ /usr/share/nginx/html/sostenibilita/
COPY carlo/ /usr/share/nginx/html/carlo/
COPY contatto/ /usr/share/nginx/html/contatto/
COPY scritti/ /usr/share/nginx/html/scritti/
COPY strategia-non-slogan/ /usr/share/nginx/html/strategia-non-slogan/
COPY assets/ /usr/share/nginx/html/assets/

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -q --spider http://127.0.0.1/ || exit 1
