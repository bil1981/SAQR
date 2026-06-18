# Création d'un Package .EXE pour SIEM Dashboard

## 📋 Résumé Rapide

Pour créer un installateur Windows (.exe) avec configuration interactive de la base de données:

```powershell
# Lancer le script de build
.\build_package.ps1 -BuildType full -OpenDist
```

---

## 🚀 Démarrage Rapide (3 étapes)

### 1. Préparer les Fichiers
```powershell
# Générer les fichiers de build
python build_installer.py
```

### 2. Installer PyInstaller
```powershell
pip install pyinstaller
```

### 3. Créer l'Exécutable
```powershell
# Option A: Rapide (200 MB)
pyinstaller --onedir --windowed --add-data "templates:templates" --collect-all flask --collect-all psycopg2 app_launcher.py

# Option B: Compact (120 MB)
pyinstaller --onefile --windowed --add-data "templates:templates" --collect-all flask --collect-all psycopg2 app_launcher.py
```

---

## 🎯 Fichiers Créés Automatiquement

| Fichier | Description |
|---------|-------------|
| `app_launcher.py` | Lanceur avec interface Tkinter de configuration |
| `setup_config.py` | Assistant de configuration BD |
| `installer.nsi` | Script NSIS pour l'installateur Windows |
| `BUILD_GUIDE.md` | Guide détaillé complet |
| `PACKAGE_GUIDE.md` | Guide de création du package |
| `build_package.ps1` | Script PowerShell d'automatisation |

---

## 📦 Résultats

Après la construction, vous aurez:

| Fichier | Taille | Usage |
|---------|--------|-------|
| `dist/SIEM-Dashboard.exe` | ~120 MB | Exécutable portable |
| `dist/SIEM-Dashboard/` | ~200 MB | Dossier avec dépendances |
| `dist/SIEM-Dashboard-installer.exe` | ~130 MB | Installateur complet |

---

## 🔧 Fonctionnalités

✅ **Configuration Interactive de la BD**
- Interface Tkinter simple
- Test de connexion PostgreSQL
- Sauvegarde automatique du `.env`

✅ **Pas de Dépendances Externes**
- Python embarqué
- Toutes les librairies incluses
- Fonctionne sur toute machine Windows

✅ **Installateur Professionnel**
- NSIS avec interface moderne
- Raccourcis Bureau et Menu Démarrage
- Désinstallation complète

✅ **Démarrage Automatique**
- Navigateur s'ouvre automatiquement
- Application prête à l'emploi

---

## 📝 Utilisation par l'Utilisateur Final

### Installation
1. Double-clique sur `SIEM-Dashboard-installer.exe`
2. Suit les instructions d'installation
3. Clique sur le raccourci créé

### Configuration (première fois)
1. Fenêtre de configuration apparaît
2. Saisit les paramètres PostgreSQL
3. Clique "Tester la connexion"
4. Clique "Démarrer l'application"

### Utilisation Normale (après)
- Clique sur le raccourci
- L'application démarre directement
- Navigateur ouvre le tableau de bord

---

## 🛠 Cas d'Usage Avancés

### Ajouter un Logo/Icône
```powershell
# Créer un fichier siem_icon.ico (256x256 pixels)
# Puis:
pyinstaller --onedir --icon=siem_icon.ico app_launcher.py
```

### Personnaliser l'Installateur
Éditer `installer.nsi`:
```nsis
Name "SIEM Dashboard v2.0"
OutFile "dist\SIEM-Dashboard-v2.0-installer.exe"
```

### Changer le Port d'Écoute
Éditer `config.py`:
```python
class Config:
    PORT = 8080  # Au lieu de 5000
```

---

## ⚠ Prérequis Utilisateur

Pour que l'application fonctionne chez l'utilisateur:
- **Windows 7 ou supérieur**
- **PostgreSQL** (doit être installé et accessible)
- **Connexion réseau** (pour PostgreSQL local)

---

## 🐛 Dépannage

