"""Registre en mémoire des requêtes SELECT en cours, pour permettre leur
annulation via pg_cancel_backend : soit une par une (bouton "Cancel" sur une
recherche précise), soit toutes ensemble pour une page donnée (fermeture de
l'onglet/page côté navigateur, voir POST /search/api/cancel-session).

Deux index sont maintenus :
- `_pid_by_request_id` : un request_id (une recherche/un export lancé) -> le
  PID du backend PostgreSQL qui l'exécute.
- `_request_ids_by_session` : un session_id (une page/onglet ouvert côté
  navigateur, stable pour toute sa durée de vie) -> l'ensemble des request_id
  actuellement en cours pour cette page.

Protégé par un verrou car plusieurs requêtes utilisateur concurrentes y
accèdent depuis des threads différents (FastAPI exécute les endpoints
synchrones dans un threadpool)."""

import threading

_lock = threading.Lock()
_pid_by_request_id = {}
_request_ids_by_session = {}


def register(request_id, pid, session_id=None):
    with _lock:
        _pid_by_request_id[request_id] = pid
        if session_id:
            _request_ids_by_session.setdefault(session_id, set()).add(request_id)


def unregister(request_id, session_id=None):
    with _lock:
        _pid_by_request_id.pop(request_id, None)
        if session_id and session_id in _request_ids_by_session:
            _request_ids_by_session[session_id].discard(request_id)
            if not _request_ids_by_session[session_id]:
                del _request_ids_by_session[session_id]


def get_pid(request_id):
    with _lock:
        return _pid_by_request_id.get(request_id)


def get_pids_for_session(session_id):
    """Retourne les PID actuellement en cours pour une page (session_id) donnée."""
    with _lock:
        request_ids = _request_ids_by_session.get(session_id, set())
        return [_pid_by_request_id[rid] for rid in request_ids if rid in _pid_by_request_id]
