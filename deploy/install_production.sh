#!/bin/bash
set -euo pipefail

# Installation script for SIEM Dashboard on Oracle Linux 8.10
# Usage (run as root):
#   REPO_URL=... LICENSE_SRC=/path/to/.license ENV_SRC=/path/to/.env DOMAIN=example.com ./deploy/install_production.sh

APP_DIR=${APP_DIR:-/opt/siem-dashboard}
APP_USER=${APP_USER:-siem}
REPO_URL=${REPO_URL:-}
ENV_SRC=${ENV_SRC:-./.env}
LICENSE_SRC=${LICENSE_SRC:-./.license}
PORT=${PORT:-5000}
WORKERS=${WORKERS:-4}

echo "== SIEM Dashboard installer =="

if [ "$(id -u)" -ne 0 ]; then
  echo "This script must be run as root" >&2
  exit 1
fi

echo "Create system user and directories..."
useradd --system --create-home --home-dir /home/${APP_USER} ${APP_USER} 2>/dev/null || true
mkdir -p ${APP_DIR}
chown -R ${APP_USER}:${APP_USER} ${APP_DIR}
mkdir -p /etc/siem-dashboard
chown root:${APP_USER} /etc/siem-dashboard
chmod 750 /etc/siem-dashboard

if [ -n "$REPO_URL" ]; then
  echo "Cloning repository from ${REPO_URL}..."
  rm -rf ${APP_DIR}/*
  sudo -u ${APP_USER} git clone ${REPO_URL} ${APP_DIR}
else
  echo "No REPO_URL provided; copy current directory to ${APP_DIR}" 
  rsync -a --delete . ${APP_DIR}/
  chown -R ${APP_USER}:${APP_USER} ${APP_DIR}
fi

echo "Create virtualenv and install requirements..."
sudo -u ${APP_USER} python3 -m venv ${APP_DIR}/venv
sudo -u ${APP_USER} ${APP_DIR}/venv/bin/pip install --upgrade pip
if [ -f ${APP_DIR}/requirements.txt ]; then
  sudo -u ${APP_USER} ${APP_DIR}/venv/bin/pip install -r ${APP_DIR}/requirements.txt
fi

echo "Copy environment and license files (ensure correct ownership/permissions)..."
if [ -f "${ENV_SRC}" ]; then
  cp "${ENV_SRC}" /etc/siem-dashboard/.env
  chown root:${APP_USER} /etc/siem-dashboard/.env
  chmod 640 /etc/siem-dashboard/.env
else
  echo "Warning: ENV_SRC ${ENV_SRC} not found. Create /etc/siem-dashboard/.env manually." >&2
fi

if [ -f "${LICENSE_SRC}" ]; then
  cp "${LICENSE_SRC}" /etc/siem-dashboard/.license
  chown root:${APP_USER} /etc/siem-dashboard/.license
  chmod 640 /etc/siem-dashboard/.license
else
  echo "Warning: LICENSE_SRC ${LICENSE_SRC} not found. Place .license into /etc/siem-dashboard/.license" >&2
fi

echo "Install systemd unit and nginx config (files are in deploy/)"
if [ -f ${APP_DIR}/deploy/siem-dashboard.service ]; then
  cp ${APP_DIR}/deploy/siem-dashboard.service /etc/systemd/system/siem-dashboard.service
  chmod 644 /etc/systemd/system/siem-dashboard.service
fi

if [ -f ${APP_DIR}/deploy/nginx_siem.conf ]; then
  cp ${APP_DIR}/deploy/nginx_siem.conf /etc/nginx/conf.d/siem-dashboard.conf
  chmod 644 /etc/nginx/conf.d/siem-dashboard.conf
fi

echo "Enable and start services"
systemctl daemon-reload
systemctl enable --now siem-dashboard.service || true
systemctl enable --now nginx || true

echo "SELinux: allow nginx to connect to network and set contexts"
setsebool -P httpd_can_network_connect 1 || true
if command -v semanage >/dev/null 2>&1; then
  semanage fcontext -a -t etc_t "/etc/siem-dashboard(/.*)?" || true
  restorecon -Rv /etc/siem-dashboard || true
fi

echo "Open firewall ports"
systemctl enable --now firewalld || true
firewall-cmd --permanent --add-service=http || true
firewall-cmd --permanent --add-service=https || true
firewall-cmd --reload || true

echo "Installation complete. Check status with:"
echo "  systemctl status siem-dashboard.service"
echo "  journalctl -u siem-dashboard -f"
echo "Open your browser to the server public IP or domain (port 80/443 via nginx)."

exit 0
