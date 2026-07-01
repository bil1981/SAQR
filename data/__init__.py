"""
Package data pour l'application SIEM Dashboard.
Ce package contient toutes les fonctions de récupération de données.
"""

from .sample_data import (
    get_events_per_source,
    get_events_per_severity,
    get_dashboard_data
)

__all__ = [
    'get_events_per_source',
    'get_events_per_severity',
    'get_dashboard_data'
]