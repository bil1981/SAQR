from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from search.search_data import execute_search, get_sample_search_results, get_search_fields

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=BASE_DIR / 'templates')

router = APIRouter(prefix='/search', tags=['search'])

class SearchPayload(BaseModel):
    filters: Optional[Dict[str, Any]] = None
    where_clause: Optional[str] = None


@router.get('/', response_class=HTMLResponse)
def search_page(request: Request):
    """Page de recherche avancée."""
    fields = get_search_fields()
    rendered = templates.env.get_template('search.html').render(
        request=request,
        fields=fields,
    )
    return HTMLResponse(rendered)


@router.get('/api/fields', response_class=JSONResponse)
def get_fields():
    """Retourne la liste des champs de recherche disponibles."""
    fields = get_search_fields()
    return {'fields': fields}


@router.post('/api/search', response_class=JSONResponse)
def search(payload: SearchPayload = Body(...)):
    """Exécute une recherche avec filtres et clause SQL personnalisée."""
    results = execute_search(payload.filters or {}, payload.where_clause)
    return results


@router.get('/api/sample-results', response_class=JSONResponse)
def sample_results():
    """Retourne des résultats de recherche d'exemple."""
    return get_sample_search_results()
