"""
Données pour le module de recherche avancée du SIEM depuis PostgreSQL.
Contient les 20 champs de recherche et les données depuis la base de données.
"""

import psycopg2

from data.database import get_db_connection
from data.pagination import build_keyset_clause, fetch_keyset_page, next_cursor
import json
import logging
import re

logger = logging.getLogger(__name__)

DETAILED_COLUMNS = [
    'id', 'eventtime', 'starttime', 'devicehostname', 'cef',
    'devicevendor', 'deviceproduct', 'deviceversion', 'deviceeventclassid',
    'name', 'severity', 'attributes', 'act', 'app', 'src', 'dst',
    'dpt', 'spt', 'loginid', 'ftntfgtpolicyid', 'cs6', 'cs1',
    'cn2', 'cn1', 'c6a4', 'rawevent'
]

KNOWN_COLUMNS = {c.lower() for c in DETAILED_COLUMNS}

# Mots-clés/opérateurs SQL pouvant apparaître en tête d'une condition : ne sont
# jamais des noms de colonne, donc jamais à réécrire vers le JSON "attributes".
_SQL_LEADING_KEYWORDS = {
    'and', 'or', 'not', 'in', 'is', 'null', 'like', 'ilike', 'between',
    'true', 'false', 'exists', 'any', 'all', 'coalesce'
}

_LEADING_IDENTIFIER_RE = re.compile(r'^\s*\(*\s*(?:NOT\s+)?([a-zA-Z_][a-zA-Z0-9_]*)', re.IGNORECASE)


def _split_top_level_and(where_clause):
    """Découpe une clause WHERE en segments séparés par des ' AND ' de premier
    niveau, en ignorant les AND situés à l'intérieur de parenthèses ou de
    chaînes de caractères entre quotes simples."""
    segments = []
    depth = 0
    in_quote = False
    current = []
    i = 0
    n = len(where_clause)
    while i < n:
        ch = where_clause[i]
        if in_quote:
            current.append(ch)
            if ch == "'":
                in_quote = False
            i += 1
            continue
        if ch == "'":
            in_quote = True
            current.append(ch)
            i += 1
            continue
        if ch == '(':
            depth += 1
            current.append(ch)
            i += 1
            continue
        if ch == ')':
            depth -= 1
            current.append(ch)
            i += 1
            continue
        if depth == 0 and where_clause[i:i + 5].upper() == ' AND ':
            segments.append(''.join(current).strip())
            current = []
            i += 5
            continue
        current.append(ch)
        i += 1
    tail = ''.join(current).strip()
    if tail:
        segments.append(tail)
    return [s for s in segments if s]


def _leading_identifier(segment):
    """Retourne le premier identifiant d'une condition (ex: 'colname' dans
    "colname = 'x'"), ou None si la condition ne commence pas par un identifiant
    exploitable (mot-clé SQL, parenthèse complexe, etc.)."""
    match = _LEADING_IDENTIFIER_RE.match(segment)
    if not match:
        return None
    identifier = match.group(1)
    if identifier.lower() in _SQL_LEADING_KEYWORDS:
        return None
    return identifier


def split_where_clause_columns_and_json(where_clause):
    """Sépare une clause WHERE personnalisée en deux groupes de conditions :
    - celles portant sur des colonnes existantes de siem.p_c_data_all (appliquées
      en premier, directement sur la table) ;
    - celles portant sur des champs absents de la table, réécrites pour lire la
      colonne JSON "attributes" (appliquées ensuite, sur le résultat déjà filtré).
    """
    column_conditions = []
    json_conditions = []
    for segment in _split_top_level_and(where_clause):
        identifier = _leading_identifier(segment)
        if identifier is None:
            # Condition non reconnue (mot-clé, parenthèse imbriquée...) : on la
            # laisse telle quelle, appliquée avec les colonnes existantes.
            column_conditions.append(segment)
        elif identifier.lower() in KNOWN_COLUMNS:
            column_conditions.append(segment)
        else:
            json_field_expr = f"(attributes::jsonb->>'{identifier}')"
            rewritten = re.sub(r'\b' + re.escape(identifier) + r'\b', json_field_expr, segment, count=1)
            json_conditions.append(rewritten)
    return column_conditions, json_conditions


