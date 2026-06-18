"""
Application principale SIEM Dashboard.
Point d'entrée de l'application Flask avec configuration modulaire.
"""

from flask import Flask
from config import config
from routes import dashboard_bp
from search import search_bp

def create_app(config_name='default'):
    """
    Fonction factory pour créer l'application Flask.

    Args:
        config_name (str): Nom de la configuration à utiliser

    Returns:
        Flask: Application Flask configurée
    """
    app = Flask(__name__)

    # Chargement de la configuration
    app.config.from_object(config[config_name])

    # Enregistrement des blueprints
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(search_bp)

    return app

# Création de l'application
app = create_app()

if __name__ == '__main__':
    """Point d'entrée pour le développement"""
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
