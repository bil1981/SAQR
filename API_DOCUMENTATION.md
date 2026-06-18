# API Documentation & Examples

## 🌐 URLs Principales

### Onglet Dashboard
- **Page**: `http://localhost:5000/`
- **API Data**: `http://localhost:5000/api/dashboard-data`
- **Health**: `http://localhost:5000/health`

### Onglet Search
- **Page**: `http://localhost:5000/search`
- **API Fields**: `http://localhost:5000/search/api/fields`
- **API Search**: `http://localhost:5000/search/api/search` (POST)
- **API Sample**: `http://localhost:5000/search/api/sample-results`

---

## 📡 API Endpoints Détaillés

### 1️⃣ GET `/api/dashboard-data`

**Description**: Récupère toutes les données du dashboard

**Response**:
```json
{
  "events_per_source": {
    "Firewall": 1250,
    "IDS": 890,
    "Syslog": 567,
    "CloudTrail": 234,
    "Windows Event Log": 123
  },
  "top_compromised_devices": [
    {
      "ip": "192.168.1.100",
      "hostname": "web-server-01",
      "events": 45
    }
  ],
  "events_per_type": {
    "Authentication Failure": 456,
    "Port Scan": 234
  },
  "events_per_severity": {
    "Critical": 89,
    "High": 234
  },
  "alerts": [
    {
      "id": 1,
      "timestamp": "2024-01-15 14:30:25",
      "severity": "Critical",
      "message": "Multiple failed login attempts"
    }
  ]
}
```

---

### 2️⃣ GET `/health`

**Description**: Vérifier l'état de santé de l'application

**Response**:
```json
{
  "status": "healthy",
  "message": "SIEM Dashboard is running"
}
```

---

### 3️⃣ GET `/search/api/fields`

**Description**: Récupère les 20 champs disponibles pour la recherche

**Response**:
```json
{
  "fields": [
    {
      "id": "timestamp",
      "name": "Timestamp",
      "type": "datetime",
      "placeholder": "YYYY-MM-DD HH:MM:SS",
      "values": []
    },
    {
      "id": "source_ip",
      "name": "Source IP",
      "type": "text",
      "placeholder": "192.168.x.x",
      "values": ["192.168.1.1", "10.0.0.1"]
    },
    {
      "id": "event_type",
      "name": "Event Type",
      "type": "select",
      "values": [
        "Authentication Failure",
        "Port Scan",
        "Malware Detection"
      ]
    }
  ]
}
```

---

### 4️⃣ POST `/search/api/search`

**Description**: Exécute une recherche avec filtres et clause WHERE personnalisée

**Request Body**:
```json
{
  "filters": {
    "event_type": "Port Scan",
    "severity": "High",
    "source": "Firewall",
    "hostname": "web-server-01"
  },
  "where_clause": "action = 'Blocked' AND timestamp >= '2024-01-15'"
}
```

**Response**:
```json
{
  "count_by_type": {
    "Port Scan": 89,
    "Authentication Failure": 156
  },
  "detailed_rows": [
    {
      "timestamp": "2024-01-15 14:30:25",
      "source_ip": "192.168.1.50",
      "destination_ip": "192.168.1.100",
      "event_type": "Port Scan",
      "severity": "High",
      "source": "Firewall",
      "hostname": "web-server-01",
      "username": "admin",
      "protocol": "SSH",
      "port": 22,
      "action": "Blocked",
      "status": "Failure"
    }
  ]
}
```

---

### 5️⃣ GET `/search/api/sample-results`

**Description**: Récupère des résultats d'exemple pour la recherche

**Response**: Même structure que POST `/search/api/search`

---

## 💻 Exemples d'Utilisation

### Exemple 1: Recherche Simple avec Filtres

```bash
curl -X POST http://localhost:5000/search/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "filters": {
      "event_type": "Malware Detection",
      "severity": "Critical"
    },
    "where_clause": null
  }'
```

### Exemple 2: Recherche avec SQL WHERE Personnalisé

```bash
curl -X POST http://localhost:5000/search/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "filters": {
      "source": "Firewall"
    },
    "where_clause": "action IN ('"'"'Blocked'"'"', '"'"'Quarantined'"'"') AND duration > 300"
  }'
```

### Exemple 3: Recherche Multi-Critères Avancée

```bash
curl -X POST http://localhost:5000/search/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "filters": {
      "event_type": "DDoS Attack",
      "severity": "Critical",
      "country": "China",
      "status": "Failure"
    },
    "where_clause": "bytes_sent > 1048576 AND port IN (80, 443, 8080)"
  }'
```

