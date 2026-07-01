"""
Routes pour le dashboard SIEM.
Ce module contient toutes les routes de l'application Flask.
"""

from flask import Blueprint, render_template, jsonify, request
import json
from collections import Counter
from datetime import datetime, timedelta

# Import des données
from data.sample_data import get_dashboard_data

# Création du blueprint
dashboard_bp = Blueprint('dashboard', __name__)

# Durée maximale autorisée pour un filtre date début / date fin
MAX_FILTER_DAYS = 7


def _default_date_time():
    """Calcule les valeurs par défaut des filtres date/heure."""
    now = datetime.now()
    date_default = now.strftime('%Y-%m-%d')
    time_from_default = f"{(now.hour - 1) % 24:02d}:00"
    time_to_default = f"{now.hour:02d}:00"
    return date_default, time_from_default, time_to_default


def _validate_date_range(date_from, time_from, date_to, time_to):
    """Vérifie que l'intervalle [date_from/time_from, date_to/time_to] ne dépasse
    pas MAX_FILTER_DAYS jours. Retourne un message d'erreur, ou None si l'intervalle est valide."""
    try:
        start = datetime.strptime(f"{date_from} {time_from}", '%Y-%m-%d %H:%M')
        end = datetime.strptime(f"{date_to} {time_to}", '%Y-%m-%d %H:%M')
    except ValueError:
        return None

    if end < start:
        return "La date de fin doit être postérieure à la date de début."
    if end - start > timedelta(days=MAX_FILTER_DAYS):
        return (f"La période sélectionnée dépasse {MAX_FILTER_DAYS} jours. "
                f"Veuillez choisir un intervalle de {MAX_FILTER_DAYS} jours maximum.")
    return None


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

    date_range_error = _validate_date_range(date_from, time_from, date_to, time_to)

    # Filtre invalide (> 7 jours) : on retombe sur la période par défaut pour la
    # requête SQL, mais on garde la saisie de l'utilisateur affichée dans le formulaire.
    query_date_from, query_time_from = date_from, time_from
    query_date_to, query_time_to = date_to, time_to
    if date_range_error:
        query_date_from, query_time_from = date_default, time_from_default
        query_date_to, query_time_to = date_default, time_to_default

    filters = {
        'start_datetime': f"{query_date_from} {query_time_from}:00",
        'end_datetime': f"{query_date_to} {query_time_to}:59",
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
        'date_range_error': date_range_error,
    }

    return filters, form_values


@dashboard_bp.route('/')
def home():
    """Page d'accueil avec les 5 sections cyber"""
    filters, form_values = _parse_filters_from_request(request.args)
    data = get_dashboard_data(filters)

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
                         filters=form_values,
                         events_per_source_raw=json.dumps(safe_events_per_source),
                         events_per_source_labels=json.dumps(list(source_counts.keys())),
                         events_per_source_values=json.dumps(list(source_counts.values())),
                         events_per_severity_labels=json.dumps(list(data['events_per_severity'].keys())),
                         events_per_severity_values=json.dumps(list(data['events_per_severity'].values())))


MAX_DETAILED_EVENTS_PAGE_SIZE = 500


@dashboard_bp.route('/api/detailed-events')
def api_detailed_events():
    """API paginée (par curseur) pour récupérer les événements détaillés."""
    after_eventtime = request.args.get('after_eventtime') or None
    after_id = request.args.get('after_id')
    try:
        after_id = int(after_id) if after_id is not None else None
    except ValueError:
        after_id = None
    try:
        page_size = int(request.args.get('page_size', 50))
    except ValueError:
        page_size = 50
    page_size = max(1, min(page_size, MAX_DETAILED_EVENTS_PAGE_SIZE))

    filters, form_values = _parse_filters_from_request(request.args)
    if form_values.get('date_range_error'):
        return jsonify({'error': form_values['date_range_error']}), 400

    from data.sample_data import get_detailed_events
    result = get_detailed_events(after_eventtime=after_eventtime, after_id=after_id, page_size=page_size, filters=filters)
    return jsonify(result)

@dashboard_bp.route('/api/dashboard-data')
def dashboard_data():
    """API endpoint pour récupérer les données du dashboard"""
    filters, form_values = _parse_filters_from_request(request.args)
    if form_values.get('date_range_error'):
        return jsonify({'error': form_values['date_range_error']}), 400
    data = get_dashboard_data(filters)
    return jsonify(data)

@dashboard_bp.route('/health')
def health():
    """Endpoint de santé pour vérifier que l'application fonctionne"""
    return jsonify({
        'status': 'healthy',
        'message': 'SIEM Dashboard is running'
    })
