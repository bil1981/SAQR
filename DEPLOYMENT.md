# Déploiement Docker FastAPI pour SIEM Dashboard

Ce guide explique comment construire l'image Docker, la pousser vers un registry, puis lancer le conteneur sur un serveur Oracle Linux sans DNS.

## 1) Prérequis

- Le projet utilise `main_fastapi.py` comme point d'entrée FastAPI.
- Les paramètres PostgreSQL sont fournis via des variables d'environnement ou un fichier `.env`.
- Ne jamais écrire les identifiants DB en dur dans le code.
- Sur le serveur de production, Docker doit être installé.

## 2) Fichier de configuration editable

Créez `/home/<user>/Documents/SAKAR/.env` en local et `/etc/siem-dashboard/.env` en production.

Variables attendues :

```env
DB_HOST=...
DB_PORT=5432
DB_NAME=...
DB_USER=...
DB_PASSWORD=...
DB_SCHEMA=public
DB_TABLE=p_c_data_all
SECRET_KEY=change-me-in-production
```

> Pour la production, sécurisez ce fichier avec `chmod 600 /etc/siem-dashboard/.env`.

## 3) Dockerfile optimisé

Le fichier `Dockerfile` à la racine du projet est déjà créé pour construire une image légère.

## 4) Local - construire l'image Docker

```bash
cd /home/vboxuser/Documents/SAKAR
docker build -t siem-dashboard:latest .
```

## 5) Local - tagger et pousser vers le container registry

### Option Docker Hub

```bash
docker tag siem-dashboard:latest mydockerhubuser/siem-dashboard:latest
docker push mydockerhubuser/siem-dashboard:latest
```

### Option registry privé

```bash
docker tag siem-dashboard:latest myregistry.example.com/siem-dashboard:latest
docker push myregistry.example.com/siem-dashboard:latest
```

## 6) Production - récupérer l'image depuis le serveur Oracle Linux

```bash
ssh admin@<PROD_IP>
# sur le serveur Oracle Linux
sudo mkdir -p /etc/siem-dashboard
sudo chown $USER:$USER /etc/siem-dashboard
```

Créez ensuite le fichier de configuration de production :

```bash
cat > /etc/siem-dashboard/.env <<'EOF'
DB_HOST=<PROD_DB_HOST>
DB_PORT=<PROD_DB_PORT>
DB_NAME=<PROD_DB_NAME>
DB_USER=<PROD_DB_USER>
DB_PASSWORD=<PROD_DB_PASSWORD>
DB_SCHEMA=public
DB_TABLE=p_c_data_all
SECRET_KEY=<PROD_SECRET_KEY>
EOF

chmod 600 /etc/siem-dashboard/.env
```

> Si PostgreSQL est installé sur le même serveur Oracle Linux que le conteneur, utilisez `DB_HOST=127.0.0.1` dans `/etc/siem-dashboard/.env`.

## 7) Production - lancer le conteneur Docker

### Option A - PostgreSQL sur un serveur distant

```bash
sudo docker pull myregistry.example.com/siem-dashboard:latest

sudo docker rm -f siem-dashboard || true
sudo docker run -d \
  --name siem-dashboard \
  --restart unless-stopped \
  -p 5000:5000 \
  --env-file /etc/siem-dashboard/.env \
  myregistry.example.com/siem-dashboard:latest
```

### Option B - PostgreSQL sur le même hôte Oracle Linux

Si la base de données PostgreSQL tourne sur le même serveur que Docker, utilisez le réseau hôte Docker pour simplifier l’accès :

```bash
sudo docker rm -f siem-dashboard || true
sudo docker run -d \
  --name siem-dashboard \
  --restart unless-stopped \
  --network host \
  --env-file /etc/siem-dashboard/.env \
  -e DB_HOST=127.0.0.1 \
  myregistry.example.com/siem-dashboard:latest
```

> Dans ce cas, Docker partage le réseau de l’hôte et l’application accède à PostgreSQL sur `127.0.0.1:5432`.

> Si vous utilisez Docker Hub, remplacez `myregistry.example.com/siem-dashboard:latest` par `mydockerhubuser/siem-dashboard:latest`.

## 8) Nginx basique sur Oracle Linux

Installez Nginx si nécessaire :

```bash
sudo yum install -y nginx
sudo systemctl enable nginx
sudo systemctl start nginx
```

Créez un fichier de configuration Nginx `sudo tee /etc/nginx/conf.d/siem_dashboard.conf <<'EOF'
server {
    listen 80;
    server_name _;

    access_log /var/log/nginx/siem_dashboard.access.log;
    error_log /var/log/nginx/siem_dashboard.error.log;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF
```

Puis rechargez Nginx :

```bash
sudo nginx -t
sudo systemctl reload nginx
```

## 9) Accès depuis l'IP publique

Ouvrez dans un navigateur :

```text
http://<PROD_IP>/
```

## 10) Notes de sécurité

- Les secrets DB ne sont pas dans l'image Docker.
- Le `--env-file` est utilisé au runtime pour isoler les identifiants.
- `.env` est déjà listé dans `.gitignore`.
- Ne publiez jamais le fichier `/etc/siem-dashboard/.env` dans un dépôt.
