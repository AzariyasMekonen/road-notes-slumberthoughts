FROM python:3.12-slim

WORKDIR /app

COPY build.py serve.py entrypoint.sh /app/
COPY data/ /app/data/
COPY static/ /app/static/
COPY templates/ /app/templates/

RUN chmod +x /app/entrypoint.sh

ENV PORT=8080

EXPOSE 8080

ENTRYPOINT ["/app/entrypoint.sh"]