def _rows_to_detailed_dicts(results):
    """Convertit les lignes brutes de p_c_data_all en dicts avec toutes les colonnes."""
    rows = []
    for row in results:
        r = {}
        for col in DETAILED_COLUMNS:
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
    return rows


def get_fields_by_deviceproduct(db=None):
    """Retourne, pour chaque deviceproduct de siem.fields_all, la liste de ses
    field_name (colonnes existantes pour ce produit), triée alphabétiquement.

    `db` (optionnel) : session déjà ouverte à réutiliser (ex: UnitOfWork
    injectée côté FastAPI) ; par défaut, la connexion globale poolée."""
    try:
        db = db or get_db_connection()
        query = """
        SELECT DISTINCT deviceproduct, field_name
        FROM siem.fields_all
        WHERE deviceproduct IS NOT NULL AND field_name IS NOT NULL
        ORDER BY deviceproduct, field_name
        """
        results = db.execute_query(query)
        fields_by_product = {}
        for row in results:
            product = row['deviceproduct']
            fields_by_product.setdefault(product, []).append(row['field_name'])
        return fields_by_product
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des champs par deviceproduct: {e}")
        return {}


def _is_known_field_name(column, db=None):
    """Vérifie qu'un nom de colonne fait partie du catalogue siem.fields_all,
    via une requête paramétrée (sûre), avant de l'autoriser à être interpolé
    dans une requête SQL ailleurs."""
    try:
        db = db or get_db_connection()
        row = db.execute_query_single(
            "SELECT 1 FROM siem.fields_all WHERE field_name = %s LIMIT 1",
            [column]
        )
        return row is not None
    except Exception as e:
        logger.error(f"Erreur lors de la validation du champ {column}: {e}")
        return False


def get_column_sample_values(column, limit=3, db=None):
    """Retourne jusqu'à `limit` exemples de valeurs récentes et non nulles pour
    une colonne de siem.p_c_data_all. Le nom de colonne est validé contre la liste
    blanche DETAILED_COLUMNS ou contre le catalogue siem.fields_all avant d'être
    interpolé dans le SQL (il ne peut pas être passé en paramètre lié, car ce
    n'est pas une valeur mais un identifiant)."""
    db = db or get_db_connection()
    if column not in DETAILED_COLUMNS and not _is_known_field_name(column, db=db):
        return []
    try:
        query = f"""
        SELECT {column} AS value
        FROM siem."p_c_data_all"
        WHERE {column} IS NOT NULL
        ORDER BY eventtime DESC
        LIMIT 50
        """
        results = db.execute_query(query)
        seen = []
        for row in results:
            val = row.get('value')
            if val is None:
                continue
            val_str = str(val)
            if val_str not in seen:
                seen.append(val_str)
            if len(seen) >= limit:
                break
        return seen
    except Exception as e:
        logger.error(f"Erreur lors de la récupération d'exemples pour la colonne {column}: {e}")
        return []

def get_search_fields(db=None):
    """
    Retourne les 20 champs disponibles pour la recherche.
    Les valeurs sont basées sur la structure réelle de la table.
    """
    try:
        db = db or get_db_connection()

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

def get_sample_search_results(db=None):
    """
    Retourne des résultats d'exemple pour la recherche depuis PostgreSQL.
    """
    try:
        db = db or get_db_connection()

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

        # Récupérer les lignes détaillées (toutes les colonnes de p_c_data_all)
        detail_query = f"""
        SELECT {', '.join(DETAILED_COLUMNS)}
        FROM siem."p_c_data_all"
        WHERE eventtime >= NOW() - INTERVAL  '1 hours'
        ORDER BY eventtime DESC
        LIMIT 5
        """
        detail_results = db.execute_query(detail_query)
        detailed_rows = _rows_to_detailed_dicts(detail_results)

        return {
            'count_by_type': count_by_type,
            'detailed_rows': detailed_rows
        }

    except Exception as e:
        logger.error(f"Erreur lors de la récupération des résultats de recherche: {e}")
        error_row = {col: None for col in DETAILED_COLUMNS}
        error_row['name'] = 'Database Error'
        error_row['severity'] = 'Info'
        return {
            'count_by_type': {
                'Unknown Event': 0
            },
            'detailed_rows': [error_row]
        }

