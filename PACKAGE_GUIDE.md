# Guide de Création du Package .EXE - SIEM Dashboard

## Vue d'Ensemble
Ce guide explique comment créer un package Windows (.exe) installable pour SIEM Dashboard avec configuration interactive de la base de données.

---

## Étape 1: Préparer les Fichiers de Build

### 1.1 Générer les fichiers de construction
```bash
cd c:\Python\SIEM\SAKAR
python build_installer.py
```

**Cela crée:**
- `app_launcher.py` - Lanceur avec interface de config
- `setup_config.py` - Assistant de configuration
- `installer.nsi` - Script NSIS (installateur)
- `BUILD_GUIDE.md` - Documentation détaillée

### 1.2 Installer les dépendances
```bash
pip install pyinstaller
```

---

## Étape 2: Créer l'Exécutable PyInstaller

### Option A: Package sans Installateur (Simple)
```bash
cd c:\Python\SIEM\SAKAR

pyinstaller --name "SIEM-Dashboard" --onedir --windowed --add-data "templates;templates"  --collect-all flask --collect-all psycopg2 app_launcher.py

**Résultat:** `C:/Python/SIEM/SAKAR/dist/SIEM-Dashboard/SIEM-Dashboard.exe`

### Option B: Exécutable Unique (Plus Petite)
```bash
pyinstaller --name "SIEM-Dashboard" ^
    --onefile ^
    --windowed ^
    --add-data "templates:templates" ^
    --add-data "static:static" ^
    --collect-all flask ^
    --collect-all psycopg2 ^
    app_launcher.py
```

**Résultat:** `dist/SIEM-Dashboard.exe` (~120MB)

---

## Étape 3: Créer l'Installateur NSIS (Optionnel mais Recommandé)

### 3.1 Installer NSIS
1. Télécharger: https://nsis.sourceforge.io/Download
2. Installer la version 3.x
3. Vérifier l'installation: `"C:\Program Files (x86)\NSIS\makensis.exe" /?`

### 3.2 Compiler l'installateur
```bash
cd c:\Python\SIEM\SAKAR

"C:\Program Files (x86)\NSIS\makensis.exe" installer.nsi
```

**Résultat:** `dist/SIEM-Dashboard-installer.exe` (~130MB)

---

## Étape 4: Tester le Package

### Test du .exe (sans installateur)
```bash
dist\SIEM-Dashboard\SIEM-Dashboard.exe
```

### Test de l'installateur
1. Double-cliquer sur `dist/SIEM-Dashboard-installer.exe`
2. Suivre les instructions d'installation
3. Cliquer sur le raccourci Bureau créé

---

## Architecture du Package Créé

```
SIEM-Dashboard-installer.exe (130 MB)
    ↓
Installe dans: C:\Program Files\SIEM-Dashboard\
    ├── SIEM-Dashboard.exe (lanceur)
    ├── main.py
    ├── config.py
    ├── requirements.txt
    ├── templates/
    │   └── search.html
    ├── search/
    │   ├── __init__.py
    │   ├── search_routes.py
    │   └── search_data.py
    ├── routes/
    │   └── ...
    ├── data/
    │   ├── database.py
    │   └── ...
    └── lib/ (dépendances Python)
```

---

## Flux d'Utilisation Final

### 1️⃣ Installation par l'Utilisateur
```
Utilisateur télécharge: SIEM-Dashboard-installer.exe
    ↓
Double-clique sur l'installateur
    ↓
Installation dans C:\Program Files\SIEM-Dashboard
    ↓
Raccourci créé sur le Bureau
```

### 2️⃣ Première Exécution
```
Clique sur le raccourci
    ↓
Fenêtre Tkinter: "Configuration Base de Données"
    ↓
Saisit: host, port, DB, user, password
    ↓
Test de connexion
    ↓
Sauvegarde dans C:\Program Files\SIEM-Dashboard\.env
    ↓
Application Flask démarre
    ↓
Navigateur ouvre http://localhost:5000
```

### 3️⃣ Utilisations Suivantes
```
Clique sur le raccourci
    ↓
