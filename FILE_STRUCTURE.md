# Structure de Fichiers par Onglet et Section

## 📂 Arborescence Complète

```
SIEM-SAKAR/
│
├── 📄 main.py                          # Point d'entrée principal
├── 📄 run.py                           # Script de démarrage
├── 📄 config.py                        # Configuration centralisée
├── 📄 requirements.txt                 # Dépendances
├── 📄 README.md                        # Documentation générale
├── 📄 ARCHITECTURE.md                  # Architecture détaillée
├── 📄 FILE_STRUCTURE.md                # Ce fichier
├── 📄 .gitignore                       # Fichiers à ignorer
│
├── 📁 data/                            # 🟦 ONGLET: DASHBOARD
│   ├── __init__.py
│   └── 📄 sample_data.py               # Données des 5 sections
│       └── get_events_per_source()       → Section 1: Events per source
│       └── get_top_compromised_devices() → Section 2: Top compromised devices
│       └── get_events_per_type()         → Section 3: Events per type
│       └── get_events_per_severity()     → Section 4: Events per severity
│       └── get_alerts()                  → Section 5: Alerts
│       └── get_dashboard_data()          → Fonction principale
│
├── 📁 routes/                          # 🟦 ONGLET: DASHBOARD
│   ├── __init__.py
│   └── 📄 dashboard.py                 # Routes du Dashboard
│       └── home()                      → GET / (Page principale)
│       └── dashboard_data()            → GET /api/dashboard-data (JSON)
│       └── health()                    → GET /health (Santé)
│
├── 📁 search/                          # 🟩 ONGLET: SEARCH & TIME SELECTION
│   ├── __init__.py
│   ├── 📄 search_data.py               # Données de recherche
│   │   └── Section 1: Global Search Assistant
│   │       └── get_search_fields()     → 20 champs disponibles
│   │       └── Champs supportés (text, select, datetime, number)
│   │   └── Section 2: Custom SQL WHERE Builder
│   │       └── execute_search()        → Exécute recherche avec filtres + WHERE
│   │   └── Résultats
│   │       └── get_sample_search_results()  → Graphiques + Tableau détaillé
│   │
│   └── 📄 search_routes.py             # Routes de recherche
│       └── search_page()               → GET /search (Page recherche)
│       └── get_fields()                → GET /search/api/fields (20 champs)
│       └── search()                    → POST /search/api/search (Recherche)
│       └── sample_results()            → GET /search/api/sample-results
│
├── 📁 utils/                           # 🔧 Utilitaires communs
│   ├── __init__.py
│   └── 📄 helpers.py                   # Fonctions utilitaires
│       └── get_current_timestamp()
│       └── format_json_data()
│       └── get_severity_color()
│       └── validate_dashboard_data()
│
└── 📁 templates/                       # 🎨 Templates HTML
    ├── 📄 index.html                   # 🟦 ONGLET: DASHBOARD
    │   ├── Navigation (Tabs)
    │   ├── Section 1: Events per source (Doughnut Chart)
    │   ├── Section 2: Top compromised devices (Table)
    │   ├── Section 2: Events per type (Bar Chart)
    │   ├── Section 4: Events per severity (Pie Chart)
    │   └── Section 5: Alerts (Alert Cards)
    │
    └── 📄 search.html                  # 🟩 ONGLET: SEARCH & TIME SELECTION
        ├── Navigation (Tabs)
        ├── Section 1: Global Search Assistant
        │   ├── 20 champs de recherche (formulaire)
        │   │   ├── Timestamp (datetime)
        │   │   ├── Source IP (text)
        │   │   ├── Destination IP (text)
        │   │   ├── Event Type (select)
        │   │   ├── Severity Level (select)
        │   │   ├── Log Source (select)
        │   │   ├── Hostname (select)
        │   │   ├── Username (text)
        │   │   ├── Protocol (select)
        │   │   ├── Port Number (number)
        │   │   ├── Action (select)
        │   │   ├── Status (select)
        │   │   ├── User Agent (text)
        │   │   ├── Country (select)
        │   │   ├── Domain (text)
        │   │   ├── Bytes Sent (number)
        │   │   ├── Bytes Received (number)
        │   │   ├── Duration (number)
        │   │   ├── Request ID (text)
        │   │   └── Tags (text)
        │   ├── Boutons: Execute Search / Clear Filters
        │   └── Affichage des filtres actifs (badges)
        │
        ├── Section 2: Custom SQL WHERE Builder
        │   ├── Zone de texte SQL (textarea)
        │   ├── SQL Preview (affichage)
        │   └── Boutons: Execute with SQL / Clear SQL
        │
        └── Résultats
            ├── Count by Event Type (Bar Chart)
            ├── Statistiques (Total, Types, Severity, Time Range)
            ├── Tableau détaillé des résultats
            │   ├── Timestamp
            │   ├── Source IP
            │   ├── Destination IP
            │   ├── Event Type
            │   ├── Severity (colorisé)
            │   ├── Source
            │   ├── Hostname
            │   ├── Username
            │   ├── Action
            │   └── Status
            └── Boutons: Export CSV / Print
```

