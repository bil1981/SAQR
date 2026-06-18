"""
Données pour le module de recherche avancée du SIEM depuis PostgreSQL.
Contient les 20 champs de recherche et les données depuis la base de données.
"""

from data.database import get_db_connection
import logging

logger = logging.getLogger(__name__)

def get_search_fields():
    """
    Retourne les 20 champs disponibles pour la recherche.
    Les valeurs sont basées sur la structure réelle de la table.
    """
    try:
        db = get_db_connection()

        field_values = {}

        try:
            results = db.execute_query("SELECT DISTINCT severity FROM siem.\"p_c_data_all\" WHERE severity IS NOT NULL AND eventtime >= NOW() - INTERVAL '1 hours' ORDER BY severity")
            field_values['severity'] = [row['severity'] for row in results]
        except Exception:
            field_values['severity'] = ['Critical', 'High', 'Medium', 'Low', 'Info']

        try:
            results = db.execute_query("SELECT DISTINCT devicevendor FROM siem.\"p_c_data_all\" WHERE devicevendor IS NOT NULL AND eventtime >= NOW() - INTERVAL '1 hours' ORDER BY devicevendor")
            field_values['devicevendor'] = [row['devicevendor'] for row in results]
        except Exception:
            field_values['devicevendor'] = []

        try:
            results = db.execute_query("SELECT DISTINCT deviceproduct FROM siem.\"p_c_data_all\" WHERE deviceproduct IS NOT NULL AND eventtime >= NOW() - INTERVAL '1 hours' ORDER BY deviceproduct")
            field_values['deviceproduct'] = [row['deviceproduct'] for row in results]
        except Exception:
            field_values['deviceproduct'] = []

    except Exception as e:
        logger.error(f"Erreur lors de la récupération des valeurs de champs: {e}")
        field_values = {
            'severity': ['Critical', 'High', 'Medium', 'Low', 'Info'],
            'devicevendor': [],
            'deviceproduct': []
        }

    return [
        {
            'id': 'eventtime',
            'name': 'Event Time',
            'type': 'datetime',
            'placeholder': 'YYYY-MM-DD HH:MM:SS',
            'values': []
        },
        {
            'id': 'devicehostname',
            'name': 'Device Hostname',
            'type': 'text',
            'placeholder': 'device hostname',
            'values': []
        },
        {
            'id': 'devicevendor',
            'name': 'Device Vendor',
            'type': 'select',
            'values': field_values.get('devicevendor', [])
        },
        {
            'id': 'deviceproduct',
            'name': 'Device Product',
            'type': 'select',
            'values': field_values.get('deviceproduct', [])
        },
        {
            'id': 'deviceeventclassid',
            'name': 'Event Class ID',
            'type': 'text',
            'placeholder': 'Event class ID',
            'values': []
        },
        {
            'id': 'name',
            'name': 'Event Name',
            'type': 'text',
            'placeholder': 'Event name',
            'values': []
        },
        {
            'id': 'severity',
            'name': 'Severity',
            'type': 'select',
            'values': field_values.get('severity', [])
        },
        {
            'id': 'act',
            'name': 'Action',
            'type': 'text',
            'placeholder': 'Action',
            'values': []
        },
        {
            'id': 'app',
            'name': 'Application',
            'type': 'text',
            'placeholder': 'Application',
            'values': []
        },
        {
            'id': 'src',
            'name': 'Source IP',
            'type': 'text',
            'placeholder': 'Source IP',
            'values': []
        },
        {
            'id': 'dst',
            'name': 'Destination IP',
            'type': 'text',
            'placeholder': 'Destination IP',
            'values': []
        },
        {
            'id': 'dpt',
            'name': 'Destination Port',
            'type': 'text',
            'placeholder': 'Destination port',
            'values': []
        },
        {
            'id': 'spt',
            'name': 'Source Port',
            'type': 'text',
            'placeholder': 'Source port',
            'values': []
        },
        {
            'id': 'loginid',
            'name': 'Login ID',
            'type': 'text',
            'placeholder': 'Login ID',
            'values': []
        },
        {
            'id': 'ftntfgtpolicyid',
            'name': 'Policy ID',
            'type': 'text',
            'placeholder': 'FTNT FGT Policy ID',
            'values': []
        },
        {
            'id': 'cs6',
            'name': 'CS6',
            'type': 'text',
            'placeholder': 'CS6',
            'values': []
        },
        {
            'id': 'cs1',
            'name': 'CS1',
            'type': 'text',
            'placeholder': 'CS1',
            'values': []
        },
        {
            'id': 'cn2',
            'name': 'CN2',
            'type': 'text',
            'placeholder': 'CN2',
            'values': []
        },
        {
            'id': 'cn1',
            'name': 'CN1',
            'type': 'text',
            'placeholder': 'CN1',
            'values': []
        },
        {
            'id': 'c6a4',
            'name': 'C6A4',
            'type': 'text',
            'placeholder': 'C6A4',
            'values': []
        }
    ]