.env est lu (config déjà sauvegardée)
    ↓
Application démarre directement
    ↓
Navigateur ouvre SIEM Dashboard
```

---

## Personnalisation

### Ajouter un Logo/Icône
```bash
# Créer un icône (16x16, 32x32, 48x48, 256x256)
# Nommer: siem_icon.ico

pyinstaller ... --icon=siem_icon.ico app_launcher.py
```

### Changer le Nom/Texte de l'Installateur
Éditer `installer.nsi`:
```nsis
Name "SIEM Dashboard v1.0"
OutFile "dist\SIEM-Dashboard-v1.0-installer.exe"
```

### Configurer le Port d'Écoute
Éditer `config.py`:
```python
class Config:
    PORT = 5000  # Changer ici
    HOST = '127.0.0.1'
```

---

## Dépannage Courant

### ❌ Erreur: "No module named 'psycopg2'"
**Solution:**
```bash
pip install psycopg2-binary
pyinstaller --collect-all psycopg2 ...
```

### ❌ Erreur: "Template files not found"
**Solution:**
Vérifier les données sont copiées:
```bash
pyinstaller --add-data "templates:templates" \
            --add-data "static:static" ...
```

### ❌ Erreur: "Cannot connect to database"
**Solution:**
1. Vérifier que PostgreSQL est accessible
2. Vérifier les paramètres dans la config
3. Tester: `psql -h localhost -U postgres`

### ❌ L'application démarre mais le navigateur ne s'ouvre pas
**Solution:**
Accédez manuellement à `http://localhost:5000`

---

## Optimisations de Taille

| Configuration | Taille |
|---|---|
| `--onedir` | ~200 MB |
| `--onefile` | ~120 MB |
| `--onefile` + UPX | ~80 MB |
| Installateur NSIS | ~130 MB |

Pour compresser davantage:
```bash
# Installer UPX (Ultimate Packer for eXecutables)
pip install upx
pyinstaller --upx-dir=<chemin_upx> --onefile ...
```

---

## Distribution

### Option 1: Fichier Unique
Distribuer directement: `SIEM-Dashboard-installer.exe`

### Option 2: Cloud
- Upload sur GitHub Releases
- Upload sur un serveur web
- Créer un lien de téléchargement

### Option 3: Avec Script de Déploiement
```bash
# deploy.ps1
$url = "https://example.com/SIEM-Dashboard-installer.exe"
$output = "$env:USERPROFILE\Downloads\SIEM-Dashboard-installer.exe"
Invoke-WebRequest -Uri $url -OutFile $output
& $output
```

---

## Mise à Jour Ultérieures

Pour créer v2.0:
1. Modifier le code source
2. Rebuilder: `pyinstaller ... app_launcher.py`
3. Recompiler l'installateur: `makensis installer.nsi`
4. Renommer: `SIEM-Dashboard-v2.0-installer.exe`

---

## Checklist de Déploiement

- [ ] Tester l'exécutable localement
- [ ] Tester l'installateur complet
- [ ] Tester la configuration BD
- [ ] Vérifier les raccourcis créés
- [ ] Tester sur une machine clean (pas de Python)
- [ ] Vérifier l'accès internet n'est pas requis
- [ ] Documenter les prérequis (PostgreSQL)
- [ ] Créer un manuel utilisateur

---

## Commandes Rapides

```bash
# Tout en un (recommandé)
cd c:\Python\SIEM\SAKAR && ^
python build_installer.py && ^
pip install pyinstaller && ^
pyinstaller --onedir --windowed --add-data "templates:templates" --collect-all flask --collect-all psycopg2 app_launcher.py && ^
"C:\Program Files (x86)\NSIS\makensis.exe" installer.nsi

# Nettoyer les anciens builds
rmdir /s /q build dist __pycache__
del *.spec
```

---

## Support

Pour plus d'informations:
- [PyInstaller Documentation](https://pyinstaller.readthedocs.io/)
- [NSIS Documentation](https://nsis.sourceforge.io/Docs/)
- Fichiers du projet: `BUILD_GUIDE.md`, `ARCHITECTURE.md`
