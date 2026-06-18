#!/usr/bin/env python
"""
Script de démarrage pour l'application SIEM Dashboard.
Utilisez ce script pour lancer l'application en mode développement.
"""

from main import create_app

if __name__ == '__main__':
    app = create_app('development')
    print("🚀 Démarrage du SIEM Dashboard...")
    print(f"📊 Dashboard accessible sur: http://localhost:{app.config['PORT']}")
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )