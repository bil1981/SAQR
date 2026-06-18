# SIEM Dashboard — Guide de déploiement production (Oracle Linux 8.10)

**Objectif :** Déployer SIEM Dashboard depuis l'image Docker Hub sur un serveur Oracle Linux 8.10 et y accéder via l'adresse IP publique du serveur sur le port `8080`.

---

## Table des matières

1. [Pré-requis](#pré-requis)
2. [Préparer la configuration](#préparer-la-configuration)
3. [Déployer avec Docker Hub](#déployer-avec-docker-hub)
4. [Vérifications post-déploiement](#vérifications-post-déploiement)
5. [Accès public via IP](#accès-public-via-ip)
6. [Dépannage rapide](#dépannage-rapide)

---

## Pré-requis

- Serveur Oracle Linux 8.10 avec accès `root`.
- Docker installé et fonctionnel.
- PostgreSQL disponible localement sur le serveur.
- Fichier de configuration `/etc/siem-dashboard/.env`.
- Fichier de licence `/etc/siem-dashboard/.license`.
- Aucune configuration DNS nécessaire.

---

## Préparer la configuration

### 1) Installer Docker

Sur le serveur Oracle Linux 8.10 :

```bash
dnf -y install dnf-plugins-core

dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo

dnf install -y docker-ce docker-ce-cli containerd.io
systemctl enable --now docker
```

### 2) Créer les fichiers de configuration

Créer le dossier de configuration :

```bash
mkdir -p /etc/siem-dashboard
```

Créer le fichier `.env` :

```bash
cat >/etc/siem-dashboard/.env <<EOF
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=siem_db
DB_USER=siem_db_user
DB_PASSWORD=VotreMotDePasse
SECRET_KEY=$(openssl rand -hex 32)
PORT=5000
çççççççççççççççççç

voici une procédure pour démarrer l’image Docker du projet et accéder via l’IP publique:8080 (pas de DNS).

1) Installer Docker (Oracle Linux 8.10 — exécuter en root)
```bash
dnf -y install dnf-plugins-core
dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
dnf install -y docker-ce docker-ce-cli containerd.io
systemctl enable --now docker
```

2) Préparer la configuration minimale sur le serveur (DB locale PostgreSQL)
- Créez le dossier de config et le fichier .env avec vos paramètres de production :
```bash
mkdir -p /etc/siem-dashboard
cat >/etc/siem-dashboard/.env <<EOF
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=siem_db
DB_USER=siem_db_user
DB_PASSWORD=VotreMotDePasse
SECRET_KEY=$(openssl rand -hex 32)
PORT=5000
EOF
chmod 640 /etc/siem-dashboard/.env
```
- Placez le fichier de licence sur le serveur :
```bash
# copier depuis votre poste ou déposer le fichier .license ici
cp /chemin/local/.license /etc/siem-dashboard/.license
chmod 640 /etc/siem-dashboard/.license
```

3) Pull de l’image depuis Docker Hub (remplacez par le nom exact sur Docker Hub)
```bash
IMAGE=yourdockerhubuser/siem-dashboard:latest
docker pull $IMAGE
```

4) Lancer le conteneur (exposez 8080 sur la machine hôte)
```bash
docker rm -f siem-dashboard 2>/dev/null || true
docker run -d --name siem-dashboard \
  -p 8080:5000 \
  --env-file /etc/siem-dashboard/.env \
  -v /etc/siem-dashboard/.license:/app/.license:ro \
  --restart unless-stopped \
  $IMAGE
```

5) Ouvrir le port 8080 dans le firewall (si firewalld actif)
```bash
firewall-cmd --permanent --add-port=8080/tcp
firewall-cmd --reload
```

6) Vérifications
- Vérifier que le conteneur est up :
```bash
docker ps --filter name=siem-dashboard
docker logs --tail 50 siem-dashboard
```
- Tester depuis une machine externe (remplacez PUBLIC_IP) :
```bash
curl -I http://PUBLIC_IP:8080/health
curl -I http://PUBLIC_IP:8080/search/
```

7) Notes pratiques
- L’application attend la licence dans `/app/.license` (montée depuis .license ci‑dessus).
- Assurez-vous que PostgreSQL est accessible depuis la machine (si DB locale : `DB_HOST=127.0.0.1`).
- Si SELinux bloque l’accès au fichier monté, exécutez (en root) :
```bash
semanage fcontext -a -t etc_t "/etc/siem-dashboard(/.*)?"
restorecon -Rv /etc/siem-dashboard
setsebool -P container_manage_cgroup 1
```
- Pour que l’app soit accessible via `http://PUBLIC_IP:8080` il suffit d’utiliser la commande `docker run` ci‑dessus — pas de reverse proxy nécessaire.
