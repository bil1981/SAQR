"""
Module pour les données du dashboard SIEM depuis PostgreSQL.
Ce module récupère les données depuis la base de données PostgreSQL.
"""

from .database import get_db_connection
import logging

logger = logging.getLogger(__name__)


def _build_filters_clause(filters, allow_devicevendor=True, allow_deviceproduct=True,
                           allow_devicehostname=True, allow_severity=True, allow_eventtime=True):
    """Construit dynamiquement un fragment ' AND ...' et la liste des paramètres
    associés à partir du dict de filtres envoyé par la page (date/heure + dimensions)."""
    clauses = []
    params = []
    filters = filters or {}

    if allow_eventtime and filters.get('start_datetime') and filters.get('end_datetime'):
        clauses.append('eventtime BETWEEN %s AND %s')
        params.extend([filters['start_datetime'], filters['end_datetime']])
    if allow_devicevendor and filters.get('devicevendor'):
        clauses.append('devicevendor = %s')
        params.append(filters['devicevendor'])
    if allow_deviceproduct and filters.get('deviceproduct'):
        clauses.append('deviceproduct = %s')
        params.append(filters['deviceproduct'])
    if allow_devicehostname and filters.get('devicehostname'):
        clauses.append('devicehostname = %s')
        params.append(filters['devicehostname'])
    if allow_severity and filters.get('severity'):
        clauses.append('severity = %s')
        params.append(filters['severity'])

    if not clauses:
        return '', params
    return ' AND ' + ' AND '.join(clauses), params


def get_filter_options():
    """Récupère les valeurs distinctes utilisées pour peupler les listes de filtres."""
    try:
        db = get_db_connection()

        def distinct_values(column):
            query = f"""
            SELECT DISTINCT {column} AS value
            FROM siem."p_c_data_all"
            WHERE {column} IS NOT NULL AND {column} <> ''
            ORDER BY 1
            LIMIT 200
            """
            results = db.execute_query(query)
            return [row['value'] for row in results]

        return {
            'devicevendor': distinct_values('devicevendor'),
            'deviceproduct': distinct_values('deviceproduct'),
            'devicehostname': distinct_values('devicehostname'),
            'severity': distinct_values('severity'),
        }
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des options de filtre: {e}")
        return {'devicevendor': [], 'deviceproduct': [], 'devicehostname': [], 'severity': []}


def get_events_per_source(filters=None):
    """Données pour la Section 1: Events per source depuis PostgreSQL"""
    try:
        db = get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters, allow_severity=False)
        query = f"""
        SELECT to_char(eventtime,'HH24:MI') AS eventtime,
        devicevendor ||'_'|| deviceproduct ||'_'||devicehostname AS source,
        count
        FROM siem."p_stath_asset"
        WHERE deviceproduct <> 'NOTCEF'
        {extra_clause}
        ORDER BY 1 DESC, 3 desc
        """
        results = db.execute_query(query, extra_params)
        return [{"eventtime": row['eventtime'],"source": row['source'],"count": row['count'] } for row in results]
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des events par source: {e}")
        return {'Unknown': 0}

def get_top_compromised_devices(filters=None):
    """Données pour la Section 2: 15 Top compromised devices depuis PostgreSQL"""
    try:
        db = get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters)
        query = f"""
        SELECT
            COALESCE(src, 'Unknown') AS ip,
            COALESCE(devicehostname, 'Unknown') AS hostname,
            COUNT(*) AS events
        FROM siem."p_c_data_all"
        WHERE COALESCE(devicehostname, src) IS NOT NULL
        {extra_clause}
        GROUP BY src, devicehostname
        ORDER BY events DESC
        LIMIT 15
        """
        results = db.execute_query(query, extra_params)
        return [{'ip': row['ip'], 'hostname': row['hostname'], 'events': row['events']} for row in results]
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des devices compromis: {e}")
        return [
            {'ip': 'N/A', 'hostname': 'No data available', 'events': 0}
        ]

def get_events_per_type(filters=None):
    """Données pour la Section 2: Events per type depuis PostgreSQL"""
    try:
        db = get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters)
        query = f"""
        SELECT
        COALESCE(name, deviceeventclassid, 'Unknown') AS event_type,
        COUNT(*) AS count
         --,COUNT(DISTINCT src) AS unique_sources
        FROM siem."p_c_data_all"
        WHERE 1=1
        {extra_clause}
        GROUP BY COALESCE(name, deviceeventclassid, 'Unknown')
        ORDER BY count DESC
        LIMIT 10
        """
        results = db.execute_query(query, extra_params)
        return {row['event_type']: row['count'] for row in results}
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des events par type: {e}")
        return {'Unknown Event': 0}

