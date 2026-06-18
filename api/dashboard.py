from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from data.sample_data import get_dashboard_data
from .license import require_valid_license

router = APIRouter(prefix='/api', tags=['dashboard'])

@router.get('/dashboard-data', response_class=JSONResponse, dependencies=[Depends(require_valid_license)])
def dashboard_data():
    """Endpoint API pour retourner les données du dashboard."""
    return get_dashboard_data()