def get_sample_search_results():
    """
    Retourne des résultats d'exemple pour la recherche depuis PostgreSQL.
    """
    try:
        db = get_db_connection()

        # Compter par type d'événement
        count_query = """
        SELECT COALESCE(name, deviceeventclassid, 'Unknown') AS event_type, COUNT(*) AS count
        FROM siem."p_c_data_all"
        WHERE COALESCE(name, deviceeventclassid) IS NOT NULL
        AND eventtime >= NOW() - INTERVAL  '1 hours'
        GROUP BY COALESCE(name, deviceeventclassid, 'Unknown')
        ORDER BY count DESC
        LIMIT 10 
        """
        count_results = db.execute_query(count_query)
        count_by_type = {row['event_type']: row['count'] for row in count_results}

        # Récupérer les lignes détaillées
        detail_query = """
        SELECT
            COALESCE(eventtime, starttime::timestamp) AS timestamp,
            COALESCE(src, 'N/A') AS source_ip,
            COALESCE(dst, 'N/A') AS destination_ip,
            COALESCE(name, deviceeventclassid, 'Unknown') AS event_type,
            COALESCE(severity, 'Info') AS severity,
            COALESCE(deviceproduct, devicevendor, 'Unknown') AS source,
            COALESCE(devicehostname, 'Unknown') AS hostname,
            COALESCE(loginid, 'N/A') AS username,
            COALESCE(app, 'N/A') AS protocol,
            COALESCE(dpt::text, 'N/A') AS port,
            COALESCE(act, 'N/A') AS action,
            'Unknown' AS status
        FROM siem."p_c_data_all"
        WHERE eventtime >= NOW() - INTERVAL  '1 hours'
        ORDER BY timestamp DESC
        LIMIT 5 
        """
        detail_results = db.execute_query(detail_query)
        detailed_rows = []
        for row in detail_results:
            detailed_rows.append({
                'timestamp': str(row['timestamp']),
                'source_ip': row['source_ip'],
                'destination_ip': row['destination_ip'],
                'event_type': row['event_type'],
                'severity': row['severity'],
                'source': row['source'],
                'hostname': row['hostname'],
                'username': row['username'],
                'protocol': row['protocol'],
                'port': row['port'],
                'action': row['action'],
                'status': row['status']
            })

        return {
            'count_by_type': count_by_type,
            'detailed_rows': detailed_rows
        }

    except Exception as e:
        logger.error(f"Erreur lors de la récupération des résultats de recherche: {e}")
        return {
            'count_by_type': {
                'Unknown Event': 0
            },
            'detailed_rows': [
                {
                    'timestamp': 'No data available',
                    'source_ip': 'N/A',
                    'destination_ip': 'N/A',
                    'event_type': 'Database Error',
                    'severity': 'Info',
                    'source': 'System',
                    'hostname': 'N/A',
                    'username': 'N/A',
                    'protocol': 'N/A',
                    'port': 'N/A',
                    'action': 'N/A',
                    'status': 'Error'
                }
            ]
        }

