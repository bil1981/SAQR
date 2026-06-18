# SIEM Dashboard - Architecture Complète

Tableau de bord SIEM modulaire avec 2 onglets principaux : Dashboard et Search & Time Selection.

## 📋 Nouvelle Architecture (avec Search)

```
SIEM-SAKAR/
├── main.py                 # 🏭 Factory Flask + enregistrement blueprints
├── run.py                  # 🚀 Script de démarrage
├── config.py              # ⚙️ Configuration
├── requirements.txt       # 📋 Dépendances
├── README.md              # 📖 Documentation
│
├── data/                  # 📊 Module Dashboard Data
│   ├── __init__.py
│   └── sample_data.py     # Données des 5 sections
│
├── routes/                # 🛣️ Module Dashboard Routes
│   ├── __init__.py
│   └── dashboard.py       # Routes Dashboard
│
├── search/                # 🔍 MODULE SEARCH (NOUVEAU)
│   ├── __init__.py
│   ├── search_data.py     # 20 champs + résultats
│   └── search_routes.py   # Routes Search
│
├── utils/                 # 🔧 Utilitaires
│   ├── __init__.py
│   └── helpers.py
│
└── templates/             # 🎨 HTML Templates
    ├── index.html         # Onglet Dashboard
    └── search.html        # Onglet Search & Time Selection (NOUVEAU)
```

## 🎯 Onglet 1: DASHBOARD

### Section 1: Events per source
- Graphique en secteurs (Doughnut)
- Distribution par source : Firewall, IDS, Syslog, CloudTrail, Windows Event Log

### Section 2: 5 Top compromised devices
- Tableau avec IP/Hostname
- Nombre d'événements par appareil

### Section 3: Events per type
- Graphique en barres
- Types d'événements détectés

### Section 4: Events per severity
- Graphique circulaire
- Niveaux de sévérité : Critical, High, Medium, Low, Info

### Section 5: Alerts
- Alertes actives
- Détails : sévérité, source, message, appareil

---

## 🔍 Onglet 2: SEARCH & TIME SELECTION

### **Section 1: Global Search Assistant (20 Champs)**

Les 20 champs disponibles :

1. **Timestamp** - Date/Heure (datetime)
2. **Source IP** - Adresse IP source (text)
3. **Destination IP** - Adresse IP destination (text)
4. **Event Type** - Type d'événement (select)
   - Authentication Failure
   - Port Scan
   - Malware Detection
   - DDoS Attack
   - Policy Violation
   - Suspicious Traffic
   - Intrusion Attempt
   - Data Exfiltration

5. **Severity Level** - Niveau de sévérité (select)
   - Critical, High, Medium, Low, Info

6. **Log Source** - Source du log (select)
   - Firewall, IDS, Syslog, CloudTrail, Windows Event Log, Web Server, Database, Application

7. **Hostname** - Nom d'hôte (select)
8. **Username** - Nom d'utilisateur (text)
9. **Protocol** - Protocole (select)
   - TCP, UDP, ICMP, HTTP, HTTPS, SSH, FTP, DNS

10. **Port Number** - Numéro de port (number)
11. **Action** - Action prise (select)
    - Allowed, Blocked, Monitored, Quarantined, Alert

12. **Status** - Statut (select)
    - Success, Failure, Timeout, Incomplete, Pending

13. **User Agent** - User Agent (text)
14. **Country** - Pays (select)
15. **Domain** - Domaine (text)
16. **Bytes Sent** - Octets envoyés (number)
17. **Bytes Received** - Octets reçus (number)
18. **Duration** - Durée en secondes (number)
19. **Request ID** - ID de requête (text)
20. **Tags** - Étiquettes (text)

#### Fonctionnalités :
- Sélection multiple de champs
- Affichage des filtres actifs en badges
- Boutons Execute Search / Clear Filters

### **Section 2: Custom SQL WHERE Clause Builder**

#### Éditeur SQL:
- Zone de texte pour écrire des clauses WHERE personnalisées
- Syntaxe SQL complète supportée
- Exemples :
  ```sql
  severity IN ('Critical', 'High') AND timestamp >= '2024-01-15'
  source = 'Firewall' AND action = 'Blocked'
  event_type LIKE '%Malware%' OR severity = 'Critical'
  ```