def get_events_per_severity(filters=None):
    """Données pour la Section 3: Events per severity depuis PostgreSQL"""
    try:
        db = get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters, allow_devicevendor=False, allow_devicehostname=False)
        query = f"""
        SELECT severity, sum(count) AS count
        FROM siem."p_stath_severity"
        WHERE severity IS NOT NULL AND severity <> '' AND severity <> 'severity'
        AND deviceproduct <> 'NOTCEF'
        {extra_clause}
        GROUP BY severity
        ORDER BY count DESC
        """
        results = db.execute_query(query, extra_params)
        return {row['severity']: int(row['count']) for row in results}
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des events par sévérité: {e}")
        return {
            'Critical': 0,
            'High': 0,
            'Medium': 0,
            'Low': 0,
            'Info': 0
        }

def get_alerts(filters=None):
    """Données pour la Section: 10 Alerts depuis PostgreSQL"""
    try:
        db = get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters)
        query = f"""
        SELECT
            id,
            COALESCE(eventtime, starttime::timestamp) AS timestamp,
            COALESCE(severity, 'Unknown') AS severity,
            COALESCE(deviceproduct, devicevendor, 'Unknown') AS source,
            COALESCE(name, cef, 'No message') AS message,
            COALESCE(devicehostname, src, 'Unknown') AS device
        FROM siem."p_c_data_all"
        WHERE severity IN ('4', '3')
        {extra_clause}
        ORDER BY timestamp DESC
        LIMIT 10
        """
        results = db.execute_query(query, extra_params)
        alerts = []
        for row in results:
            alerts.append({
                'id': row['id'],
                'timestamp': str(row['timestamp']),
                'severity': row['severity'],
                'source': row['source'],
                'message': row['message'],
                'device': row['device']
            })
        return alerts
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des alerts: {e}")
        return [
            {
                'id': 0,
                'timestamp': 'No data available',
                'severity': 'Info',
                'source': 'System',
                'message': 'Database connection error',
                'device': 'N/A'
            }
        ]

def get_detailed_events(page=1, page_size=50, filters=None):
    """Récupère les lignes détaillées de siem.p_c_data_all avec pagination."""
    try:
        db = get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters)

        # Count total rows (avec les mêmes filtres)
        count_query = f'SELECT COUNT(*) AS total FROM siem."p_c_data_all" WHERE 1=1 {extra_clause}'
        count_res = db.execute_query(count_query, extra_params)
        total = int(count_res[0]['total']) if count_res and 'total' in count_res[0] else 0

        offset = (max(1, int(page)) - 1) * int(page_size)

        query = f"""
        SELECT
            id,
            eventtime,
            starttime,
            devicehostname,
            cef,
            devicevendor,
            deviceproduct,
            deviceversion,
            deviceeventclassid,
            name,
            severity,
            attributes,
            act,
            app,
            src,
            dst,
            dpt,
            spt,
            loginid,
            ftntfgtpolicyid,
            cs6,
            cs1,
            cn2,
            cn1,
            c6a4,
            rawevent
        FROM siem."p_c_data_all"
        WHERE 1=1
        {extra_clause}
        ORDER BY eventtime DESC
        LIMIT %s OFFSET %s
        """

        results = db.execute_query(query, extra_params + [page_size, offset])
        columns = [
            'id', 'eventtime', 'starttime', 'devicehostname', 'cef',
            'devicevendor', 'deviceproduct', 'deviceversion', 'deviceeventclassid',
            'name', 'severity', 'attributes', 'act', 'app', 'src', 'dst',
            'dpt', 'spt', 'loginid', 'ftntfgtpolicyid', 'cs6', 'cs1',
            'cn2', 'cn1', 'c6a4', 'rawevent'
        ]
        rows = []
        for row in results:
            r = {}
            for col in columns:
                val = row.get(col)
                r[col] = str(val) if val is not None else None
            rows.append(r)

        return {
            'total': total,
            'page': int(page),
            'page_size': int(page_size),
            'rows': rows
        }
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des detailed events: {e}")
        return {
            'total': 0,
            'page': int(page),
            'page_size': int(page_size),
            'rows': []
        }

def get_dashboard_data(filters=None):
    """
    Fonction principale pour récupérer toutes les données du dashboard.
    Retourne un dictionnaire avec toutes les sections.
    """
    return {
        'events_per_source': get_events_per_source(filters),
        'top_compromised_devices': get_top_compromised_devices(filters),
        'events_per_type': get_events_per_type(filters),
        'events_per_severity': get_events_per_severity(filters),
        'alerts': get_alerts(filters)
    }
