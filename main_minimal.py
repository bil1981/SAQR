"""
Application principale SIEM Dashboard.
Point d'entrée compilé dans l'exécutable.
"""

from flask import Flask
from config import config

# Blueprints - import conditionnel pour éviter les erreurs
try:
    from routes import dashboard_bp
    from search import search_bp
except ImportError:
    dashboard_bp = None
    search_bp = None

def create_app(config_name='production'):
    """Crée l'application Flask."""
    app = Flask(__name__, 
                template_folder='templates',
                static_folder='static')

    # Chargement de la configuration
    app.config.from_object(config.get(config_name, config['default']))

    # Enregistrement des blueprints si disponibles
    if dashboard_bp:
        app.register_blueprint(dashboard_bp)
    if search_bp:
        app.register_blueprint(search_bp)

    return app

# Création de l'application
app = create_app('production')

if __name__ == '__main__':
    app.run(
        host=app.config.get('HOST', '127.0.0.1'),
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', False)
    )
