# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=5000 \
    SSL_CERTFILE=/app/certs/cert.pem \
    SSL_KEYFILE=/app/certs/key.pem \
    SSL_AUTO_CN=siem-dashboard

WORKDIR /app

# openssl : nécessaire à docker-entrypoint.sh pour générer un certificat
# auto-signé au démarrage si aucun n'est fourni.
RUN apt-get update \
    && apt-get install -y --no-install-recommends openssl \
    && rm -rf /var/lib/apt/lists/*

# Installer les dépendances avant de copier tout le code pour profiter du cache Docker
COPY requirements.txt ./
RUN pip install --upgrade pip setuptools wheel \
    && pip install -r requirements.txt

# Copier le code de l'application
COPY . .

# Exclure les fichiers sensibles via .dockerignore plutôt que dans l'image
# (notamment certs/ : le certificat/clé TLS ne doivent jamais être embarqués
# dans l'image poussée sur un registry, ils sont montés en volume au runtime)

RUN chmod +x docker-entrypoint.sh \
    && adduser --disabled-password --gecos '' appuser \
    && chown -R appuser:appuser /app
USER appuser

# Port non privilégié (>1024) car le conteneur tourne en non-root ; même
# port que le script de dev run_fastapi.py, exposé côté hôte via
# `docker run -p 5000:5000 ...`
EXPOSE 5000

# Le certificat et la clé TLS (SSL_CERTFILE/SSL_KEYFILE) sont utilisés s'ils
# sont montés en volume au lancement du conteneur, ex:
#   docker run -p 5000:5000 -v /etc/siem-dashboard/certs:/app/certs:ro ...
# Sinon, docker-entrypoint.sh génère automatiquement un certificat auto-signé
# au démarrage (éphémère, sauf si /app/certs est monté sur un volume
# inscriptible persistant) : le conteneur démarre toujours en HTTPS.
ENTRYPOINT ["./docker-entrypoint.sh"]
CMD ["sh", "-c", "uvicorn main_fastapi:app --host 0.0.0.0 --port ${PORT} --ssl-certfile ${SSL_CERTFILE} --ssl-keyfile ${SSL_KEYFILE}"]
