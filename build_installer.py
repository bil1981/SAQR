"""
Script de construction d'installateur pour SIEM Dashboard.
Crée un .exe avec configuration interactive de la base de données.
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path

def create_config_wizard():
    """
    Crée un script de configuration interactif pour la BD.
    """
    config_wizard_code = '''
"""
Assistant de configuration de la base de données pour SIEM Dashboard.
"""

import os
import json
from pathlib import Path

def config_database():
    """Configuration interactive de la base de données PostgreSQL."""
    
    print("=" * 60)
    print("SIEM Dashboard - Configuration Base de Données")
    print("=" * 60)
    
    # Récupérer le répertoire d'installation
    app_dir = Path(__file__).parent
    env_file = app_dir / ".env"
    
    # Valeurs par défaut
    db_config = {
        "DB_HOST": "localhost",
        "DB_PORT": "5432",
        "DB_NAME": "db_poc_sakar",
        "DB_USER": "postgres",
        "DB_PASSWORD": ""
    }
    
    # Charger config existante si elle existe
    if env_file.exists():
        try:
            with open(env_file, 'r') as f:
                for line in f:
                    if '=' in line:
                        key, value = line.strip().split('=', 1)
                        if key.startswith("DB_"):
                            db_config[key] = value
        except:
            pass
    
    # Saisie interactive
    print("\\nEntrez les paramètres de connexion à PostgreSQL:")
    print("(Appuyez sur Entrée pour garder la valeur par défaut)")
    
    for key in db_config.keys():
        prompt = f"{key} [{db_config[key]}]: "
        value = input(prompt).strip()
        if value:
            db_config[key] = value
    
    # Validation
    print("\\nTest de connexion...")
    if test_connection(db_config):
        print("✓ Connexion réussie!")
        
        # Sauvegarder la configuration
        save_env_config(env_file, db_config)
        print(f"✓ Configuration sauvegardée dans {env_file}")
        return True
    else:
        print("✗ Erreur de connexion. Vérifiez vos paramètres.")
        return False

def test_connection(db_config):
    """Teste la connexion à PostgreSQL."""
    try:
        import psycopg2
        conn = psycopg2.connect(
            host=db_config["DB_HOST"],
            port=db_config["DB_PORT"],
            dbname=db_config["DB_NAME"],
            user=db_config["DB_USER"],
            password=db_config["DB_PASSWORD"]
        )
        conn.close()
        return True
    except Exception as e:
        print(f"Erreur: {e}")
        return False

def save_env_config(env_file, db_config):
    """Sauvegarde la configuration dans un fichier .env."""
    with open(env_file, 'w') as f:
        f.write("# Configuration SIEM Dashboard\\n")
        f.write("FLASK_ENV=production\\n")
        f.write("FLASK_DEBUG=0\\n\\n")
        f.write("# PostgreSQL\\n")
        for key, value in db_config.items():
            f.write(f"{key}={value}\\n")

if __name__ == "__main__":
    success = config_database()
    if not success:
        exit(1)
'''
    return config_wizard_code

def create_build_script():
    """
    Crée un script d'installation avec PyInstaller et NSIS.
    """
    build_script = '''#!/bin/bash
# Script de construction du package installateur SIEM Dashboard

echo "=== Construction du package SIEM Dashboard ==="

# 1. Mettre à jour les dépendances
echo "Étape 1: Installation des dépendances..."
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
pip install pyinstaller

# 2. Créer l'exécutable avec PyInstaller
echo "Étape 2: Création de l'exécutable..."
pyinstaller --name "SIEM-Dashboard" ^
    --onedir ^
    --windowed ^
    --add-data "templates:templates" ^
    --add-data "static:static" ^
    --icon=siem_icon.ico ^
    --collect-all flask ^
    --collect-all psycopg2 ^
    app_launcher.py

# 3. Copier le fichier de configuration
echo "Étape 3: Configuration du répertoire de distribution..."
mkdir -p dist\\SIEM-Dashboard\\config
cp config.py dist\\SIEM-Dashboard\\
cp requirements.txt dist\\SIEM-Dashboard\\
cp setup_config.py dist\\SIEM-Dashboard\\

# 4. Créer l'installateur NSIS (si nsis.exe est disponible)
if command -v "C:\\Program Files (x86)\\NSIS\\makensis.exe" &> /dev/null; then
    echo "Étape 4: Création de l'installateur NSIS..."
    "C:\\Program Files (x86)\\NSIS\\makensis.exe" installer.nsi
    echo "✓ Installateur créé: dist\\SIEM-Dashboard-installer.exe"
else
    echo "⚠ NSIS non trouvé. Installez NSIS pour créer l'installateur."
fi

echo "=== Construction terminée ==="
'''
    return build_script

def create_launcher():
    """Crée un lanceur d'application avec GUI de configuration."""
    launcher_code = '''"""
Lanceur d'application SIEM Dashboard avec configuration BD intégrée.
"""

import sys
import os
import subprocess
from pathlib import Path
from threading import Thread

# Importer tkinter pour l'interface
try:
    import tkinter as tk
    from tkinter import messagebox, simpledialog
except ImportError:
    print("Erreur: tkinter non disponible")
    sys.exit(1)

class SIEMConfigApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SIEM Dashboard - Configuration")
        self.root.geometry("600x400")
        
        # Vérifier la configuration
        self.check_config()
    
    def check_config(self):
        """Vérifie si la configuration BD existe."""
        app_dir = Path(__file__).parent
        env_file = app_dir / ".env"
        
        if not env_file.exists():
            self.show_config_wizard()
        else:
            self.show_main_menu()
    
    def show_config_wizard(self):
        """Affiche l'assistant de configuration."""
        # Nettoyer la fenêtre
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Titre
        title = tk.Label(self.root, text="Configuration Base de Données", 
                        font=("Arial", 16, "bold"))
        title.pack(pady=20)
        
        # Frame pour les entrées
        frame = tk.Frame(self.root)
        frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        self.config_entries = {}
        defaults = {
            "DB_HOST": "localhost",
            "DB_PORT": "5432",
            "DB_NAME": "db_poc_sakar",
            "DB_USER": "postgres",
            "DB_PASSWORD": ""
        }
        
        for key, default in defaults.items():
            label = tk.Label(frame, text=f"{key}:")
            label.pack(anchor=tk.W, pady=5)
            
            entry = tk.Entry(frame, width=50)
            entry.insert(0, default)
            entry.pack(anchor=tk.W, pady=5)
            
            if key == "DB_PASSWORD":
                entry.config(show="*")
            
            self.config_entries[key] = entry
        
        # Boutons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Tester la connexion", 
                 command=self.test_db_connection,
                 bg="#28a745", fg="white", width=20).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Démarrer l'application", 
                 command=self.save_and_launch,
                 bg="#0d6efd", fg="white", width=20).pack(side=tk.LEFT, padx=5)
    
    def test_db_connection(self):
        """Teste la connexion à PostgreSQL."""
        try:
            import psycopg2
            
            config = {k: v.get() for k, v in self.config_entries.items()}
            conn = psycopg2.connect(
                host=config["DB_HOST"],
                port=config["DB_PORT"],
                dbname=config["DB_NAME"],
                user=config["DB_USER"],
                password=config["DB_PASSWORD"]
            )
            conn.close()
            messagebox.showinfo("Succès", "✓ Connexion à la base de données réussie!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur de connexion:\\n{str(e)}")
    
    def save_and_launch(self):
        """Sauvegarde la config et lance l'application."""
        app_dir = Path(__file__).parent
        env_file = app_dir / ".env"
        
        # Sauvegarder le .env
        with open(env_file, 'w') as f:
            f.write("# Configuration SIEM Dashboard\\n")
            f.write("FLASK_ENV=production\\n")
            f.write("FLASK_DEBUG=0\\n\\n")
            f.write("# PostgreSQL\\n")
            
            for key, entry in self.config_entries.items():
                f.write(f"{key}={entry.get()}\\n")
        
        messagebox.showinfo("Configuration", "Configuration sauvegardée!")
        
        # Lancer l'application
        self.launch_app()
    
    def show_main_menu(self):
        """Affiche le menu principal."""
        for widget in self.root.winfo_children():
            widget.destroy()
        
        title = tk.Label(self.root, text="SIEM Dashboard", 
                        font=("Arial", 20, "bold"))
        title.pack(pady=30)
        
        info = tk.Label(self.root, text="Configuration trouvée. Démarrage en cours...",
                       font=("Arial", 12))
        info.pack(pady=20)
        
        # Lancer l'application
        self.root.after(1000, self.launch_app)
    
    def launch_app(self):
        """Lance l'application Flask."""
        try:
            # Importer et lancer l'app Flask
            from main import app
            
            # Ouvrir le navigateur
            import webbrowser
            import time
            
            def run_flask():
                app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
            
            # Lancer Flask en thread
            flask_thread = Thread(target=run_flask, daemon=True)
            flask_thread.start()
            
            # Attendre le démarrage et ouvrir le navigateur
            time.sleep(2)
            webbrowser.open('http://localhost:5000')
            
            # Afficher un message
            messagebox.showinfo("SIEM Dashboard", 
                              "Application démarrée!\\nLe navigateur va s'ouvrir automatiquement.")
            
            # Garder la fenêtre ouverte
            self.root.mainloop()
        
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur au démarrage:\\n{str(e)}")
            sys.exit(1)

if __name__ == "__main__":
    root = tk.Tk()
    app = SIEMConfigApp(root)
    root.mainloop()
'''
    return launcher_code

