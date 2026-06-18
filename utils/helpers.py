"""
Utilitaires pour l'application SIEM Dashboard.
Ce module contient des fonctions utilitaires générales.
"""

from datetime import datetime
import json

def get_current_timestamp(format_str="%Y-%m-%d %H:%M:%S"):
    """
    Retourne le timestamp actuel formaté.

    Args:
        format_str (str): Format de date souhaité

    Returns:
        str: Timestamp formaté
    """
    return datetime.now().strftime(format_str)

def format_json_data(data):
    """
    Formate les données pour l'utilisation dans les templates JavaScript.

    Args:
        data: Données à formater

    Returns:
        str: Données JSON formatées pour JavaScript
    """
    return json.dumps(data)

def get_severity_color(severity):
    """
    Retourne la couleur Bootstrap associée à un niveau de sévérité.

    Args:
        severity (str): Niveau de sévérité

    Returns:
        str: Classe CSS Bootstrap
    """
    severity_colors = {
        'critical': 'danger',
        'high': 'warning',
        'medium': 'secondary',
        'low': 'success',
        'info': 'info'
    }
    return severity_colors.get(severity.lower(), 'secondary')

def validate_dashboard_data(data):
    """
    Valide que les données du dashboard ont la structure attendue.

    Args:
        data (dict): Données du dashboard

    Returns:
        bool: True si valide, False sinon
    """
    required_keys = [
        'events_per_source',
        'top_compromised_devices',
        'events_per_type',
        'events_per_severity',
        'alerts'
    ]

    return all(key in data for key in required_keys)