#### Fonctionnalités:
- **SQL Preview** : Affiche la requête complète générée
- Combinaison des filtres et clause WHERE personnalisée
- Buttons: Execute with SQL / Clear SQL

### **Résultats : Graphique + Tableau Détaillé**

#### Graphique (Count by Event Type):
- Graphique en barres
- Montre le nombre d'événements par type

#### Statistiques:
- Total Events Found
- Event Types
- Highest Severity
- Time Range

#### Tableau Détaillé:
Affiche les colonnes :
- Timestamp
- Source IP
- Destination IP
- Event Type
- Severity (colorisé)
- Source
- Hostname
- Username
- Action
- Status

#### Fonctionnalités:
- Scroll horizontal/vertical
- Couleurs de sévérité
- Export CSV
- Print

---

## 🔌 API Endpoints

### Dashboard
- `GET /` - Page principale (Dashboard)
- `GET /api/dashboard-data` - JSON des données du dashboard
- `GET /health` - État de santé

### Search
- `GET /search` - Page de recherche
- `GET /search/api/fields` - 20 champs disponibles
- `POST /search/api/search` - Exécute une recherche
  ```json
  {
    "filters": {
      "event_type": "Port Scan",
      "severity": "High"
    },
    "where_clause": "source = 'Firewall'"
  }
  ```
- `GET /search/api/sample-results` - Résultats d'exemple

---

## 📁 Structure Modulaire Détaillée

### `main.py`
```python
# Fonction factory pour créer l'application
create_app(config_name='default')

# Enregistre les blueprints :
# - dashboard_bp
# - search_bp
```

### `search/search_data.py`
```python
get_search_fields()              # Retourne les 20 champs
get_sample_search_results()      # Résultats d'exemple
execute_search(filters, where)   # Exécute une recherche
```

### `search/search_routes.py`
```python
@search_bp.route('/')                    # Page search
@search_bp.route('/api/fields')          # Champs disponibles
@search_bp.route('/api/search', POST)    # Recherche
@search_bp.route('/api/sample-results')  # Résultats d'exemple
```

### `data/sample_data.py`
```python
get_events_per_source()          # Section 1 Dashboard
get_top_compromised_devices()    # Section 2 Dashboard
get_events_per_type()            # Section 3 Dashboard
get_events_per_severity()        # Section 4 Dashboard
get_alerts()                     # Section 5 Dashboard
get_dashboard_data()             # Fonction principale
```

### `routes/dashboard.py`
```python
@dashboard_bp.route('/')                 # Page dashboard
@dashboard_bp.route('/api/dashboard-data')  # JSON données
@dashboard_bp.route('/health')           # État de santé
```

---

## 🚀 Installation et Utilisation

### Installation
```bash
# Installer les dépendances
pip install -r requirements.txt
```

### Démarrage
```bash
# Via script de démarrage
python run.py

# Ou directement
python main.py
```

### Accès
- **Dashboard** : http://localhost:5000
- **Search** : http://localhost:5000/search

---

## 🎨 Technologies

- **Backend** : Flask, Python
- **Frontend** : Bootstrap 5, Chart.js, JavaScript
- **Architecture** : Modulaire (Blueprints, Factory Pattern)

---

## 📝 Fichiers par Onglet et Section

### Onglet Dashboard
- **Routes** : `routes/dashboard.py`
- **Données** : `data/sample_data.py`
- **Template** : `templates/index.html`

### Onglet Search (NOUVEAU)
- **Routes** : `search/search_routes.py`
- **Données** : `search/search_data.py`
  - Section 1 (20 champs) : `get_search_fields()`
  - Section 2 (SQL WHERE) : `execute_search()`, `search_routes.py`
  - Résultats : `get_sample_search_results()`, graphiques et tableaux
- **Template** : `templates/search.html`

---

## 💡 Notes

- Le code est complètement modulaire et organisé par onglet et section
- Chaque onglet a ses propres routes, données et template
- Les résultats sont affichés en graphiques (Chart.js) + tableaux détaillés
- Les filtres et clause WHERE sont combinés pour une recherche puissante
- La structure permet une évolution facile (ajout d'autres onglets/sections)