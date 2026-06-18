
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
    print("\nEntrez les paramètres de connexion à PostgreSQL:")
    print("(Appuyez sur Entrée pour garder la valeur par défaut)")
    
    for key in db_config.keys():
        prompt = f"{key} [{db_config[key]}]: "
        value = input(prompt).strip()
        if value:
            db_config[key] = value
    
    # Validation
    print("\nTest de connexion...")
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
        f.write("# Configuration SIEM Dashboard\n")
        f.write("FLASK_ENV=production\n")
        f.write("FLASK_DEBUG=0\n\n")
        f.write("# PostgreSQL\n")
        for key, value in db_config.items():
            f.write(f"{key}={value}\n")

if __name__ == "__main__":
    success = config_database()
    if not success:
        exit(1)
