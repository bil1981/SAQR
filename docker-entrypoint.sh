#!/bin/sh
# Génère un certificat TLS auto-signé si aucun n'est fourni (SSL_CERTFILE/
# SSL_KEYFILE absents au démarrage), pour que le conteneur serve toujours en
# HTTPS même sans certificat monté en volume. Si un certificat existe déjà
# (monté via `-v .../certs:/app/certs:ro`, ou généré lors d'un démarrage
# précédent sur un volume inscriptible), il est réutilisé tel quel — rien
# n'est régénéré.
set -e

if [ ! -f "$SSL_CERTFILE" ] || [ ! -f "$SSL_KEYFILE" ]; then
    echo "[entrypoint] Aucun certificat TLS trouvé (${SSL_CERTFILE}) : génération d'un certificat auto-signé..."
    mkdir -p "$(dirname "$SSL_CERTFILE")" "$(dirname "$SSL_KEYFILE")"
    openssl req -x509 -nodes -days 825 \
        -newkey rsa:2048 \
        -keyout "$SSL_KEYFILE" \
        -out "$SSL_CERTFILE" \
        -subj "/CN=${SSL_AUTO_CN:-siem-dashboard}" \
        -addext "subjectAltName=DNS:${SSL_AUTO_CN:-siem-dashboard},DNS:localhost,IP:127.0.0.1"
    chmod 600 "$SSL_KEYFILE"
    echo "[entrypoint] Certificat auto-signé généré (CN=${SSL_AUTO_CN:-siem-dashboard}, valide 825 jours)."
    echo "[entrypoint] Le navigateur affichera un avertissement de confiance tant qu'un certificat signé par une CA n'est pas fourni (voir DEPLOYMENT.md section 7)."
    echo "[entrypoint] Ce certificat est éphémère (régénéré à chaque redémarrage du conteneur) sauf si /app/certs est monté sur un volume inscriptible persistant."
fi

exec "$@"
