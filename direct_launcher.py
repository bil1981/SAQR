"""
Lanceur direct SIEM Dashboard - utilise un fichier de configuration JSON.
"""

import sys
import os
import json
import webbrowser
import time
from pathlib import Path
from threading import Thread

def get_app_dir():
    """Retourne le dossier racine de l'application ou de l'exécutable."""
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

def load_config():
    """Charge la configuration depuis db_config.json."""
    app_dir = get_app_dir()
    config_file = app_dir / "db_config.json"

    if not config_file.exists():
        print(f"Erreur: Fichier de configuration '{config_file}' introuvable.")
        print("Créez un fichier db_config.json avec les paramètres de base de données.")
        sys.exit(1)

    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config
    except Exception as e:
        print(f"Erreur lors de la lecture du fichier de configuration: {e}")
        sys.exit(1)

def create_env_file(config):
    """Crée un fichier .env temporaire avec les paramètres BD."""
    app_dir = get_app_dir()
    env_file = app_dir / ".env"

    db_config = config.get('database', {})

    with open(env_file, 'w', encoding='utf-8') as f:
        f.write("# Configuration SIEM Dashboard (généré automatiquement)\n")
        f.write("FLASK_ENV=production\n")
        f.write("FLASK_DEBUG=0\n\n")
        f.write("# PostgreSQL\n")
        f.write(f"DB_HOST={db_config.get('host', 'localhost')}\n")
        f.write(f"DB_PORT={db_config.get('port', '5432')}\n")
        f.write(f"DB_NAME={db_config.get('name', 'db_poc_sakar')}\n")
        f.write(f"DB_USER={db_config.get('user', 'postgres')}\n")
        f.write(f"DB_PASSWORD={db_config.get('password', '')}\n")
        f.write(f"DB_SCHEMA={db_config.get('schema', 'public')}\n")
        f.write(f"DB_TABLE={db_config.get('table', 'p_c_data_all')}\n")

def launch_flask_app(config):
    """Lance l'application Flask."""
    try:
        # Créer le fichier .env
        create_env_file(config)

        # Changer vers le répertoire parent de l'app (où se trouve main.py)
        app_root = get_app_dir()
        # Si on est dans un .exe PyInstaller, le répertoire est celui de l'exe
        # Sinon on remonte d'un niveau
        if not (app_root.parent / "main.py").exists():
            os.chdir(app_root)
        else:
            os.chdir(app_root.parent)

        # Ajouter le répertoire d'extraction PyInstaller au chemin d'import
        if getattr(sys, 'frozen', False):
            sys.path.insert(0, str(get_app_dir()))

        # Importer et lancer l'app Flask
        from main import app

        flask_config = config.get('flask', {})
        host = flask_config.get('host', '127.0.0.1')
        port = flask_config.get('port', 5000)
        debug = flask_config.get('debug', False)

        print(f"Démarrage de SIEM Dashboard sur http://{host}:{port}")

        # Ouvrir le navigateur automatiquement si configuré
        if flask_config.get('auto_open_browser', True):
            def open_browser():
                time.sleep(2)  # Attendre que Flask démarre
                webbrowser.open(f'http://{host}:{port}')
            browser_thread = Thread(target=open_browser, daemon=True)
            browser_thread.start()

        # Lancer Flask
        app.run(host=host, port=port, debug=debug, use_reloader=False)

    except Exception as e:
        print(f"Erreur au démarrage de l'application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

def main():
    """Fonction principale."""
    print("SIEM Dashboard - Démarrage direct avec configuration JSON")

    # Charger la configuration
    config = load_config()
    print("Configuration chargée depuis db_config.json")

    # Lancer l'application Flask
    launch_flask_app(config)

if __name__ == "__main__":
    main()