"""
Routes pour le dashboard SIEM.
Ce module contient toutes les routes de l'application Flask.
"""

from flask import Blueprint, render_template, jsonify, request
import json
from collections import Counter
from datetime import datetime

# Import des données
from data.sample_data import get_dashboard_data, get_filter_options

# Création du blueprint
dashboard_bp = Blueprint('dashboard', __name__)


def _default_date_time():
    """Calcule les valeurs par défaut des filtres date/heure."""
    now = datetime.now()
    date_default = now.strftime('%Y-%m-%d')
    time_from_default = f"{(now.hour - 1) % 24:02d}:00"
    time_to_default = f"{now.hour:02d}:00"
    return date_default, time_from_default, time_to_default


def _parse_filters_from_request(args):
    """Lit les filtres (date/heure + dimensions) depuis les query params,
    applique les valeurs par défaut, et construit le dict de filtres
    utilisé par les requêtes SQL ainsi que les valeurs à ré-afficher dans le formulaire."""
    date_default, time_from_default, time_to_default = _default_date_time()

    date_from = args.get('date_from') or date_default
    time_from = args.get('time_from') or time_from_default
    date_to = args.get('date_to') or date_default
    time_to = args.get('time_to') or time_to_default
    devicevendor = args.get('devicevendor') or ''
    deviceproduct = args.get('deviceproduct') or ''
    devicehostname = args.get('devicehostname') or ''
    severity = args.get('severity') or ''

    filters = {
        'start_datetime': f"{date_from} {time_from}:00",
        'end_datetime': f"{date_to} {time_to}:59",
        'devicevendor': devicevendor,
        'deviceproduct': deviceproduct,
        'devicehostname': devicehostname,
        'severity': severity,
    }

    form_values = {
        'date_from': date_from,
        'time_from': time_from,
        'date_to': date_to,
        'time_to': time_to,
        'devicevendor': devicevendor,
        'deviceproduct': deviceproduct,
        'devicehostname': devicehostname,
        'severity': severity,
    }

    return filters, form_values


@dashboard_bp.route('/')
def home():
    """Page d'accueil avec les 5 sections cyber"""
    filters, form_values = _parse_filters_from_request(request.args)
    data = get_dashboard_data(filters)
    filter_options = get_filter_options()

    # Construire un JSON brut pour l'Area chart (liste d'objets)
    events_per_source_raw = data.get('events_per_source', [])
    # Si la fonction de récupération a retourné un dict (cas d'erreur), le convertir
    if isinstance(events_per_source_raw, dict):
        events_per_source_raw = [
            { 'eventtime': '', 'source': k, 'count': v }
            for k, v in events_per_source_raw.items()
        ]

    # Agréger par source pour les labels/values sommaires
    source_counts = Counter()
    for item in events_per_source_raw:
        src = item.get('source')
        try:
            cnt = int(item.get('count', 0))
        except Exception:
            cnt = 0
        source_counts[src] += cnt

    # Convertir les datetimes en chaînes pour JSON
    safe_events_per_source = []
    for item in events_per_source_raw:
        it = dict(item)
        et = it.get('eventtime')
        if et is None:
            it['eventtime'] = ''
        elif not isinstance(et, str):
            try:
                it['eventtime'] = et.isoformat()
            except Exception:
                it['eventtime'] = str(et)
        safe_events_per_source.append(it)

    return render_template('index.html',
                         data=data,
                         filter_options=filter_options,
                         filters=form_values,
                         events_per_source_raw=json.dumps(safe_events_per_source),
                         events_per_source_labels=json.dumps(list(source_counts.keys())),
                         events_per_source_values=json.dumps(list(source_counts.values())),
                         events_per_type_labels=json.dumps(list(data['events_per_type'].keys())),
                         events_per_type_values=json.dumps(list(data['events_per_type'].values())),
                         events_per_severity_labels=json.dumps(list(data['events_per_severity'].keys())),
                         events_per_severity_values=json.dumps(list(data['events_per_severity'].values())))


@dashboard_bp.route('/api/detailed-events')
def api_detailed_events():
    """API paginée pour récupérer les événements détaillés."""
    page = request.args.get('page', 1)
    page_size = request.args.get('page_size', 50)
    try:
        page = int(page)
    except Exception:
        page = 1
    try:
        page_size = int(page_size)
    except Exception:
        page_size = 50

    filters, _ = _parse_filters_from_request(request.args)

    from data.sample_data import get_detailed_events
    result = get_detailed_events(page=page, page_size=page_size, filters=filters)
    return jsonify(result)

@dashboard_bp.route('/api/dashboard-data')
def dashboard_data():
    """API endpoint pour récupérer les données du dashboard"""
    filters, _ = _parse_filters_from_request(request.args)
    data = get_dashboard_data(filters)
    return jsonify(data)

@dashboard_bp.route('/health')
def health():
    """Endpoint de santé pour vérifier que l'application fonctionne"""
    return jsonify({
        'status': 'healthy',
        'message': 'SIEM Dashboard is running'
    })