---

## 🗂️ Organisation par Onglet

### 🟦 ONGLET 1: DASHBOARD

| Composant | Fichier | Fonction |
|-----------|---------|----------|
| **Route** | `routes/dashboard.py` | `home()` |
| **Données Section 1** | `data/sample_data.py` | `get_events_per_source()` |
| **Données Section 2** | `data/sample_data.py` | `get_top_compromised_devices()` |
| **Données Section 3** | `data/sample_data.py` | `get_events_per_type()` |
| **Données Section 4** | `data/sample_data.py` | `get_events_per_severity()` |
| **Données Section 5** | `data/sample_data.py` | `get_alerts()` |
| **Template** | `templates/index.html` | Page principale |
| **API** | `routes/dashboard.py` | `/api/dashboard-data` |

### 🟩 ONGLET 2: SEARCH & TIME SELECTION

| Composant | Fichier | Fonction |
|-----------|---------|----------|
| **Route** | `search/search_routes.py` | `search_page()` |
| **Section 1 - Champs** | `search/search_data.py` | `get_search_fields()` |
| **Section 1 - API** | `search/search_routes.py` | `/search/api/fields` |
| **Section 2 - Logique** | `search/search_data.py` | `execute_search()` |
| **Section 2 - API** | `search/search_routes.py` | `/search/api/search` (POST) |
| **Résultats - Données** | `search/search_data.py` | `get_sample_search_results()` |
| **Résultats - API** | `search/search_routes.py` | `/search/api/sample-results` |
| **Template** | `templates/search.html` | Page recherche |

---

## 🔄 Flux de Données

### Dashboard
```
User → index.html → GET / (routes/dashboard.py)
                 → Chargement data (sample_data.py)
                 → Affichage 5 sections
                 → API: /api/dashboard-data (JSON)
```

### Search
```
User → search.html → GET /search (search/search_routes.py)
                  → Chargement 20 champs (search_data.py)
                  → Saisie filtres + SQL WHERE
                  → POST /search/api/search
                  → Exécution recherche (search_data.py)
                  → Affichage graphique + tableau (search.html)
```

---

## 📊 Fonctions par Module

### `data/sample_data.py` (5 fonctions)
1. `get_events_per_source()` - Dict avec sources/counts
2. `get_top_compromised_devices()` - List de devices
3. `get_events_per_type()` - Dict avec types/counts
4. `get_events_per_severity()` - Dict avec sévérités/counts
5. `get_alerts()` - List d'alertes
6. `get_dashboard_data()` - Agrégation de toutes les données

### `search/search_data.py` (3 fonctions)
1. `get_search_fields()` - List de 20 champs
2. `get_sample_search_results()` - Graphique + tableau d'exemple
3. `execute_search(filters, where_clause)` - Exécution recherche

### `routes/dashboard.py` (3 routes)
1. `home()` - GET /
2. `dashboard_data()` - GET /api/dashboard-data
3. `health()` - GET /health

### `search/search_routes.py` (4 routes)
1. `search_page()` - GET /search
2. `get_fields()` - GET /search/api/fields
3. `search()` - POST /search/api/search
4. `sample_results()` - GET /search/api/sample-results

---

## 🎯 Points Clés

✅ **Modularité** : Chaque onglet/section a son propre fichier
✅ **Séparation des responsabilités** : Routes, données, templates séparés
✅ **Évolutivité** : Facile d'ajouter de nouveaux onglets/sections
✅ **Testabilité** : Chaque module peut être testé indépendamment
✅ **Maintenabilité** : Code organisé et documenté