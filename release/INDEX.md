# 📦 SIEM Dashboard Package - Index Complet

## 🚀 Démarrer Ici

**Pour les utilisateurs finaux:**
1. Lire: [PACKAGE_COMPLETE_README.md](PACKAGE_COMPLETE_README.md) - Vue d'ensemble du package
2. Lancer: `SIEM-Dashboard.exe`
3. Activer la licence (clé reçue)
4. Configurer PostgreSQL

**Pour les administrateurs:**
1. Lire: [ADMIN_GUIDE_LICENSE.md](ADMIN_GUIDE_LICENSE.md) - Gestion des licences
2. Lancer: `python generate_licenses.py` - Générer des clés
3. Distribuer les clés aux clients
4. Gérer les renouvellements

---

## 📄 Documentation

### 📋 Fichiers de Configuration

| Fichier | Description | À Modifier Par |
|---------|-------------|-----------------|
| `.env` | Configuration PostgreSQL | Utilisateur (auto-généré) |
| `.env.example` | Template de configuration | Administrateur |
| `.license` | Clé de licence | Système (auto-généré) |
| `db_config.json` | Config supplémentaire | Utilisateur |

### 📚 Guides Utilisateur

| Document | Audience | Contenu |
|----------|----------|---------|
| **PACKAGE_COMPLETE_README.md** | Tous | Vue d'ensemble du package + démarrage rapide |
| **QUICKSTART_PACKAGE.md** | Développeurs | Guide de création du package |
| **README_PACKAGE.md** | Utilisateurs | Guide détaillé + dépannage |
| **README.txt** | Tous | Instructions de base |

### 🔐 Guides de Licence

| Document | Audience | Contenu |
|----------|----------|---------|
| **LICENSE_MANAGEMENT.md** | Développeurs | Système de licence technique |
| **ADMIN_GUIDE_LICENSE.md** | Administrateurs | Génération + gestion de clés |

### 🔧 Guides Technique

| Document | Audience | Contenu |
|----------|----------|---------|
| **PACKAGE_GUIDE.md** | Développeurs | Architecture du package |
| **BUILD_GUIDE.md** | Développeurs | Guide de construction |
| **PACKAGE_FINAL_CHECKLIST.md** | QA | Validation du package |

---

## 🛠️ Outils Inclus

### Exécutables

| Outil | Utilisation | Qui |
|-------|------------|-----|
| **SIEM-Dashboard.exe** | Lancer l'application | Tous |
| **SIEM-Dashboard-Direct.exe** | Alternative | Utilisateurs |

### Scripts Python

| Script | Utilisation | Qui |
|--------|-------------|-----|
| **generate_licenses.py** | Générer des clés | Administrateurs |
| **license_manager.py** | Gestion de licence (module) | Développeurs |
| **test_license_system.py** | Tester le système | QA/Développeurs |
| **test_executable.ps1** | Tester l'exécutable | QA |

---

## 🔐 Flux d'Utilisation

### 1️⃣ Première Installation (Administrateur)

```
① Générer les clés
   python generate_licenses.py

② Sauvegarder les clés
   Option 3 du générateur

③ Distribuer aux clients
   Envoyer .license ou clé
```

### 2️⃣ Premier Lancement (Utilisateur)

```
① Double-cliquer SIEM-Dashboard.exe

② Écran d'activation
   Entrer la clé reçue

③ Configuration BDD
   Saisir les paramètres PostgreSQL

④ Utilisation
   Dashboard accessible à http://localhost:5000
```

### 3️⃣ Utilisations Suivantes (Utilisateur)

```
① Double-cliquer SIEM-Dashboard.exe

② Licence automatiquement reconnue

③ Application démarre directement

④ Utilisation normale
```

---

## 📊 Contenu du Package

### Fichiers Obligatoires
- ✅ `SIEM-Dashboard.exe` - Application principale
- ✅ `license_manager.py` - Module de licence
- ✅ `LICENSE_MANAGEMENT.md` - Documentation licence

### Fichiers Recommandés
- ✅ `.env` - Configuration sauvegardée
- ✅ `PACKAGE_COMPLETE_README.md` - Guide utilisateur
- ✅ `generate_licenses.py` - Outil d'administration

### Fichiers Optionnels
- ✅ Tests et autres documentations
- ✅ Fichiers de configuration exemple

