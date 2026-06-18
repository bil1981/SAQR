SIEM Dashboard — Déploiement (Oracle Linux 8.10)

Ce dossier contient des artefacts d'installation pour déployer l'application en production :

- `install_production.sh` : script d'installation (exécuter en tant que root).
- `siem-dashboard.service` : unité `systemd` à copier dans `/etc/systemd/system/`.
- `nginx_siem.conf` : template Nginx à copier dans `/etc/nginx/conf.d/siem-dashboard.conf`.

Usage rapide
------------
1. Copier les fichiers sur le serveur de production (ou cloner le repo).
2. Préparer les fichiers sensibles sur le serveur :
   - `/etc/siem-dashboard/.env` (DB_HOST, DB_USER, DB_PASSWORD, SECRET_KEY, PORT)
   - `/etc/siem-dashboard/.license` (fichier de licence JSON)

3. Exécuter (en root) :

```bash
# exemple : depuis le répertoire du repo
REPO_URL="" \                      # ou l'url git si vous voulez cloner
ENV_SRC="/path/to/.env" \         # chemin local vers le .env à copier
LICENSE_SRC="/path/to/.license" \ # chemin local vers la licence
./deploy/install_production.sh
```

4. Vérifier les services :

```bash
systemctl status siem-dashboard.service
journalctl -u siem-dashboard -f
nginx -t && systemctl restart nginx
```

Adapter `nginx_siem.conf` :
- Remplacer `server_name example.com` par votre domaine ou IP publique.
- Pour HTTPS utilisez `certbot --nginx -d example.com` (requiert DNS dirigé vers le serveur).

Conseils de sécurité
--------------------
- Ne pas committer `/etc/siem-dashboard/.env` ou la licence dans Git.
- Permissions recommandées : `chown root:siem /etc/siem-dashboard/.env /etc/siem-dashboard/.license && chmod 640 ...`
- Sur SELinux, exécuter : `setsebool -P httpd_can_network_connect 1` et appliquer `restorecon` si nécessaire.

Dépannage
---------
- Si l'application ne démarre pas, regarder `journalctl -u siem-dashboard`.
- Si Nginx renvoie 502, vérifier que `uvicorn` écoute bien sur `127.0.0.1:5000` et que `PORT` est cohérent entre `/etc/siem-dashboard/.env` et le service systemd.

Besoin d'automatisation supplémentaire ?
- Je peux :
  - Générer un playbook Ansible ou un script cloud-init.
  - Ajouter une vérification post-installation (tests health + smoke).


