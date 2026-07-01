from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from api import router as api_router
from api.db import get_database_settings
from api.dependencies import get_unit_of_work
from api.license import license_manager, require_valid_license
from data.database import get_db_connection
from data.sample_data import get_dashboard_data
from data.unit_of_work import UnitOfWork
from routes.dashboard import _parse_filters_from_request
import json
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title='SIEM Dashboard API',
    version='1.0',
    description='FastAPI industrialisation du SIEM Dashboard avec licence, connexion et dashboard.',
)

app.mount('/static', StaticFiles(directory=BASE_DIR / 'static'), name='static')
app.include_router(api_router)

templates = Jinja2Templates(directory=BASE_DIR / 'templates')


@app.on_event('shutdown')
def shutdown_db_pool():
    """Ferme le pool de connexions PostgreSQL à l'arrêt de l'application."""
    get_db_connection().close_pool()


@app.get('/', response_class=HTMLResponse, dependencies=[Depends(require_valid_license)])
def homepage(request: Request, uow: UnitOfWork = Depends(get_unit_of_work)):
    filters, form_values = _parse_filters_from_request(request.query_params)
    data = get_dashboard_data(filters, db=uow)
    license_info = license_manager.get_license_info() or {
        'is_valid': False,
        'status': 'Aucune licence trouvée',
    }

    events_per_source_raw = data.get('events_per_source', [])

    # Si dict, convertir en liste d'objets
    if isinstance(events_per_source_raw, dict):
        events_per_source_raw = [
            { 'eventtime': '', 'source': k, 'count': v }
            for k, v in events_per_source_raw.items()
        ]

    source_counts = Counter()
    for item in events_per_source_raw:
        src = item.get('source')
        try:
            cnt = int(item.get('count', 0))
        except Exception:
            cnt = 0
        source_counts[src] += cnt

    # Convert datetimes to strings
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

    rendered = templates.env.get_template('index.html').render(
        request=request,
        data=data,
        filters=form_values,
        events_per_source_raw=json.dumps(safe_events_per_source),
        events_per_source_labels=json.dumps(list(source_counts.keys())),
        events_per_source_values=json.dumps(list(source_counts.values())),
        events_per_severity_labels=json.dumps(list(data['events_per_severity'].keys())),
        events_per_severity_values=json.dumps(list(data['events_per_severity'].values())),
        license_info=license_info,
    )
    return HTMLResponse(rendered)


@app.get('/health', response_class=JSONResponse)
def health():
    license_info = license_manager.get_license_info() or {
        'is_valid': False,
        'status': 'Aucune licence trouvée',
    }
    return {
        'status': 'healthy',
        'message': 'SIEM Dashboard is running',
        'license': license_info,
    }


@app.get('/api/db-settings', response_class=JSONResponse)
def api_db_settings():
    return get_database_settings()
