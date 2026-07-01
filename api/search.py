import csv
import psycopg2
from io import StringIO
from fastapi.responses import StreamingResponse

from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from data import query_registry
from data.database import get_db_connection
from data.unit_of_work import UnitOfWork
from search.search_data import (
    DETAILED_COLUMNS,
    build_search_query,
    execute_search,
    get_column_sample_values,
    get_fields_by_deviceproduct,
    get_sample_search_results,
    get_search_fields,
)

from .dependencies import get_unit_of_work

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=BASE_DIR / 'templates')

router = APIRouter(prefix='/search', tags=['search'])

# Plafond serveur sur la taille de page, indépendant de ce que demande le
# client : évite qu'un appel direct à l'API ne redemande une page de la
# taille de toute la table.
MAX_PAGE_SIZE = 500


class SearchPayload(BaseModel):
    filters: Optional[Dict[str, Any]] = None
    where_clause: Optional[str] = None
    after_eventtime: Optional[str] = Field(None, description='Curseur : eventtime de la dernière ligne vue (page précédente)')
    after_id: Optional[int] = Field(None, description='Curseur : id de la dernière ligne vue (page précédente)')
    limit: int = Field(100, gt=0, le=MAX_PAGE_SIZE, description='Taille de page (max 500)')
    request_id: Optional[str] = Field(None, description="Identifiant généré côté client, permettant d'annuler cette recherche via /api/cancel")
    session_id: Optional[str] = Field(None, description="Identifiant de la page/onglet ayant lancé cette recherche, permettant de tout annuler via /api/cancel-session (fermeture de la page)")


class CancelPayload(BaseModel):
    request_id: str


class CancelSessionPayload(BaseModel):
    session_id: str


@router.get('/', response_class=HTMLResponse)
def search_page(request: Request, uow: UnitOfWork = Depends(get_unit_of_work)):
    """Page de recherche avancée."""
    fields = get_search_fields(db=uow)
    rendered = templates.env.get_template('search.html').render(
        request=request,
        fields=fields,
    )
    return HTMLResponse(rendered)


@router.get('/temporaire', response_class=HTMLResponse)
def search_page_temporaire(request: Request, uow: UnitOfWork = Depends(get_unit_of_work)):
    """Page de recherche avancée (copie temporaire)."""
    fields = get_search_fields(db=uow)
    rendered = templates.env.get_template('search_temporaire.html').render(
        request=request,
        fields=fields,
    )
    return HTMLResponse(rendered)


@router.get('/api/fields', response_class=JSONResponse)
def get_fields(uow: UnitOfWork = Depends(get_unit_of_work)):
    """Retourne la liste des champs de recherche disponibles."""
    fields = get_search_fields(db=uow)
    return {'fields': fields}


@router.post('/api/search', response_class=JSONResponse)
def search(payload: SearchPayload = Body(...), uow: UnitOfWork = Depends(get_unit_of_work)):
    """Exécute une recherche paginée (par curseur) avec filtres et clause SQL personnalisée.

    Si `request_id` est fourni, le PID du backend PostgreSQL exécutant cette
    requête est enregistré (data.query_registry) pendant toute sa durée, ce qui
    permet de l'annuler via POST /api/cancel (bouton "Cancel" côté UI) ou, si
    `session_id` est aussi fourni, via POST /api/cancel-session (fermeture de
    la page)."""
    if payload.request_id:
        query_registry.register(payload.request_id, uow.backend_pid, session_id=payload.session_id)
    try:
        results = execute_search(
            payload.filters or {},
            payload.where_clause,
            after_eventtime=payload.after_eventtime,
            after_id=payload.after_id,
            limit=payload.limit,
            db=uow,
        )
        return results
    except psycopg2.errors.QueryCanceled:
        return JSONResponse(status_code=499, content={'cancelled': True, 'detail': 'Recherche annulée'})
    finally:
        if payload.request_id:
            query_registry.unregister(payload.request_id, session_id=payload.session_id)


@router.post('/api/cancel', response_class=JSONResponse)
def cancel_search(payload: CancelPayload = Body(...)):
    """Annule (kill) la requête SQL en cours associée à ce request_id, via
    pg_cancel_backend (envoie SIGINT au backend PostgreSQL concerné, sans
    fermer la connexion)."""
    pid = query_registry.get_pid(payload.request_id)
    if pid is None:
        return {'cancelled': False, 'detail': 'Aucune recherche en cours pour cet identifiant'}
    db = get_db_connection()
    result = db.execute_query_single("SELECT pg_cancel_backend(%s) AS cancelled", [pid])
    return {'cancelled': bool(result and result.get('cancelled'))}