---

## 🚀 Démarrage Rapide par Rôle

### 👤 Utilisateur Final

```powershell
# 1. Lancer
SIEM-Dashboard.exe

# 2. Entrer la clé de licence
(saisir: XXXX-XXXX-XXXX-XXXX)

# 3. Configurer la BDD
(saisir: host, port, user, password)

# 4. Utiliser
Navigateur → http://localhost:5000
```

### 👨‍💼 Administrateur

```powershell
# 1. Générer les clés
python generate_licenses.py

# 2. Sauvegarder
(choisir option 3)

# 3. Distribuer aux clients
(envoyer .license ou clé)

# 4. Gérer les renouvellements
(générer nouvelles clés avant expiration)
```

### 👨‍💻 Développeur

```powershell
# 1. Lire la documentation
LICENSE_MANAGEMENT.md

# 2. Étudier les sources
license_manager.py
generate_licenses.py

# 3. Tester le système
python test_license_system.py

# 4. Personnaliser si nécessaire
(modifier les modules)
```

---

## 📈 Version & Historique

### Version Actuelle: 1.0 (3 mai 2026)

**Nouvelles Fonctionnalités:**
- ✅ Système de gestion de licence locale
- ✅ Génération de clés sécurisée
- ✅ Activation par interface graphique
- ✅ Stockage persistent de la licence
- ✅ Outils d'administration complets
- ✅ Documentation technique complète

**Corrections:**
- ✅ Erreur "No module named main"
- ✅ Imports cachés pour PyInstaller
- ✅ Gestion PYTHONPATH corrigée

---

## ❓ Questions Fréquentes

### Q: Comment obtenir une clé de licence?
**R:** Contactez votre administrateur. Voir **ADMIN_GUIDE_LICENSE.md** pour générer.

### Q: La licence a expiré, que faire?
**R:** Contactez votre administrateur pour renouvellement. Voir **LICENSE_MANAGEMENT.md**.

### Q: Où est stockée la licence?
**R:** Dans le fichier `.license` au même emplacement que l'exécutable.

### Q: Peut-on installer sur plusieurs machines?
**R:** Oui, une clé par machine. Générez autant de clés que de clients.

### Q: Comment changer la configuration BDD?
**R:** Éditer le fichier `.env` ou supprimer et relancer pour reconfigurer.

---

## 📞 Support

### Problèmes Utilisateur
→ Voir: **PACKAGE_COMPLETE_README.md** (section Dépannage)

### Problèmes de Licence
→ Voir: **LICENSE_MANAGEMENT.md** (section Dépannage)

### Gestion des Licences
→ Voir: **ADMIN_GUIDE_LICENSE.md** (section Dépannage)

### Problèmes Techniques
→ Voir: **PACKAGE_GUIDE.md** (section Dépannage)

---

## 📋 Checklist de Lancement

### Administrateur
- [ ] Lire ADMIN_GUIDE_LICENSE.md
- [ ] Générer les premières clés
- [ ] Tester avec test_license_system.py
- [ ] Documenter le processus
- [ ] Former l'équipe support

### Utilisateur
- [ ] Recevoir la clé de licence
- [ ] Lancer SIEM-Dashboard.exe
- [ ] Activer la licence
- [ ] Configurer PostgreSQL
- [ ] Accéder au dashboard

### Développeur
- [ ] Lire LICENSE_MANAGEMENT.md
- [ ] Étudier les sources
- [ ] Tester le système
- [ ] Documenter les modifications
- [ ] Livrer la version finale

---

## 🎯 Résumé

| Aspect | Statut | Fichier |
|--------|--------|---------|
| **Application** | ✅ Fonctionnelle | SIEM-Dashboard.exe |
| **Licence** | ✅ Opérationnelle | license_manager.py |
| **Documentation** | ✅ Complète | Voir ci-dessus |
| **Tests** | ✅ Passés | test_license_system.py |
| **Production** | ✅ Prêt | Tous les fichiers |

---

**Package SIEM Dashboard v1.0 - Prêt pour Production! 🚀**

Pour commencer, ouvrez:
- **Utilisateurs** → `PACKAGE_COMPLETE_README.md`
- **Administrateurs** → `ADMIN_GUIDE_LICENSE.md`
- **Développeurs** → `LICENSE_MANAGEMENT.md`