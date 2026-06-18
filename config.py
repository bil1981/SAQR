"""
Configuration de l'application SIEM Dashboard.
Ce module contient tous les paramètres de configuration.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Charger les variables d'environnement depuis le .env du module
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

class Config:
    """Configuration de base"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = True

    # Configuration Flask
    FLASK_APP = 'main.py'
    FLASK_ENV = 'development'

    # Configuration serveur
    HOST = '0.0.0.0'
    PORT = 5000

    # Configuration dashboard
    DASHBOARD_TITLE = 'SIEM Dashboard - Page d\'Accueil'
    UPDATE_INTERVAL_SECONDS = 60  # Interval de mise à jour du timestamp

    # Configuration base de données PostgreSQL
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'
    DB_PORT = os.environ.get('DB_PORT') or '5432'
    DB_NAME = os.environ.get('DB_NAME') or 'db_poc_sakar'
    DB_USER = os.environ.get('DB_USER') or 'postgres'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'sakar'
    DB_SCHEMA = os.environ.get('DB_SCHEMA') or 'public'
    DB_TABLE = os.environ.get('DB_TABLE') or 'p_c_data_all'

class ProductionConfig(Config):
    """Configuration pour la production"""
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'production-secret-key-required'

class DevelopmentConfig(Config):
    """Configuration pour le développement"""
    DEBUG = True

# Configuration par défaut
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}