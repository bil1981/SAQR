"""
Module pour les données du dashboard SIEM depuis PostgreSQL.
Ce module récupère les données depuis la base de données PostgreSQL.
"""

from .database import get_db_connection
from .pagination import build_keyset_clause, fetch_keyset_page, next_cursor
import json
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


def get_events_per_source(filters=None, db=None):
    """Données pour la Section 1: Events per source depuis PostgreSQL.

    `db` (optionnel) est une session déjà ouverte (ex: UnitOfWork injectée côté
    FastAPI) à réutiliser ; par défaut, utilise la connexion globale poolée
    (utilisée par Flask, qui n'a pas d'injection de dépendances par requête)."""
    try:
        db = db or get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters, allow_severity=False)
        query = f"""
        SELECT to_char(eventtime,'DD/MM/YYYY HH24:MI') AS eventtime,
        --to_char(eventtime,'HH24:MI') AS eventtime,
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

def get_events_per_severity(filters=None, db=None):
    """Données pour la Section 3: Events per severity depuis PostgreSQL"""
    try:
        db = db or get_db_connection()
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

def get_detailed_events(after_eventtime=None, after_id=None, page_size=50, filters=None, db=None):
    """Récupère une page de lignes détaillées de siem.p_c_data_all, par
    pagination par curseur (keyset) sur (eventtime, id) DESC.

    Plus de COUNT(*)/OFFSET : sur une table de plusieurs milliards de lignes,
    les deux coûtent O(n) à chaque page. `after_eventtime`/`after_id` (position
    du dernier enregistrement vu) remplacent le numéro de page ; omis pour la
    première page. `has_more` indique s'il reste une page suivante."""
    try:
        db = db or get_db_connection()
        extra_clause, extra_params = _build_filters_clause(filters)
        keyset_clause, keyset_params = build_keyset_clause(after_eventtime, after_id)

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
        {keyset_clause}
        ORDER BY eventtime DESC, id DESC
        LIMIT %s
        """

        page_results, has_more = fetch_keyset_page(
            lambda fetch_limit: db.execute_query(query, extra_params + keyset_params + [fetch_limit]),
            page_size,
        )
        next_after_eventtime, next_after_id = next_cursor(page_results)

        columns = [
            'id', 'eventtime', 'starttime', 'devicehostname', 'cef',
            'devicevendor', 'deviceproduct', 'deviceversion', 'deviceeventclassid',
            'name', 'severity', 'attributes', 'act', 'app', 'src', 'dst',
            'dpt', 'spt', 'loginid', 'ftntfgtpolicyid', 'cs6', 'cs1',
            'cn2', 'cn1', 'c6a4', 'rawevent'
        ]
        rows = []
        for row in page_results:
            r = {}
            for col in columns:
                val = row.get(col)
                if val is None:
                    r[col] = None
                elif isinstance(val, (dict, list)):
                    # psycopg2 décode automatiquement les colonnes json/jsonb (ex: "attributes")
                    # en dict/list Python : str() produirait des guillemets simples (JSON invalide
                    # côté navigateur), il faut donc les ré-encoder en JSON valide.
                    r[col] = json.dumps(val)
                else:
                    r[col] = str(val)
            rows.append(r)

        return {
            'page_size': int(page_size),
            'rows': rows,
            'has_more': has_more,
            'next_after_eventtime': str(next_after_eventtime) if next_after_eventtime is not None else None,
            'next_after_id': next_after_id,
        }
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des detailed events: {e}")
        return {
            'page_size': int(page_size),
            'rows': [],
            'has_more': False,
            'next_after_eventtime': None,
            'next_after_id': None,
        }

def get_dashboard_data(filters=None, db=None):
    """
    Fonction principale pour récupérer toutes les données du dashboard.
    Retourne un dictionnaire avec toutes les sections.

    `db` (optionnel) : session partagée pour toutes les requêtes de cet appel
    (ex: UnitOfWork injectée côté FastAPI), afin que les deux sections du
    dashboard réutilisent la même connexion plutôt que d'en emprunter une
    chacune au pool.
    """
    return {
        'events_per_source': get_events_per_source(filters, db=db),
        'events_per_severity': get_events_per_severity(filters, db=db),
    }
