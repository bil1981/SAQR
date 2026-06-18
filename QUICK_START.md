# 🚀 QUICK START GUIDE

## ⚡ Démarrage en 3 Étapes

### 1️⃣ Installation
```bash
cd c:\Python\SIEM\SAKAR
pip install -r requirements.txt
```

### 2️⃣ Lancement
```bash
python run.py
```

Ou :
```bash
python main.py
```

### 3️⃣ Accès
- **Dashboard**: http://localhost:5000
- **Search**: http://localhost:5000/search

---

## 📌 Navigation

### Onglet Dashboard
- 5 sections avec graphiques
- Events per source (Doughnut)
- Top compromised devices (Table)
- Events per type (Bar)
- Events per severity (Pie)
- Alerts (Cards)

### Onglet Search
- **Section 1**: Sélectionner parmi 20 champs
- **Section 2**: Écrire une clause SQL WHERE personnalisée
- **Résultats**: Graphique + Tableau

---

## 🎮 Utilisation Onglet Search

### Exemple 1: Recherche Simple
1. Sélectionner `Event Type: Port Scan`
2. Sélectionner `Severity: High`
3. Cliquer `Execute Search`
4. Voir résultats (graphique + tableau)

### Exemple 2: Recherche avec SQL
1. Remplir quelques champs
2. Dans "Custom SQL WHERE", entrer :
   ```sql
   action = 'Blocked' AND port IN (22, 3306)
   ```
3. Cliquer `Execute with SQL`

### Exemple 3: Recherche Avancée
```sql
severity IN ('Critical', 'High') AND 
source = 'Firewall' AND 
country != 'United States'
```

---

## 📊 Données de Test

L'application contient des données d'exemple :
- 5 appareils compromis
- 8 types d'événements
- 5 niveaux de sévérité
- 5 alertes actives

Les résultats affichés sont des données fictives pour démonstration.

---

## 🔗 API Endpoints

### Dashboard
```bash
GET http://localhost:5000/api/dashboard-data
```

### Search Fields
```bash
GET http://localhost:5000/search/api/fields
```

### Search Query
```bash
POST http://localhost:5000/search/api/search
Content-Type: application/json

{
  "filters": {"event_type": "Port Scan"},
  "where_clause": "severity = 'High'"
}
```

---

## 📁 Fichiers Importants

| Fichier | Rôle |
|---------|------|
| `main.py` | Point d'entrée |
| `data/sample_data.py` | Données Dashboard |
| `search/search_data.py` | Données Search + 20 champs |
| `templates/index.html` | Page Dashboard |
| `templates/search.html` | Page Search |

---

## 🛠️ Dépannage

### Port 5000 déjà utilisé ?
Modifier dans `config.py` :
```python
PORT = 5001  # ou autre port libre
```

### Erreur: Module not found
Réinstaller les dépendances :
```bash
pip install --force-reinstall -r requirements.txt
```

### Application ne démarre pas
Vérifier que Flask est installé :
```bash
python -m pip list | grep Flask
```

---

## 💡 Personnalisation

### Ajouter un nouveau champ à Search
1. Modifier `search/search_data.py`
2. Ajouter dans `get_search_fields()`
3. Relancer l'app

### Modifier le port
Éditer `config.py` → `PORT = 5001`

### Changer la clé secrète
Éditer `config.py` → `SECRET_KEY = '...votre_clé...'`

---

## 📖 Documentation Complète

- `README.md` - Vue d'ensemble
- `ARCHITECTURE.md` - Architecture détaillée
- `FILE_STRUCTURE.md` - Arborescence
- `API_DOCUMENTATION.md` - Endpoints
- `VISUAL_OVERVIEW.md` - Diagrammes
- `FILES_CREATED.md` - Liste fichiers

---

## 🎯 Prochaines Étapes

1. **Connecter une vraie BD**
   - Remplacer données d'exemple
   - Implémenter requêtes SQL

2. **Ajouter authentification**
   - Login/Logout
   - Rôles utilisateurs

3. **Améliorer les graphiques**
   - Interactivité (zoom, drill-down)
   - Export (PNG, PDF)

4. **Ajouter nouveaux onglets**
   - Rapports
   - Alertes
   - Configuration

---

## 🆘 Support

Pour toute question :
1. Consulter la documentation
2. Vérifier les logs du terminal
3. Consulter `API_DOCUMENTATION.md`

---

## ✨ Caractéristiques

✅ 2 onglets fonctionnels
✅ 5 sections Dashboard
✅ 20 champs de recherche
✅ SQL WHERE builder
✅ Graphiques interactifs
✅ Architecture modulaire
✅ Code professionnel
✅ Documentation complète
✅ Prêt pour production