@router.post('/api/cancel-session', response_class=JSONResponse)
def cancel_session(payload: CancelSessionPayload = Body(...)):
    """Annule (kill) toutes les requêtes SQL en cours associées à cette page
    (session_id), via pg_cancel_backend sur chaque PID enregistré.

    Appelé par le navigateur via navigator.sendBeacon() à la fermeture de la
    page (event 'pagehide') : doit donc rester tolérant à un corps de requête
    minimal et ne jamais dépendre d'une réponse lue côté client."""
    pids = query_registry.get_pids_for_session(payload.session_id)
    if not pids:
        return {'cancelled_count': 0}
    db = get_db_connection()
    cancelled_count = 0
    for pid in pids:
        result = db.execute_query_single("SELECT pg_cancel_backend(%s) AS cancelled", [pid])
        if result and result.get('cancelled'):
            cancelled_count += 1
    return {'cancelled_count': cancelled_count}


@router.get('/api/sample-results', response_class=JSONResponse)
def sample_results(uow: UnitOfWork = Depends(get_unit_of_work)):
    """Retourne des résultats de recherche d'exemple."""
    return get_sample_search_results(db=uow)


@router.get('/api/column-values', response_class=JSONResponse)
def column_values(column: str = '', uow: UnitOfWork = Depends(get_unit_of_work)):
    """Retourne jusqu'à 3 exemples de valeurs pour une colonne donnée."""
    values = get_column_sample_values(column, db=uow)
    return {'column': column, 'values': values}


@router.get('/api/fields-by-product', response_class=JSONResponse)
def fields_by_product(uow: UnitOfWork = Depends(get_unit_of_work)):
    """Retourne, pour chaque deviceproduct, la liste de ses colonnes existantes (siem.fields_all)."""
    return {'fields_by_product': get_fields_by_deviceproduct(db=uow)}


def _stream_csv_chunks(query, params, request_id=None, session_id=None, batch_size=500):
    """Génère le CSV par lots de `batch_size` lignes, en streamant les lignes
    depuis la base via un curseur serveur (data.database.DatabaseConnection.
    stream_query) — jamais toutes les lignes en mémoire en même temps, même
    si le résultat filtré contient des millions de lignes.

    Utilise délibérément la connexion poolée globale (pas l'UnitOfWork injectée
    par requête) : celle-ci serait restituée au pool dès la sortie du handler,
    avant que Starlette ait fini de consommer ce générateur (cf. data/
    unit_of_work.py::UnitOfWork.stream_query)."""
    yield "\ufeff"  # BOM UTF-8 : Excel affiche correctement les accents (é, è, à...)
    buffer = StringIO()
    writer = csv.writer(buffer, delimiter=';')  # ';' : délimiteur attendu par Excel FR
    writer.writerow(DETAILED_COLUMNS)

    db = get_db_connection()
    rows_in_batch = 0

    def on_connect(pid):
        if request_id:
            query_registry.register(request_id, pid, session_id=session_id)

    try:
        for row in db.stream_query(query, params, on_connect=on_connect):
            writer.writerow([row.get(col) for col in DETAILED_COLUMNS])
            rows_in_batch += 1
            if rows_in_batch >= batch_size:
                yield buffer.getvalue()
                buffer.seek(0)
                buffer.truncate(0)
                rows_in_batch = 0

        if rows_in_batch:
            yield buffer.getvalue()
    finally:
        if request_id:
            query_registry.unregister(request_id, session_id=session_id)


@router.post('/api/export-logs-csv')
def export_logs_csv(payload: SearchPayload = Body(...)):
    """Exporte en CSV toutes les lignes correspondant au filtre/clause WHERE,
    streamées depuis la base (pas de pagination ici : c'est un export complet,
    mais sans jamais charger tout le résultat en mémoire côté API).

    Si `request_id`/`session_id` sont fournis, le PID du backend PostgreSQL est
    enregistré pendant toute la durée du streaming (voir _stream_csv_chunks),
    ce qui permet d'annuler cet export via /api/cancel ou /api/cancel-session."""
    filtered_query, params = build_search_query(payload.filters or {}, payload.where_clause)
    export_query = filtered_query + " ORDER BY eventtime DESC, id DESC"

    return StreamingResponse(
        _stream_csv_chunks(export_query, params, request_id=payload.request_id, session_id=payload.session_id),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=siem_export.csv"}
    )
