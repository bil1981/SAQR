import os
from pathlib import Path
from typing import Optional

import psycopg2
from dotenv import load_dotenv, set_key
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / '.env'
load_dotenv(ENV_PATH, override=True)

router = APIRouter(prefix='/api/db', tags=['database'])


class DbTestRequest(BaseModel):
    host: Optional[str] = Field(None, description='Hôte PostgreSQL')
    port: Optional[str] = Field(None, description='Port PostgreSQL')
    dbname: Optional[str] = Field(None, description='Nom de la base')
    user: Optional[str] = Field(None, description='Utilisateur PostgreSQL')
    password: Optional[str] = Field(None, description='Mot de passe PostgreSQL')


class DbSettingsUpdateRequest(BaseModel):
    host: Optional[str] = Field(None, description='Hôte PostgreSQL')
    port: Optional[str] = Field(None, description='Port PostgreSQL')
    dbname: Optional[str] = Field(None, description='Nom de la base')
    user: Optional[str] = Field(None, description='Utilisateur PostgreSQL')
    password: Optional[str] = Field(None, description='Mot de passe PostgreSQL')
    db_schema: Optional[str] = Field(None, description='Schéma PostgreSQL')
    table: Optional[str] = Field(None, description='Table SQL')


def get_database_settings() -> dict:
    return {
        'host': os.environ.get('DB_HOST', 'localhost'),
        'port': os.environ.get('DB_PORT', '5432'),
        'dbname': os.environ.get('DB_NAME', 'db_poc_sakar'),
        'user': os.environ.get('DB_USER', 'postgres'),
        'schema': os.environ.get('DB_SCHEMA', 'public'),
        'table': os.environ.get('DB_TABLE', 'p_c_data_all'),
    }


def _write_env_value(key: str, value: str) -> None:
    if not ENV_PATH.exists():
        ENV_PATH.write_text('')
    set_key(str(ENV_PATH), key, value)
    os.environ[key] = value


def _build_connection_params(payload: Optional[DbTestRequest] = None) -> dict:
    settings = get_database_settings()
    return {
        'host': payload.host or settings['host'],
        'port': payload.port or settings['port'],
        'dbname': payload.dbname or settings['dbname'],
        'user': payload.user or settings['user'],
        'password': payload.password or settings['password'],
    }


def test_connection(params: Optional[DbTestRequest] = None) -> dict:
    connection_params = _build_connection_params(params)
    connection = None
    try:
        connection = psycopg2.connect(
            host=connection_params['host'],
            port=connection_params['port'],
            dbname=connection_params['dbname'],
            user=connection_params['user'],
            password=connection_params['password'],
            connect_timeout=5,
        )

        return {
            'connected': True,
            'host': connection_params['host'],
            'port': connection_params['port'],
            'dbname': connection_params['dbname'],
            'user': connection_params['user'],
            'message': 'Connexion PostgreSQL réussie',
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                'connected': False,
                'message': f'Erreur de connexion PostgreSQL: {exc}',
                'host': connection_params['host'],
                'port': connection_params['port'],
                'dbname': connection_params['dbname'],
                'user': connection_params['user'],
            },
        )
    finally:
        if connection is not None:
            connection.close()


@router.get('/settings', response_class=JSONResponse)
def api_db_settings():
    return get_database_settings()


@router.post('/test', response_class=JSONResponse)
def api_db_test(payload: Optional[DbTestRequest] = None):
    return test_connection(payload)


@router.post('/settings', response_class=JSONResponse)
def api_db_update_settings(payload: DbSettingsUpdateRequest):
    updates = {}
    fields_map = {
        'host': 'DB_HOST',
        'port': 'DB_PORT',
        'dbname': 'DB_NAME',
        'user': 'DB_USER',
        'password': 'DB_PASSWORD',
        'db_schema': 'DB_SCHEMA',
        'table': 'DB_TABLE',
    }

    for field_name, env_key in fields_map.items():
        value = getattr(payload, field_name)
        if value is not None:
            _write_env_value(env_key, str(value))
            updates[env_key] = value

    if not updates:
        raise HTTPException(status_code=400, detail='Aucun paramètre de connexion fourni')

    return {'updated': updates, 'settings': get_database_settings()}
