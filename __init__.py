"""
SIEM Dashboard - Application Flask modulaire pour la surveillance cybersécurité.

Ce package fournit un tableau de bord SIEM avec 5 sections principales :
- Events per source
- Top compromised devices
- Events per type
- Events per severity
- Alerts

Structure modulaire :
- main.py : Point d'entrée et factory de l'application
- config.py : Configuration
- data/ : Module de données
- routes/ : Module des routes Flask
- utils/ : Utilitaires
- templates/ : Templates HTML
"""

__version__ = "1.0.0"
__author__ = "SIEM Dashboard Team"
__description__ = "Tableau de bord SIEM modulaire pour la surveillance cybersécurité"