def create_nsis_installer():
    """Crée le script NSIS pour l'installateur."""
    nsis_script = '''; NSIS Installer Script for SIEM Dashboard
; Installation sous Windows avec configuration BD

!include "MUI2.nsh"
!include "x64.nsh"

; Nom et version
Name "SIEM Dashboard"
OutFile "dist\\SIEM-Dashboard-installer.exe"
InstallDir "$PROGRAMFILES\\SIEM-Dashboard"

; Interface
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "French"

; Section installation
Section "SIEM Dashboard"
    SetOutPath "$INSTDIR"
    
    ; Copier les fichiers
    File /r "dist\\SIEM-Dashboard\\*"
    
    ; Créer les raccourcis
    CreateDirectory "$SMPROGRAMS\\SIEM-Dashboard"
    CreateShortCut "$SMPROGRAMS\\SIEM-Dashboard\\SIEM Dashboard.lnk" "$INSTDIR\\SIEM-Dashboard.exe"
    CreateShortCut "$DESKTOP\\SIEM Dashboard.lnk" "$INSTDIR\\SIEM-Dashboard.exe"
    
    ; Créer l'entrée du panneau de contrôle pour la désinstallation
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SIEM-Dashboard" ^
        "DisplayName" "SIEM Dashboard"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SIEM-Dashboard" ^
        "UninstallString" "$INSTDIR\\Uninstall.exe"
    
    ; Créer le script de désinstallation
    WriteUninstaller "$INSTDIR\\Uninstall.exe"
SectionEnd

; Section désinstallation
Section "Uninstall"
    RMDir /r "$INSTDIR"
    RMDir /r "$SMPROGRAMS\\SIEM-Dashboard"
    Delete "$DESKTOP\\SIEM Dashboard.lnk"
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\SIEM-Dashboard"
SectionEnd
'''
    return nsis_script