### Exemple 4: Recherche Temporelle

```bash
curl -X POST http://localhost:5000/search/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "filters": {
      "source": "Windows Event Log"
    },
    "where_clause": "timestamp BETWEEN '"'"'2024-01-15 00:00:00'"'"' AND '"'"'2024-01-15 23:59:59'"'"'"
  }'
```

---

## 🎨 Utilisation JavaScript/Frontend

### Récupérer les Champs

```javascript
fetch('/search/api/fields')
  .then(response => response.json())
  .then(data => {
    console.log(data.fields); // Array de 20 champs
  });
```

### Exécuter une Recherche

```javascript
const payload = {
  filters: {
    event_type: "Port Scan",
    severity: "High"
  },
  where_clause: "action = 'Alert'"
};

fetch('/search/api/search', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(payload)
})
.then(response => response.json())
.then(data => {
  console.log('Graphique:', data.count_by_type);
  console.log('Tableau:', data.detailed_rows);
});
```

### Obtenir les Résultats d'Exemple

```javascript
fetch('/search/api/sample-results')
  .then(response => response.json())
  .then(data => {
    // Afficher les graphiques et tableaux
    updateChart(data.count_by_type);
    updateTable(data.detailed_rows);
  });
```

---

## 📊 Structure des 20 Champs

| # | Champ | Type | Valeurs d'Exemple |
|---|-------|------|-------------------|
| 1 | Timestamp | datetime | 2024-01-15 14:30:25 |
| 2 | Source IP | text | 192.168.1.1, 10.0.0.1 |
| 3 | Destination IP | text | 192.168.1.100 |
| 4 | Event Type | select | Port Scan, Malware Detection |
| 5 | Severity | select | Critical, High, Medium, Low |
| 6 | Log Source | select | Firewall, IDS, Syslog |
| 7 | Hostname | select | web-server-01, db-server-01 |
| 8 | Username | text | admin, user1, service_account |
| 9 | Protocol | select | TCP, UDP, HTTP, HTTPS, SSH |
| 10 | Port | number | 22, 80, 443, 3306 |
| 11 | Action | select | Allowed, Blocked, Alert |
| 12 | Status | select | Success, Failure, Timeout |
| 13 | User Agent | text | Mozilla/5.0, Chrome, Firefox |
| 14 | Country | select | USA, France, China, Russia |
| 15 | Domain | text | example.com, internal.local |
| 16 | Bytes Sent | number | 1024, 2048 |
| 17 | Bytes Received | number | 4096, 8192 |
| 18 | Duration | number | 60, 300, 3600 |
| 19 | Request ID | text | UUID ou ID personnalisé |
| 20 | Tags | text | malware, suspicious, critical |

---

## 🔐 Sécurité SQL

⚠️ **Note Importante**: 
- Dans l'environnement de production, les clauses WHERE doivent être validées
- Utiliser des requêtes paramétrées (parameterized queries)
- Implémenter une validation/whitelist des opérateurs SQL autorisés

---

## 📈 Performances

### Optimisations Recommandées
1. Ajouter une pagination pour le tableau des résultats
2. Implémenter un cache pour les résultats courants
3. Optimiser les requêtes de base de données
4. Ajouter des indices sur les colonnes fréquemment recherchées

### Limites Actuelles
- Les résultats d'exemple sont limités à 5 lignes
- Pas de pagination
- Pas de tri des résultats (côté serveur)

---

## 🧪 Tests

### Test Endpoint Dashboard
```bash
curl http://localhost:5000/api/dashboard-data | python -m json.tool
```

### Test Endpoint Search Fields
```bash
curl http://localhost:5000/search/api/fields | python -m json.tool
```

### Test Endpoint Health
```bash
curl http://localhost:5000/health
```

---

## 📝 Codes de Réponse HTTP

| Code | Signification |
|------|--------------|
| 200 | OK - Requête réussie |
| 400 | Bad Request - Paramètres invalides |
| 404 | Not Found - Ressource introuvable |
| 500 | Server Error - Erreur serveur |

---

## 🔄 Workflow Complet de Recherche

```
1. User → Visite /search
          ↓
2. Frontend → GET /search/api/fields
          ↓
3. Affichage des 20 champs
          ↓
4. User → Sélectionne filtres + entre SQL WHERE
          ↓
5. Frontend → POST /search/api/search
          ↓
6. Backend → execute_search(filters, where_clause)
          ↓
7. Frontend → Affiche graphique + tableau
```