def execute_search(filters, where_clause=None):
    """
    Exécute une recherche avec filtres et clause WHERE personnalisée dans PostgreSQL.

    Args:
        filters (dict): Dictionnaire des filtres appliqués
        where_clause (str): Clause WHERE SQL personnalisée (optionnel)

    Returns:
        dict: Résultats de la recherche
    """
    try:
        db = get_db_connection()

        # Construire la requête de base
        base_query = """
        SELECT
            COALESCE(eventtime, starttime::timestamp) AS timestamp,
            COALESCE(src, 'N/A') AS source_ip,
            COALESCE(dst, 'N/A') AS destination_ip,
            COALESCE(name, deviceeventclassid, 'Unknown') AS event_type,
            COALESCE(severity, 'Info') AS severity,
            COALESCE(deviceproduct, devicevendor, 'Unknown') AS source,
            COALESCE(devicehostname, 'Unknown') AS hostname,
            COALESCE(loginid, 'N/A') AS username,
            COALESCE(app, 'N/A') AS protocol,
            COALESCE(dpt::text, 'N/A') AS port,
            COALESCE(act, 'N/A') AS action,
            'Unknown' AS status
        FROM siem."p_c_data_all"
        """

        # Construire les conditions WHERE
        conditions = []
        params = []

        # Appliquer les filtres
        if filters:
            for key, value in filters.items():
                if value and value.strip():
                    if key in ['eventtime', 'timestamp']:
                        # Pour les dates, utiliser une recherche par jour
                        conditions.append("COALESCE(eventtime, starttime::timestamp)::date = %s::date")
                        date_value = value.split('T')[0] if 'T' in value else value.split(' ')[0]
                        params.append(date_value)
                    elif key in ['src', 'dst', 'loginid', 'username', 'user_agent', 'domain', 'request_id', 'tags']:
                        conditions.append(f"{key} ILIKE %s")
                        params.append(f"%{value}%")
                    elif key in ['dpt', 'spt', 'port', 'bytes_sent', 'bytes_received', 'duration']:
                        try:
                            # Pour les nombres
                            num_value = int(value)
                            conditions.append(f"{key} = %s")
                            params.append(num_value)
                        except ValueError:
                            continue  # Ignorer si ce n'est pas un nombre
                    else:
                        # Pour les autres champs
                        conditions.append(f"{key} = %s")
                        params.append(value)

        # Ajouter la clause WHERE personnalisée si fournie
        if where_clause and where_clause.strip():
            if conditions:
                conditions.append(f"({where_clause})")
            else:
                conditions.append(where_clause)

        # Construire la requête finale
        if conditions:
            base_query += " WHERE " + " AND ".join(conditions)

        base_query += " ORDER BY timestamp DESC LIMIT 1000 " 

        # Exécuter la requête pour les détails
        detail_results = db.execute_query(base_query, params)
        detailed_rows = []
        for row in detail_results:
            detailed_rows.append({
                'timestamp': str(row['timestamp']),
                'source_ip': row['source_ip'],
                'destination_ip': row['destination_ip'],
                'event_type': row['event_type'],
                'severity': row['severity'],
                'source': row['source'],
                'hostname': row['hostname'],
                'username': row['username'],
                'protocol': row['protocol'],
                'port': row['port'],
                'action': row['action'],
                'status': row['status']
            })

        # Compter par type d'événement (avec les mêmes filtres)
        count_query = f"""
        SELECT COALESCE(name, deviceeventclassid, 'Unknown') AS event_type, COUNT(*) as count
        FROM siem."p_c_data_all"
        """
        if conditions:
            count_query += " WHERE " + " AND ".join(conditions)
            count_query += " AND COALESCE(name, deviceeventclassid, 'Unknown') IS NOT NULL "
        else:
            count_query += " WHERE COALESCE(name, deviceeventclassid, 'Unknown') IS NOT NULL "
        count_query += " GROUP BY COALESCE(name, deviceeventclassid, 'Unknown') ORDER BY count DESC LIMIT 100 "

        count_results = db.execute_query(count_query, params)
        count_by_type = {row['event_type']: row['count'] for row in count_results}

        return {
            'count_by_type': count_by_type,
            'detailed_rows': detailed_rows
        }

    except Exception as e:
        logger.error(f"Erreur lors de l'exécution de la recherche: {e}")
        # Retourner des résultats d'exemple en cas d'erreur
        return get_sample_search_results()