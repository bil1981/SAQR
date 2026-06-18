# 📊 SIEM Dashboard - Vue d'Ensemble Visuelle

## 🎯 2 Onglets Principaux

```
┌─────────────────────────────────────────────────────────────────┐
│                    SIEM DASHBOARD                               │
│  [Dashboard]          [Search & Time Selection]                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔵 ONGLET 1: DASHBOARD

```
┌──────────────────────────────────────┬──────────────────────────────────┐
│  Section 1: Events per Source        │  Section 2: Top Compromised      │
│  (Doughnut Chart)                    │  Devices (Table)                 │
│                                      │                                  │
│  ┌──────────────┐                    │  IP              Hostname   Events│
│  │   Firewall   │ 1250               │  192.168.1.100   web-01      45  │
│  │     IDS      │ 890                │  192.168.1.101   db-01       32  │
│  │   Syslog     │ 567                │  10.0.0.50       ws-15       28  │
│  └──────────────┘                    │  192.168.1.102   app-01      22  │
│                                      │  10.0.0.75       laptop-03   18  │
└──────────────────────────────────────┴──────────────────────────────────┘

┌──────────────────────────────────────┬──────────────────────────────────┐
│  Section 2: Events per type          │  Section 4: Events per Severity  │
│  (Bar Chart)                         │  (Pie Chart)                     │
│                                      │                                  │
│  Auth Failure    ████████            │  Critical    █████ 89           │
│  Port Scan       ████                │  High        ███████ 234        │
│  Malware Det.    ██                  │  Medium      ██████████ 456    │
│  DDoS Attack     █                   │  Low         ██████████████ 1234│
│  Policy Viol.    █                   │  Info        ██████████████ 2345│
│                                      │                                  │
└──────────────────────────────────────┴──────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────┐
│  Section 5: Alerts (Alert Cards)                                         │
│  ┌────────────────────────────────────────────────────────────────────┐  │
│  │ 🔴 CRITICAL | Firewall | Multiple failed login attempts           │  │
│  │ 🟠 HIGH | IDS | Port scan detected from 203.0.113.1              │  │
│  │ 🟠 HIGH | Syslog | Suspicious file modification                  │  │
│  │ 🟡 MEDIUM | CloudTrail | Unusual API activity                    │  │
│  │ 🟡 MEDIUM | Windows Event Log | Service account password changed │  │
│  └────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────┘
```

---

## 🟢 ONGLET 2: SEARCH & TIME SELECTION

### 📋 Section 1: Global Search Assistant (20 Champs)

```
┌────────────────────────────────────────────────────────────────────────┐
│ Section 1: Global Search Assistant (20 Fields)                         │
├────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Timestamp [__________] | Source IP [__________] | Dest IP [_____]   │
│  Event Type [Dropdown ▼] | Severity [Dropdown ▼] | Source [Drop ▼]   │
│  Hostname [Dropdown ▼] | Username [__________] | Protocol [Drop ▼]   │
│  Port [__________] | Action [Dropdown ▼] | Status [Dropdown ▼]       │
│  User Agent [__________] | Country [Dropdown ▼] | Domain [________]   │
│  Bytes Sent [__________] | Bytes Received [__________] | Dur [____]  │
│  Request ID [__________] | Tags [__________]                          │
│                                                                         │
│  [🔍 Execute Search]  [🔄 Clear Filters]                              │
│                                                                         │
│  Active Filters: [Event Type: Port Scan ×] [Severity: High ×]        │
└────────────────────────────────────────────────────────────────────────┘
```

### 🔧 Section 2: Custom SQL WHERE Builder

```
┌────────────────────────────────────────────────────────────────────────┐
│ Section 2: Custom SQL WHERE Clause Builder                             │
├────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│ Custom WHERE Clause:                                                   │
│ ┌───────────────────────────────────────────────────────────────────┐  │
│ │ severity IN ('Critical', 'High') AND                              │  │
│ │ action = 'Blocked' AND                                            │  │
│ │ timestamp >= '2024-01-15'                                         │  │
│ └───────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│ [▶ Execute with SQL]  [🗑️ Clear SQL]                                  │
│                                                                         │
│ SQL Preview: SELECT * FROM events WHERE                                │
│              severity IN ('Critical', 'High') AND action = 'Blocked'   │
└────────────────────────────────────────────────────────────────────────┘
```

### 📊 Résultats: Graphique + Tableau

```
┌────────────────────────────────────────────────────────────────────────┐
│ Results: Count by Event Type & Detailed Rows                           │
├──────────────────────────┬──────────────────────────────────────────────┤
│ Count by Event Type      │ Summary Statistics                           │
│ (Bar Chart)              │ Total Events Found:        45               │
│                          │ Event Types:               8                │
│  ████ Port Scan (89)     │ Highest Severity:          Critical         │
│  ███ Auth Failure (156)   │ Time Range:                14:30-15:20     │
│  ██ Suspicious (67)       │                                            │
│  █ Malware (23)           │                                            │
│  █ DDoS (12)              │                                            │
│                          │                                            │
└──────────────────────────┴──────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────────┐
│ Detailed Event Rows LIMIT 1000                                                    │
├──────┬──────────┬──────────┬───────────┬──────────┬────────┬──────────┤
│ Time │ Src IP   │ Dst IP   │ Type      │ Severity │ Source │ Hostname │
├──────┼──────────┼──────────┼───────────┼──────────┼────────┼──────────┤
│14:30 │192.1.50  │192.1.100 │Port Scan  │ 🔴 High  │ IDS    │ web-01   │
│14:25 │203.0.113 │192.1.101 │Auth Fail  │ 🔴 High  │ FW     │ db-01    │
│14:20 │10.0.0.50 │192.1.102 │Suspicious│ 🟡 Med   │ Syslog │ app-01   │
│14:15 │192.1.75  │10.0.0.75 │Policy Vio│ 🟡 Med   │ CT     │ ws-03    │
│14:10 │172.16.0  │192.1.100 │Malware   │ 🔴 Crit  │ WEL    │ ws-15    │
└──────┴──────────┴──────────┴───────────┴──────────┴────────┴──────────┘

