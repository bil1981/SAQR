# SIEM Dashboard - Page d'Accueil

Cette application Flask fournit un tableau de bord SIEM modulaire avec 5 sections principales pour la surveillance de la cybersécurité.

## Architecture Modulaire

Le code est maintenant organisé en modules distincts pour une meilleure maintenabilité :

> Pour l’industrialisation Docker et le déploiement en production sur Oracle Linux, voir `DEPLOYMENT.md`.

```
SIEM-SAKAR/
├── main.py                 # Point d'entrée et factory de l'application
├── run.py                  # Script de démarrage
├── config.py              # Configuration de l'application
├── requirements.txt       # Dépendances Python
├── README.md              # Documentation
├── data/                  # Module de données
│   ├── __init__.py
│   └── sample_data.py     # Données d'exemple par section
├── routes/                # Module des routes
│   ├── __init__.py
│   └── dashboard.py       # Routes du dashboard
├── utils/                 # Utilitaires
│   ├── __init__.py
│   └── helpers.py         # Fonctions utilitaires
└── templates/             # Templates HTML
    └── index.html         # Page principale du dashboard
```

## Sections du Dashboard

### **Section 1: Events per source**
Affiche la répartition des événements par source (Firewall, IDS, Syslog, CloudTrail, Windows Event Log) sous forme de graphique en secteurs.

### **Section 2: Top compromised devices**
Liste les appareils les plus compromis avec leur adresse IP/hostname et le nombre d'événements associés.

### **Section 3: Events per type**
Présente les événements par type (Authentication Failure, Port Scan, Malware Detection, etc.) sous forme de graphique en barres.

### **Section 4: Events per severity**
Affiche la distribution des événements par niveau de sévérité (Critical, High, Medium, Low, Info) sous forme de graphique circulaire.

### **Section 5: Alerts**
Section dédiée aux alertes actives avec détails sur la sévérité, la source, le message et l'appareil concerné.

## Installation et Lancement

1. **Installer les dépendances :**
```bash
pip install -r requirements.txt
```

2. **Lancer l'application en local sur le port 8080 :**
```bash
uvicorn main_fastapi:app --reload --host 0.0.0.0 --port 8080
```

3. **Accéder au dashboard :**
Ouvrir un navigateur web et aller à l'adresse `http://localhost:8080`

4. **Exécution Docker locale (accès depuis le port 8080) :**
```bash
# Copier la licence dans /tmp (recommandé pour rootless Docker)
cp .license /tmp/siem-license

# Builder et lancer le conteneur
docker build -t siem-dashboard:latest .
docker run -d --name siem-dashboard -p 8080:5000 --env-file .env -v /tmp/siem-license:/app/.license:ro siem-dashboard:latest
```

Accès : http://localhost:8080

## Endpoints FastAPI utiles
- `GET /` : page du dashboard (nécessite licence valide)
- `GET /search/` : page de recherche avancée
- `GET /api/dashboard-data` : données JSON du dashboard
- `GET /api/license/status` : état de la licence
- `POST /api/license/validate` : validation d'une clé de licence
- `POST /api/license/activate` : activation / sauvegarde d'une licence
- `DELETE /api/license/remove` : suppression de la licence locale
- `GET /api/db/settings` : paramètres de connexion PostgreSQL
- `POST /api/db/settings` : mise à jour des paramètres DB dans `.env`
- `POST /api/db/test` : test de connexion PostgreSQL

## Modules Détaillés

### `config.py`
- Configuration de l'application (clé secrète, debug, host, port)
- Configurations séparées pour développement et production

### `data/sample_data.py`
- Fonctions séparées pour chaque section du dashboard
- `get_dashboard_data()` : fonction principale qui agrège toutes les données

### `routes/dashboard.py`
- Blueprint Flask pour les routes du dashboard
- Routes : `/`, `/api/dashboard-data`, `/health`

### `utils/helpers.py`
- Fonctions utilitaires (timestamps, formatage JSON, couleurs de sévérité)
- Validation des données du dashboard

## Fonctionnalités

- **Interface responsive** : Utilise Bootstrap pour une compatibilité mobile
- **Graphiques interactifs** : Basés sur Chart.js pour visualiser les données
- **Mise à jour temps réel** : Timestamp automatiquement mis à jour
- **API REST** : Endpoint `/api/dashboard-data` pour récupérer les données JSON
- **Architecture modulaire** : Code organisé en modules réutilisables
- **Données d'exemple** : Inclut des données de démonstration pour les tests

## Personnalisation

Pour connecter le dashboard à votre vraie base de données SIEM, modifiez les fonctions dans `data/sample_data.py` pour récupérer les données depuis votre système de stockage (OpenSearch, Elasticsearch, base de données SQL, etc.).

## Technologies utilisées

- **Flask** : Framework web Python avec architecture modulaire
- **Bootstrap 5** : Framework CSS pour l'interface
- **Chart.js** : Librairie de graphiques JavaScript
- **Font Awesome** : Icônes
- **Jinja2** : Moteur de templates

## API Endpoints

- `GET /` : Page principale du dashboard
- `GET /api/dashboard-data` : Données JSON du dashboard
- `GET /health` : État de santé de l'application