def main():
    """Fonction principale de construction."""
    project_dir = Path(__file__).parent
    
    print("=" * 70)
    print("Construction du package SIEM Dashboard")
    print("=" * 70)
    
    # 1. Créer setup_config.py
    print("\n[1/4] Création du script de configuration...")
    setup_config_path = project_dir / "setup_config.py"
    setup_config_path.write_text(create_config_wizard(), encoding='utf-8')
    print(f"✓ Créé: {setup_config_path}")
    
    # 2. Créer app_launcher.py
    print("\n[2/4] Création du lanceur d'application...")
    launcher_path = project_dir / "app_launcher.py"
    launcher_path.write_text(create_launcher(), encoding='utf-8')
    print(f"✓ Créé: {launcher_path}")
    
    # 3. Créer installer.nsi
    print("\n[3/4] Création du script NSIS...")
    nsis_path = project_dir / "installer.nsi"
    nsis_path.write_text(create_nsis_installer(), encoding='utf-8')
    print(f"✓ Créé: {nsis_path}")
    
    # 4. Créer build_guide.md
    print("\n[4/4] Création du guide de construction...")
    guide_path = project_dir / "BUILD_GUIDE.md"
    guide_path.write_text(create_build_guide(), encoding='utf-8')
    print(f"✓ Créé: {guide_path}")
    
    print("\n" + "=" * 70)
    print("Construction préparée! Lire BUILD_GUIDE.md pour les étapes suivantes.")
    print("=" * 70)

def create_build_guide():
    """Crée un guide détaillé pour la construction."""
    guide = '''# Guide de Construction - SIEM Dashboard Package .EXE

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
# Lancer directement: dist\\SIEM-Dashboard\\SIEM-Dashboard.exe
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
"C:\\Program Files (x86)\\NSIS\\makensis.exe" installer.nsi

# 3. L'installateur sera créé dans 'dist'
# Fichier: dist\\SIEM-Dashboard-installer.exe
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
- NSIS installe l'application dans `C:\\Program Files\\SIEM-Dashboard`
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

1. Installer l'application dans `C:\\Program Files`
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
'''
    return guide

if __name__ == "__main__":
    main()