def _has_date_filter(filters, where_clause):
    """Heuristique : un filtre de date est-il déjà appliqué (filtre dédié ou
    référence à eventtime dans la clause WHERE personnalisée) ? Utilisé pour
    avertir l'UI quand l'agrégat count_by_type va scanner toute la table sans
    bornage temporel."""
    if filters:
        for key in ('eventtime', 'timestamp'):
            value = filters.get(key)
            if value and str(value).strip():
                return True
    if where_clause and 'eventtime' in where_clause.lower():
        return True
    return False


def build_search_query(filters, where_clause=None):
    """Construit la requête filtrée (colonnes réelles puis, si besoin, champs
    JSON "attributes") pour siem.p_c_data_all, sans ORDER BY/LIMIT.

    Les conditions sont appliquées en deux temps : d'abord celles portant sur
    des colonnes existantes (filtres + partie de la clause WHERE personnalisée
    référençant des colonnes réelles), puis celles portant sur des champs
    absents de la table, évaluées sur la colonne JSON "attributes" du résultat
    déjà filtré. Le nom de chaque clé de `filters` est validé contre
    KNOWN_COLUMNS avant d'être interpolé dans le SQL (les clés inconnues,
    potentiellement arbitraires côté API, sont ignorées).

    Retourne (query, params) où `query` est toujours de la forme
    "SELECT * FROM (...) AS filtered_rows WHERE 1=1", ce qui permet d'ajouter
    sans condition supplémentaire une clause keyset ("AND (eventtime, id) <
    (%s, %s)") ou un ORDER BY/LIMIT côté appelant.
    """
    conditions = []
    params = []

    if filters:
        for key, value in filters.items():
            if key.lower() not in KNOWN_COLUMNS:
                continue
            if not value or not str(value).strip():
                continue
            value = str(value)
            if key in ('eventtime', 'timestamp'):
                conditions.append("COALESCE(eventtime, starttime::timestamp)::date = %s::date")
                date_value = value.split('T')[0] if 'T' in value else value.split(' ')[0]
                params.append(date_value)
            elif key in ('src', 'dst', 'loginid'):
                conditions.append(f"{key} ILIKE %s")
                params.append(f"%{value}%")
            elif key in ('dpt', 'spt'):
                try:
                    num_value = int(value)
                except ValueError:
                    continue
                conditions.append(f"{key} = %s")
                params.append(num_value)
            else:
                conditions.append(f"{key} = %s")
                params.append(value)

    json_conditions = []
    if where_clause and where_clause.strip():
        column_conditions, json_conditions = split_where_clause_columns_and_json(where_clause)
        conditions.extend(column_conditions)

    filtered_query = f"SELECT {', '.join(DETAILED_COLUMNS)} FROM siem.\"p_c_data_all\""
    if conditions:
        filtered_query += " WHERE " + " AND ".join(conditions)

    if json_conditions:
        filtered_query = f"SELECT * FROM ({filtered_query}) AS filtered_by_columns WHERE " + " AND ".join(json_conditions)

    # Enveloppe uniforme : permet à l'appelant d'ajouter "AND ..." sans avoir à
    # savoir si une clause WHERE existe déjà au niveau supérieur.
    filtered_query = f"SELECT * FROM ({filtered_query}) AS filtered_rows WHERE 1=1"
    return filtered_query, params


