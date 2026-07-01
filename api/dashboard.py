from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from data.sample_data import get_dashboard_data, get_detailed_events
from data.unit_of_work import UnitOfWork
from routes.dashboard import _parse_filters_from_request
from .dependencies import get_unit_of_work
from .license import require_valid_license

router = APIRouter(prefix='/api', tags=['dashboard'])

# Aligné sur api/search.py : plafond serveur indépendant de ce que demande le client.
MAX_PAGE_SIZE = 500


@router.get('/dashboard-data', response_class=JSONResponse, dependencies=[Depends(require_valid_license)])
def dashboard_data(uow: UnitOfWork = Depends(get_unit_of_work)):
    """Endpoint API pour retourner les données du dashboard."""
    return get_dashboard_data(db=uow)


@router.get('/detailed-events', response_class=JSONResponse, dependencies=[Depends(require_valid_license)])
def detailed_events(
    request: Request,
    after_eventtime: Optional[str] = None,
    after_id: Optional[int] = None,
    page_size: int = 50,
    uow: UnitOfWork = Depends(get_unit_of_work),
):
    """Section 4 du dashboard : événements détaillés, paginés par curseur
    (eventtime, id). Absente jusqu'ici côté FastAPI (seule la route Flask
    équivalente, routes/dashboard.py, existait) — donc inatteignable en
    production, qui tourne sur main_fastapi.py."""
    filters, form_values = _parse_filters_from_request(request.query_params)
    if form_values.get('date_range_error'):
        return JSONResponse({'error': form_values['date_range_error']}, status_code=400)

    page_size = max(1, min(page_size, MAX_PAGE_SIZE))
    return get_detailed_events(
        after_eventtime=after_eventtime,
        after_id=after_id,
        page_size=page_size,
        filters=filters,
        db=uow,
    )
