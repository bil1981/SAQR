"""
Unit of Work pour les sessions de base de données côté FastAPI.

Une UnitOfWork encapsule UNE connexion emprunté au pool partagé
(data.database.db), réutilisée pour toutes les requêtes SQL exécutées pendant
le traitement d'une requête HTTP (au lieu d'emprunter/restituer une connexion
différente à chaque appel). Elle est conçue pour être injectée par requête via
FastAPI (Depends(get_unit_of_work), voir api/dependencies.py) : une nouvelle
instance est créée pour chaque requête, ce qui isole complètement les sessions
de base de données entre utilisateurs concurrents. La connexion est toujours
restituée au pool en sortie (ou fermée si elle est devenue invalide), même si
une exception survient pendant le traitement.
"""

import logging
import uuid

import psycopg2
from psycopg2.extras import RealDictCursor

from data.database import get_db_connection

logger = logging.getLogger(__name__)


class UnitOfWork:
    """Une session de base de données (une connexion) partagée par toutes les
    requêtes SQL d'une même unité de travail (typiquement une requête HTTP)."""

    def __init__(self):
        self._db = get_db_connection()
        self._conn = None

    def __enter__(self):
        self._conn = self._db.acquire_connection()
        return self

    def __exit__(self, exc_type, exc, tb):
        broken = exc_type is not None and issubclass(
            exc_type, (psycopg2.OperationalError, psycopg2.InterfaceError)
        )
        self._db.release_connection(self._conn, broken=broken)
        self._conn = None
        return False

    @property
    def backend_pid(self):
        """PID du backend PostgreSQL de la connexion de cette UnitOfWork, utilisé
        pour annuler une requête en cours via pg_cancel_backend (voir
        data.query_registry et api.search.cancel_search)."""
        return self._conn.get_backend_pid()

    def execute_query(self, query, params=None):
        """Exécute une requête SELECT et retourne les résultats."""
        try:
            with self._conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params or ())
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise

    def execute_query_single(self, query, params=None):
        """Exécute une requête et retourne un seul résultat (ou None)."""
        try:
            with self._conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params or ())
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise

    def stream_query(self, query, params=None, itersize=2000):
        """Exécute une requête SELECT et produit les lignes par lots via un
        curseur serveur (nommé), sans charger tout le résultat en mémoire —
        utilisé pour les exports sur de gros volumes.

        Un curseur serveur nommé exige une transaction explicite : la
        connexion de cette UnitOfWork est temporairement basculée en
        autocommit=False pour la durée de l'itération, puis restaurée.

        Attention : la connexion de cette UnitOfWork est restituée au pool
        dès la sortie du handler FastAPI (fin du `with` de
        api.dependencies.get_unit_of_work), avant que Starlette ait fini de
        consommer un StreamingResponse. Pour streamer une réponse HTTP,
        utiliser plutôt data.database.get_db_connection().stream_query(...),
        dont la connexion reste ouverte pendant toute la durée du générateur."""
        previous_autocommit = self._conn.autocommit
        self._conn.autocommit = False
        try:
            with self._conn.cursor(name=f'stream_{uuid.uuid4().hex}', cursor_factory=RealDictCursor) as cursor:
                cursor.itersize = itersize
                cursor.execute(query, params or ())
                while True:
                    rows = cursor.fetchmany(itersize)
                    if not rows:
                        break
                    for row in rows:
                        yield dict(row)
            self._conn.commit()
        except Exception as e:
            self._conn.rollback()
            logger.error(f"Erreur lors du streaming de la requête: {e}")
            raise
        finally:
            self._conn.autocommit = previous_autocommit