def execute_search(filters, where_clause=None, after_eventtime=None, after_id=None, limit=100, db=None):
    """
    Exécute une recherche paginée (par curseur) avec filtres et clause WHERE
    personnalisée dans PostgreSQL.

    Args:
        filters (dict): Dictionnaire des filtres appliqués
        where_clause (str): Clause WHERE SQL personnalisée (optionnel)
        after_eventtime, after_id: position du dernier enregistrement vu (page
            précédente) ; omis pour la première page.
        limit (int): nombre de lignes par page.
        db: session déjà ouverte à réutiliser (ex: UnitOfWork injectée côté
            FastAPI) ; par défaut, la connexion globale poolée.

    Returns:
        dict: detailed_rows (page courante), count_by_type (agrégat non
        borné sur tout le résultat filtré), has_more, next_after_eventtime,
        next_after_id, aggregate_unbounded_warning.
    """
    db = db or get_db_connection()
    try:
        filtered_query, params = build_search_query(filters, where_clause)

        # Page courante : tri stable (eventtime, id) DESC + clause keyset.
        keyset_clause, keyset_params = build_keyset_clause(after_eventtime, after_id)
        detail_query = (
            filtered_query + keyset_clause +
            " ORDER BY eventtime DESC, id DESC LIMIT %s"
        )
        page_results, has_more = fetch_keyset_page(
            lambda fetch_limit: db.execute_query(detail_query, params + keyset_params + [fetch_limit]),
            limit,
        )
        next_after_eventtime, next_after_id = next_cursor(page_results)
        detailed_rows = _rows_to_detailed_dicts(page_results)

        # Agrégat par type d'événement, sur tout le résultat filtré (pas seulement
        # la page) : volontairement non borné par défaut (cf. DEPLOYMENT.md /
        # plan d'architecture) ; l'UI affiche un avertissement si aucun filtre
        # de date n'est appliqué, ce GROUP BY pouvant alors scanner toute la table.
        count_query = f"""
        SELECT COALESCE(name, deviceeventclassid, 'Unknown') AS event_type, COUNT(*) as count
        FROM ({filtered_query}) AS filtered_for_count
        WHERE COALESCE(name, deviceeventclassid, 'Unknown') IS NOT NULL
        GROUP BY COALESCE(name, deviceeventclassid, 'Unknown') ORDER BY count DESC LIMIT 100
        """
        count_results = db.execute_query(count_query, params)
        count_by_type = {row['event_type']: row['count'] for row in count_results}

        result = {
            'count_by_type': count_by_type,
            'detailed_rows': detailed_rows,
            'has_more': has_more,
            'next_after_eventtime': str(next_after_eventtime) if next_after_eventtime is not None else None,
            'next_after_id': next_after_id,
            'aggregate_unbounded_warning': not _has_date_filter(filters, where_clause),
        }

        # Nombre total de pages (COUNT(*) sur le résultat filtré, avec les mêmes
        # filtres/clause WHERE) : calculé uniquement pour la première page de la
        # recherche (pas de curseur), puis mis en cache côté client pour les
        # pages suivantes — évite de refaire ce COUNT(*) à chaque page.
        if after_eventtime is None and after_id is None:
            total_query = f"SELECT COUNT(*) AS total FROM ({filtered_query}) AS filtered_for_total"
            total_row = db.execute_query_single(total_query, params)
            total_count = total_row['total'] if total_row else 0
            result['total_count'] = total_count
            result['total_pages'] = max(1, -(-total_count // limit))

        return result

    except psycopg2.errors.QueryCanceled:
        # Annulée volontairement par l'utilisateur (bouton "Cancel" -> pg_cancel_backend) :
        # à laisser remonter telle quelle, pas de fallback vers des résultats d'exemple.
        logger.info("Recherche annulée par l'utilisateur (pg_cancel_backend)")
        raise
    except Exception as e:
        logger.error(f"Erreur lors de l'exécution de la recherche: {e}")
        # Retourner des résultats d'exemple en cas d'erreur
        sample = get_sample_search_results(db=db)
        sample.update({
            'has_more': False,
            'next_after_eventtime': None,
            'next_after_id': None,
            'aggregate_unbounded_warning': False,
            'total_count': 0,
            'total_pages': 1,
        })
        return sample