### ❌ "ModuleNotFoundError: No module named 'psycopg2'"
```powershell
pip install psycopg2-binary
pyinstaller --collect-all psycopg2 app_launcher.py
```

### ❌ "ModuleNotFoundError: No module named 'main'"
**✅ CORRIGÉ** - Cette erreur était due à des problèmes de PYTHONPATH dans l'exécutable PyInstaller.
**Solutions appliquées** :
1. Ajout de `--paths=.` dans PyInstaller pour inclure le répertoire courant
2. Modification de `app_launcher.py` pour ajouter dynamiquement le répertoire du script au PYTHONPATH
3. Ajout des imports cachés : `--hidden-import=main`, `--hidden-import=config`, etc.

### ❌ "Template files not found"
Vérifier l'option `--add-data`:
```powershell
pyinstaller --add-data "templates:templates" --add-data "static:static" app_launcher.py
```

### ❌ "Cannot connect to database"
- Vérifier que PostgreSQL est en cours d'exécution
- Vérifier les paramètres saisis dans la config
- Test manuel: `psql -h localhost -U postgres`

### ❌ "Flask port already in use"
Fermer les instances existantes ou changer le port dans `config.py`

---

## 📊 Comparaison des Options

| Aspect | `--onedir` | `--onefile` | Avec NSIS |
|--------|-----------|-----------|----------|
| Taille | 200 MB | 120 MB | 130 MB |
| Vitesse démarrage | Rapide | Lent (décompression) | Rapide |
| Portable | Oui | Oui | Non (installe) |
| Installation | Manuel | Manuel | Automatique |
| **Recommandé pour** | Tests | Distribution | Production |

---

## 🔐 Sécurité

### Configuration BD
- Le `.env` est stocké localement dans le répertoire d'installation
- Les mots de passe ne sont pas encodés (ajouter du chiffrement si nécessaire)
- Lire: `BUILD_GUIDE.md` pour des améliorations

### Application
- Flask s'exécute en local (127.0.0.1:5000)
- Aucune exposition internet par défaut
- HTTPS non activé (ajouter si nécessaire)

---

## 📚 Documentation Complète

Pour plus de détails, lire:
- **PACKAGE_GUIDE.md** - Guide complet avec exemples
- **BUILD_GUIDE.md** - Guide technique détaillé
- **ARCHITECTURE.md** - Architecture de l'application
- **API_DOCUMENTATION.md** - Documentation API

---

## 🎓 Fichier de Démonstration

Utilisez ce script PowerShell pour tout automatiser:

```powershell
# Télécharger et exécuter (si PowerShell execution policy le permet)
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope CurrentUser
.\build_package.ps1 -BuildType full -Clean -OpenDist
```

---

## 🔄 Mise à Jour

Pour créer une nouvelle version (v2.0):

```powershell
# 1. Modifier le code source
# 2. Mettre à jour installer.nsi (version, fichiers, etc.)
# 3. Rebuilder:
.\build_package.ps1 -BuildType full -Clean

# 4. Nouvel installateur créé: dist/SIEM-Dashboard-installer.exe
```

---

## 📞 Support

Pour les problèmes:
1. Lire `PACKAGE_GUIDE.md` → Section "Dépannage"
2. Consulter les logs dans la console
3. Vérifier la configuration `.env` dans le dossier d'installation

---

## 📋 Checklist de Déploiement

- [ ] Tester l'exécutable PyInstaller
- [ ] Tester l'installateur complet
- [ ] Tester sur une machine sans Python
- [ ] Vérifier la config BD fonctionne
- [ ] Vérifier les raccourcis sont créés
- [ ] Documenter les prérequis (PostgreSQL)
- [ ] Créer un manuel utilisateur
- [ ] Tester la désinstallation

---

## 🎉 Prochaines Étapes

1. ✅ Exécuter: `.\build_package.ps1 -BuildType full`
2. ✅ Tester: `dist/SIEM-Dashboard-installer.exe`
3. ✅ Distribuer: Partager le `.exe` avec les utilisateurs
4. ✅ Documenter: Créer un guide d'installation pour les utilisateurs

Bon package! 🚀
