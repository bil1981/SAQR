from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from license_manager import LicenseManager

BASE_DIR = Path(__file__).resolve().parent.parent
license_manager = LicenseManager(app_dir=BASE_DIR)
router = APIRouter(prefix='/api/license', tags=['license'])


class LicenseKeyRequest(BaseModel):
    license_key: str = Field(..., description='Clé de licence à vérifier')


class LicenseActivationRequest(BaseModel):
    license_key: str = Field(..., description='Clé de licence à activer')
    client_name: Optional[str] = Field(None, description='Nom du client')
    days_valid: Optional[int] = Field(365, description='Durée de validité en jours (0 = illimitée)')
    issued_date: Optional[str] = Field(None, description="Date d'émission ISO8601")
    expiration_date: Optional[str] = Field(None, description="Date d'expiration ISO8601")
    version: Optional[str] = Field('1.0', description='Version de licence')


def require_valid_license() -> bool:
    is_valid, message = license_manager.is_license_valid()
    if not is_valid:
        raise HTTPException(
            status_code=403,
            detail={'license_valid': False, 'message': message},
        )
    return True


def _parse_date(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value).isoformat()
    except ValueError:
        raise HTTPException(status_code=400, detail=f'Date invalide: {value}')


@router.get('/status', response_class=JSONResponse)
def license_status():
    info = license_manager.get_license_info()
    if info is None:
        raise HTTPException(status_code=404, detail='Aucune licence disponible')
    return info


@router.get('/info', response_class=JSONResponse)
def license_info():
    return license_status()


@router.post('/validate', response_class=JSONResponse)
def validate_license(payload: LicenseKeyRequest):
    is_valid, message = license_manager.validate_license_key(payload.license_key)
    return {
        'license_key': payload.license_key,
        'license_valid': is_valid,
        'message': message,
    }


@router.post('/activate', response_class=JSONResponse)
def activate_license(payload: LicenseActivationRequest):
    issued_date = _parse_date(payload.issued_date) or datetime.now().isoformat()
    expiration_date = _parse_date(payload.expiration_date)
    if not expiration_date and payload.days_valid and payload.days_valid > 0:
        expiration_date = (datetime.now() + timedelta(days=payload.days_valid)).isoformat()

    license_data = {
        'license_key': payload.license_key.strip().upper(),
        'client_name': payload.client_name or 'Standard',
        'issued_date': issued_date,
        'expiration_date': expiration_date,
        'days_valid': payload.days_valid,
        'version': payload.version,
    }

    if not license_manager.save_license(license_data):
        raise HTTPException(status_code=500, detail='Impossible de sauvegarder la licence')

    return {
        'license_valid': True,
        'message': 'Licence activée avec succès',
        'license': license_data,
    }


@router.delete('/remove', response_class=JSONResponse)
def remove_license():
    success = license_manager.remove_license()
    if not success:
        raise HTTPException(status_code=500, detail='Impossible de supprimer le fichier de licence')
    return {'removed': True, 'message': 'Licence supprimée'}
