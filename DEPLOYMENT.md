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

> `docker push`/`docker pull` (ou `podman push`/`pull`) vers Docker Hub
> (`docker.io`) utilisent déjà TLS de bout en bout : aucune configuration
> supplémentaire n'est nécessaire côté registry. Le point qui restait en HTTP
> était l'application elle-même une fois le conteneur lancé en production —
> réglé aux étapes 7-8 ci-dessous (uvicorn sert directement en HTTPS).

### Option Docker Hub

```bash
podman login docker.io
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

## 7) Production - certificat TLS

Le conteneur sert l'application directement en HTTPS (uvicorn avec
`--ssl-certfile`/`--ssl-keyfile`, port interne 5000 — identique au script de
dev `run_fastapi.py`). Le certificat et la clé ne sont **jamais** inclus dans
l'image (exclus via `.dockerignore`).

**Si aucun certificat n'est fourni**, `docker-entrypoint.sh` en génère
automatiquement un auto-signé au démarrage du conteneur (clé RSA 2048,
validité 825 jours) : le conteneur démarre toujours en HTTPS, même sans
volume monté. C'est ce qui se passe par défaut avec la commande `docker run`
de la section 8 si vous omettez le `-v ...:/app/certs`. Ce certificat auto-
généré est **éphémère** (régénéré à chaque recréation du conteneur, donc le
navigateur doit ré-accepter l'avertissement de confiance à chaque fois) sauf
si vous montez `/app/certs` sur un volume inscriptible persistant (pas
`:ro`) — dans ce cas, le certificat n'est généré qu'une fois et réutilisé aux
démarrages suivants.

Le CN/SAN du certificat auto-généré vaut `siem-dashboard` par défaut ;
ajustez-le à l'IP/au nom DNS réel du serveur via la variable d'environnement
`SSL_AUTO_CN` (dans `--env-file` ou `-e SSL_AUTO_CN=<ip_ou_dns>`) pour éviter
un avertissement de correspondance de nom en plus de celui, inévitable, lié à
l'absence de CA reconnue.

**Pour fournir votre propre certificat** (recommandé en production réelle :
Let's Encrypt, PKI interne, etc.), déposez-le sur le serveur et montez-le en
volume — `docker-entrypoint.sh` détecte qu'il existe déjà et ne le régénère pas :

```bash
sudo mkdir -p /etc/siem-dashboard/certs
# copiez votre cert.pem / key.pem (ou ceux générés par Let's Encrypt / votre PKI interne)
sudo cp cert.pem key.pem /etc/siem-dashboard/certs/
sudo chmod 644 /etc/siem-dashboard/certs/key.pem
```

> Le conteneur tourne en utilisateur non-root (`appuser`, uid 1000) ; avec
> Docker/Podman rootless, cet uid est remappé et ne correspond généralement
> **pas** à l'uid du propriétaire du fichier côté hôte. Un `key.pem` en
> `600` (lecture restreinte au seul propriétaire) provoque alors une
> `PermissionError` au démarrage d'uvicorn (vérifié en testant ce déploiement).
> `644` reste raisonnable ici : le fichier n'est exposé à aucun service
> réseau, seuls les comptes locaux du serveur de production y ont accès.

> En production, préférez un certificat signé par une CA reconnue ou interne
> plutôt que l'auto-signé généré par défaut — celui-ci convient pour
> démarrer rapidement ou pour des environnements internes/de test.

## 8) Production - lancer le conteneur Docker

> Le `-v /etc/siem-dashboard/certs:/app/certs:ro` des commandes ci-dessous
> est **optionnel** depuis l'auto-génération de certificat (section 7) :
> omettez-le pour démarrer rapidement avec un certificat auto-signé éphémère,
> ou gardez-le pour fournir/persister votre propre certificat.

### Option A - PostgreSQL sur un serveur distant

```bash
sudo docker pull myregistry.example.com/siem-dashboard:latest

sudo docker rm -f siem-dashboard || true
sudo docker run -d \
  --name siem-dashboard \
  --restart unless-stopped \
  -p 5000:5000 \
  --env-file /etc/siem-dashboard/.env \
  -v /etc/siem-dashboard/certs:/app/certs:ro \
  myregistry.example.com/siem-dashboard:latest
```

### Option B - PostgreSQL sur le même hôte Oracle Linux

Si la base de données PostgreSQL tourne sur le même serveur que Docker, le
conteneur a besoin d'atteindre l'hôte depuis son propre réseau (pont Docker)
puisque le port 5000→5000 est mappé explicitement (incompatible avec
`--network host`, qui ignore les mappages `-p`) :

```bash
sudo docker rm -f siem-dashboard || true
sudo docker run -d \
  --name siem-dashboard \
  --restart unless-stopped \
  -p 5000:5000 \
  --add-host=host.docker.internal:host-gateway \
  --env-file /etc/siem-dashboard/.env \
  -v /etc/siem-dashboard/certs:/app/certs:ro \
  -e DB_HOST=host.docker.internal \
  myregistry.example.com/siem-dashboard:latest
```

> `--add-host=host.docker.internal:host-gateway` (Docker ≥ 20.10) fait
> pointer ce nom vers l'IP de l'hôte depuis le conteneur. Assurez-vous que
> PostgreSQL accepte les connexions depuis l'IP du pont Docker (`pg_hba.conf`
> + `listen_addresses`), pas seulement `127.0.0.1`.

> Si vous utilisez Docker Hub, remplacez `myregistry.example.com/siem-dashboard:latest` par `mydockerhubuser/siem-dashboard:latest`.

## 9) Accès depuis l'IP publique

Ouvrez dans un navigateur :

```text
https://<PROD_IP>:5000/
```

> Avec un certificat auto-signé, le navigateur affichera un avertissement
> (à accepter manuellement) tant qu'un certificat signé par une CA de
> confiance n'est pas utilisé.

## 10) Notes de sécurité

- Les secrets DB ne sont pas dans l'image Docker.
- Le `--env-file` est utilisé au runtime pour isoler les identifiants.
- `.env` est déjà listé dans `.gitignore`.
- Ne publiez jamais le fichier `/etc/siem-dashboard/.env` dans un dépôt.
- Le certificat et la clé TLS (`certs/`) sont exclus de l'image via
  `.dockerignore` : ils ne doivent jamais être poussés sur un registry public
  (ex: docker.io) ; ils sont fournis uniquement au runtime via `-v ...:/app/certs:ro`.
- Le conteneur tourne en utilisateur non-root (`appuser`) et écoute sur le
  port 5000 (identique à `run_fastapi.py` en dev) ; c'est `docker run -p
  5000:5000` qui expose ce port côté hôte.

## 11) Index requis pour la pagination par curseur (à exécuter une fois)

La recherche avancée et la liste détaillée du dashboard paginent
`siem.p_c_data_all` (table de plusieurs milliards de lignes) par curseur
(`eventtime`, `id`) plutôt que par `OFFSET`. Cela nécessite un index dédié,
**à créer manuellement sur la base de production** (pas appliqué
automatiquement par le déploiement Docker) :

```bash
psql -h <host> -U <user> -d <dbname> -f migrations/0001_p_c_data_all_keyset_index.sql
```

Voir `migrations/0001_p_c_data_all_keyset_index.sql` pour le détail (usage de
`CONCURRENTLY`, vérification post-création via `\d siem.p_c_data_all` et
`EXPLAIN ANALYZE`).