[📥 Export CSV]  [🖨️ Print]
```

---

## 📁 Organisation Modulaire du Code

```
┌─ ONGLET DASHBOARD ──────────────────┐    ┌─ ONGLET SEARCH ─────────────────┐
│                                     │    │                                  │
│  routes/dashboard.py                │    │  search/search_routes.py         │
│  ├─ home()                          │    │  ├─ search_page()               │
│  ├─ dashboard_data()                │    │  ├─ get_fields()                │
│  └─ health()                        │    │  ├─ search()                    │
│                                     │    │  └─ sample_results()            │
│  data/sample_data.py                │    │                                  │
│  ├─ get_events_per_source()         │    │  search/search_data.py          │
│  ├─ get_top_compromised_devices()   │    │  ├─ get_search_fields()         │
│  ├─ get_events_per_type()           │    │  ├─ get_sample_search_results() │
│  ├─ get_events_per_severity()       │    │  └─ execute_search()            │
│  ├─ get_alerts()                    │    │                                  │
│  └─ get_dashboard_data()            │    │  search/__init__.py             │
│                                     │    │  └─ Exports search_bp           │
│  templates/index.html               │    │                                  │
│  ├─ 5 Sections                      │    │  templates/search.html          │
│  └─ Charts + Tables                 │    │  ├─ Section 1 (20 fields)       │
│                                     │    │  ├─ Section 2 (SQL WHERE)       │
└─────────────────────────────────────┘    │  └─ Results (Chart + Table)     │
                                            └──────────────────────────────────┘
         │                                         │
         └──────────────┬──────────────────────────┘
                        │
                        ▼
              main.py (Application Factory)
              ├─ create_app()
              ├─ register_blueprint(dashboard_bp)
              └─ register_blueprint(search_bp)
```

---

## 🔄 Flux de Données Complet

### Dashboard Flow
```
User Browser
    │
    ├─ GET / (page dashboard)
    │  ├─ render templates/index.html
    │  └─ charge les 5 sections
    │
    └─ GET /api/dashboard-data
       ├─ appelle data/sample_data.py
       ├─ retourne JSON
       └─ affiche graphiques et tableaux
```

### Search Flow
```
User Browser
    │
    ├─ GET /search (page recherche)
    │  ├─ render templates/search.html
    │  └─ charge les 20 champs
    │
    ├─ GET /search/api/fields
    │  ├─ appelle search/search_data.py::get_search_fields()
    │  ├─ retourne 20 champs
    │  └─ peuple le formulaire
    │
    ├─ User saisit filtres + SQL WHERE
    │  │
    │  └─ POST /search/api/search
    │     ├─ appelle search/search_data.py::execute_search()
    │     ├─ retourne count_by_type + detailed_rows
    │     └─ affiche graphique + tableau
    │
    └─ GET /search/api/sample-results
       ├─ charge résultats d'exemple
       └─ affiche données initiales
```

---

## 🎨 Coloration des Sévérités

```
🔴 Critical  (Red)    #dc3545
🟠 High      (Orange) #fd7e14
🟡 Medium    (Yellow) #ffc107
🟢 Low       (Green)  #28a745
🔵 Info      (Blue)   #17a2b8
```

---

## 💾 Fichiers par Catégorie

### Configuration
- `main.py` - Point d'entrée
- `config.py` - Configuration centralisée
- `requirements.txt` - Dépendances

### Données
- `data/sample_data.py` - Dashboard data (5 sections)
- `search/search_data.py` - Search data (20 champs + résultats)

### Routes
- `routes/dashboard.py` - Dashboard routes
- `search/search_routes.py` - Search routes

### Templates
- `templates/index.html` - Dashboard page
- `templates/search.html` - Search page

### Documentation
- `README.md` - Documentation générale
- `ARCHITECTURE.md` - Architecture détaillée
- `FILE_STRUCTURE.md` - Arborescence complète
- `API_DOCUMENTATION.md` - Endpoints et exemples
- `VISUAL_OVERVIEW.md` - Ce fichier

---

## 🚀 Résumé Exécutif

✅ **2 onglets complets et fonctionnels**
✅ **Onglet Dashboard** : 5 sections avec graphiques et tableaux
✅ **Onglet Search** : 20 champs + SQL WHERE builder + résultats graphiques
✅ **Architecture modulaire** : Séparation onglet/section/fichier
✅ **API complète** : Endpoints pour toutes les fonctionnalités
✅ **Interface moderne** : Bootstrap 5 + Chart.js
✅ **Code professionnel** : Bien organisé et documenté
✅ **Prêt pour la production** : Structure évolutive et testable