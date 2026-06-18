# Guide de Construction - SIEM Dashboard Package .EXE

## Prérequis
- Python 3.8+ (déjà installé)
- Windows 7 ou supérieur
- PostgreSQL (pour les utilisateurs)
- NSIS (optionnel, pour installer d'autres logiciels)

## Étapes de Construction

### Option 1: Avec PyInstaller Uniquement

```bash
# 1. Installer les dépendances de build
pip install pyinstaller

# 2. Construire l'exécutable
pyinstaller --name "SIEM-Dashboard" ^
    --onedir ^
    --windowed ^
    --add-data "templates:templates" ^
    --add-data "static:static" ^
    --collect-all flask ^
    --collect-all psycopg2 ^
    app_launcher.py

# 3. Le résultat sera dans le dossier 'dist'
# Lancer directement: dist\SIEM-Dashboard\SIEM-Dashboard.exe
```

### Option 2: Avec Installateur NSIS (Recommandé)

#### Installer NSIS
1. Télécharger depuis https://nsis.sourceforge.io/
2. Installer NSIS (version 3.0+)
3. Ajouter au PATH

#### Construire
```bash
# 1. Créer d'abord le dossier PyInstaller (voir Option 1)
pyinstaller --name "SIEM-Dashboard" ^
    --onedir ^
    --windowed ^
    --add-data "templates:templates" ^
    --add-data "static:static" ^
    --collect-all flask ^
    --collect-all psycopg2 ^
    app_launcher.py

# 2. Compiler le script NSIS
"C:\Program Files (x86)\NSIS\makensis.exe" installer.nsi

# 3. L'installateur sera créé dans 'dist'
# Fichier: dist\SIEM-Dashboard-installer.exe
```

## Architecture du Package

```
SIEM-Dashboard-installer.exe
├─ SIEM-Dashboard.exe (lanceur avec config)
├─ main.py (application)
├─ templates/ (fichiers HTML)
├─ search/ (module recherche)
├─ routes/ (routes Flask)
├─ data/ (accès base données)
└─ requirements.txt
```

## Flux d'Utilisation

### 1. Installation
- L'utilisateur lance l'installateur
- NSIS installe l'application dans `C:\Program Files\SIEM-Dashboard`
- Crée les raccourcis Bureau et Menu Démarrage

### 2. Première Exécution
- L'utilisateur clique sur le raccourci
- `app_launcher.py` se lance (interface Tkinter)
- L'assistant de configuration BD s'affiche
- L'utilisateur saisit les paramètres PostgreSQL
- Test de connexion
- Sauvegarde du `.env` local

### 3. Fonctionnement Normal
- Application Flask démarre automatiquement
- Navigateur s'ouvre sur `http://localhost:5000`
- Tableau de bord SIEM accessible

## Configuration Base de Données

Les paramètres sont sauvegardés dans le fichier `.env` du répertoire d'installation:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=db_poc_sakar
DB_USER=postgres
DB_PASSWORD=motdepasse
```

## Fichiers Créés Automatiquement

- `app_launcher.py` - Lanceur avec interface
- `setup_config.py` - Assistant de configuration
- `installer.nsi` - Script NSIS
- `BUILD_GUIDE.md` - Ce fichier

## Dépannage

### Erreur: "psycopg2 not found"
```bash
pip install psycopg2-binary
pyinstaller ... --collect-all psycopg2
```

### Erreur: "Templates not found"
Vérifier que les fichiers sont copiés:
```bash
pyinstaller ... --add-data "templates:templates"
```

### Erreur de connexion BD
- Vérifier que PostgreSQL est installé
- Vérifier les droits d'accès utilisateur
- Vérifier le hostname/port dans la config

## Optimisations pour Production

### 1. Réduire la taille du .exe
```bash
pyinstaller --onefile --windowed app_launcher.py
# Réduit de ~200MB à ~100MB
```

### 2. Ajouter un splash screen
```bash
pyinstaller --onefile --splash splash.png app_launcher.py
```

### 3. Signer le certificat (optionnel)
```bash
signtool sign /f certificate.pfx /p password installer.exe
```

## Support Multi-Utilisateurs

Pour permettre à plusieurs utilisateurs de lancer l'application:

1. Installer l'application dans `C:\Program Files`
2. Les configs `.env` peuvent être par-utilisateur dans `%APPDATA%`
3. Modifier `app_launcher.py` pour lire depuis `%APPDATA%`

```python
config_dir = Path.home() / "AppData" / "Local" / "SIEM-Dashboard"
env_file = config_dir / ".env"
```

## Mise à Jour de l'Application

Pour créer une version 2.0:
1. Modifier le fichier `installer.nsi` (OutFile)
2. Mettre à jour les versions dans le code
3. Reconstruire l'installateur

## Contacts & Support

Pour des questions ou des améliorations, consultez:
- Documentation: FILE_STRUCTURE.md
- Architecture: ARCHITECTURE.md
- API: API_DOCUMENTATION.md
