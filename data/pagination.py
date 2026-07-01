"""
Pagination par curseur (keyset) pour siem.p_c_data_all.

Sur une table de plusieurs milliards de lignes, OFFSET et COUNT(*) coûtent
O(n) : Postgres doit scanner/compter toutes les lignes précédentes à chaque
page. Le keyset évite ça en filtrant directement sur la position du dernier
enregistrement vu (eventtime, id), avec un index sur ces deux colonnes.

Important : (eventtime, id) doit servir de repère unique pour que le keyset
ne perde jamais de ligne. La table siem.p_c_data_all n'a aujourd'hui aucune
contrainte (ni clé primaire, ni index, vérifié via information_schema /
pg_indexes) : rien n'empêche deux lignes de partager exactement le même
(eventtime, id). `fetch_keyset_page` se protège de ce cas (sans quoi une ligne
pourrait être silencieusement sautée si la frontière de page tombe au milieu
d'un groupe de lignes identiques) ; à terme, garantir l'unicité de `id` côté
base (contrainte UNIQUE) rendrait cette protection inutile.
"""

import logging

logger = logging.getLogger(__name__)

# Nombre de fois où l'on accepte de doubler la taille de la requête pour
# absorber un groupe de lignes partageant le même (eventtime, id) à la
# frontière de page, avant d'abandonner et de couper malgré tout.
MAX_TIE_EXPANSION_ROUNDS = 5


def build_keyset_clause(after_eventtime, after_id):
    """Retourne (sql_fragment, params) pour filtrer une page triée par
    (eventtime DESC, id DESC) à partir du curseur (after_eventtime, after_id).

    `sql_fragment` est vide pour la première page (curseur absent), ou
    ' AND (eventtime, id) < (%s, %s)' pour les pages suivantes (à ajouter à la
    clause WHERE existante)."""
    if after_eventtime is not None and after_id is not None:
        return ' AND (eventtime, id) < (%s, %s)', [after_eventtime, after_id]
    return '', []


def fetch_keyset_page(fetch, limit, eventtime_key='eventtime', id_key='id'):
    """Récupère une page d'au moins `limit` lignes via `fetch(fetch_limit)`
    (qui doit exécuter la requête keyset avec ce LIMIT et retourner les lignes
    triées par (eventtime DESC, id DESC)), en garantissant qu'aucune ligne
    n'est coupée au milieu d'un groupe partageant le même (eventtime, id) :
    la page est étendue au-delà de `limit` pour absorber tout le groupe en
    cours à la frontière, plutôt que d'en perdre une partie.

    Si ce groupe dépasse la fenêtre récupérée, la requête est réessayée avec
    un LIMIT plus grand (doublé à chaque tentative, jusqu'à
    MAX_TIE_EXPANSION_ROUNDS) avant d'abandonner. Retourne (page, has_more)."""
    fetch_limit = limit + 1
    for _ in range(MAX_TIE_EXPANSION_ROUNDS):
        rows = fetch(fetch_limit)
        if len(rows) <= limit:
            # Fin du résultat atteinte : aucune ligne au-delà, rien à perdre.
            return rows, False

        boundary = (rows[limit - 1].get(eventtime_key), rows[limit - 1].get(id_key))
        cutoff = limit
        while cutoff < len(rows) and (rows[cutoff].get(eventtime_key), rows[cutoff].get(id_key)) == boundary:
            cutoff += 1

        if cutoff < len(rows):
            # Le groupe de lignes identiques à la frontière tient dans la fenêtre récupérée.
            return rows[:cutoff], True

        if len(rows) < fetch_limit:
            # Tout le reste du résultat partage ce repère ET c'est la fin de la
            # table/du filtre : on peut tout renvoyer sans rien perdre.
            return rows, False

        fetch_limit *= 2

    logger.warning(
        "Pagination keyset : groupe de lignes partageant (eventtime, id)=%s plus "
        "grand que %d lignes ; page coupée malgré tout (id n'est probablement pas "
        "unique sur siem.p_c_data_all).", boundary, fetch_limit
    )
    return rows[:limit], True


def next_cursor(page, eventtime_key='eventtime', id_key='id'):
    """Retourne (next_after_eventtime, next_after_id) à partir de la dernière
    ligne de la page courante, ou (None, None) si la page est vide."""
    if not page:
        return None, None
    last = page[-1]
    return last.get(eventtime_key), last.get(id_key)
