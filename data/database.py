"""
Module de connexion à la base de données PostgreSQL.
Ce module gère toutes les interactions avec la base de données.

Les connexions sont gérées via un pool (psycopg2.pool.ThreadedConnectionPool),
partagé par les deux serveurs de l'application (Flask et FastAPI). Chaque
requête SQL emprunte une connexion au pool, l'utilise via un bloc `with`
(curseur fermé explicitement) puis la restitue au pool dans un bloc `finally`,
même si une exception survient pendant l'exécution. Une connexion devenue
invalide (ex: socket cassé) est fermée et écartée du pool plutôt que d'y être
remise.
"""

import atexit
import os
import threading
import uuid
from contextlib import contextmanager

import psycopg2
from psycopg2 import pool as psycopg2_pool
from psycopg2.extras import RealDictCursor
import logging
from config import config

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Classe pour gérer les connexions à PostgreSQL via un pool."""

    def __init__(self, minconn=1, maxconn=10):
        self.config = config['default']
        self._minconn = int(os.environ.get('DB_POOL_MIN_CONN', minconn))
        self._maxconn = int(os.environ.get('DB_POOL_MAX_CONN', maxconn))
        self._pool = None
        self._pool_lock = threading.Lock()
        self._adhoc_connection = None

    def _get_pool(self):
        """Crée le pool de connexions au premier besoin (lazy, thread-safe)."""
        if self._pool is None:
            with self._pool_lock:
                if self._pool is None:
                    self._pool = psycopg2_pool.ThreadedConnectionPool(
                        self._minconn,
                        self._maxconn,
                        host=self.config.DB_HOST,
                        port=self.config.DB_PORT,
                        dbname=self.config.DB_NAME,
                        user=self.config.DB_USER,
                        password=self.config.DB_PASSWORD,
                    )
                    logger.info(
                        f"Pool PostgreSQL initialisé ({self._minconn}-{self._maxconn} connexions): "
                        f"{self.config.DB_HOST}:{self.config.DB_PORT}/{self.config.DB_NAME}"
                    )
        return self._pool

    def acquire_connection(self):
        """Emprunte une connexion brute au pool. À restituer explicitement via
        release_connection(). Permet de partager une même connexion entre
        plusieurs requêtes SQL d'une même unité de travail (voir UnitOfWork)."""
        pool = self._get_pool()
        conn = pool.getconn()
        conn.autocommit = True
        return conn

    def release_connection(self, conn, broken=False):
        """Restitue une connexion au pool, ou la ferme si elle est invalide
        (ex: connexion cassée détectée via psycopg2.OperationalError/InterfaceError)."""
        pool = self._get_pool()
        pool.putconn(conn, close=broken or bool(conn.closed))

    @contextmanager
    def _connection(self):
        """Emprunte une connexion au pool et la restitue toujours (ou la ferme
        si elle est devenue invalide), même en cas d'erreur pendant son usage."""
        conn = self.acquire_connection()
        broken = False
        try:
            yield conn
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            # Connexion probablement cassée (réseau, serveur redémarré...) : à écarter du pool.
            broken = True
            raise
        finally:
            self.release_connection(conn, broken=broken)

    @contextmanager
    def _cursor(self, cursor_factory=RealDictCursor):
        """Ouvre un curseur sur une connexion du pool ; le curseur est toujours
        fermé (bloc `with`), et la connexion toujours restituée au pool."""
        with self._connection() as conn:
            with conn.cursor(cursor_factory=cursor_factory) as cursor:
                yield cursor

    def execute_query(self, query, params=None):
        """Exécute une requête SELECT et retourne les résultats"""
        try:
            with self._cursor() as cursor:
                cursor.execute(query, params or ())
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise

    def execute_query_single(self, query, params=None):
        """Exécute une requête et retourne un seul résultat"""
        try:
            with self._cursor() as cursor:
                cursor.execute(query, params or ())
                result = cursor.fetchone()
                return dict(result) if result else None
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise

    def stream_query(self, query, params=None, itersize=2000, on_connect=None):
        """Exécute une requête SELECT et produit les lignes par lots via un
        curseur serveur (nommé), sans jamais charger tout le résultat en
        mémoire — utilisé pour les exports sur de gros volumes.

        `on_connect` (optionnel) : callback appelé avec le PID du backend
        PostgreSQL juste après l'emprunt de la connexion, avant l'exécution de
        la requête — permet à l'appelant d'enregistrer ce PID (data.
        query_registry) pour pouvoir annuler le streaming via pg_cancel_backend.

        Un curseur serveur nommé psycopg2 exige une transaction explicite :
        la connexion est temporairement basculée en autocommit=False pour la
        durée de l'itération, puis restaurée avant d'être rendue au pool."""
        with self._connection() as conn:
            if on_connect:
                on_connect(conn.get_backend_pid())
            previous_autocommit = conn.autocommit
            conn.autocommit = False
            try:
                with conn.cursor(name=f'stream_{uuid.uuid4().hex}', cursor_factory=RealDictCursor) as cursor:
                    cursor.itersize = itersize
                    cursor.execute(query, params or ())
                    while True:
                        rows = cursor.fetchmany(itersize)
                        if not rows:
                            break
                        for row in rows:
                            yield dict(row)
                conn.commit()
            except Exception as e:
                conn.rollback()
                logger.error(f"Erreur lors du streaming de la requête: {e}")
                raise
            finally:
                conn.autocommit = previous_autocommit

    def get_table_columns(self, table_name=None):
        """Récupère les colonnes d'une table"""
        table = table_name or self.config.DB_TABLE
        query = """
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position
        """
        return self.execute_query(query, (self.config.DB_SCHEMA, table))

    def close_pool(self):
        """Ferme toutes les connexions du pool (à appeler à l'arrêt de l'application)."""
        with self._pool_lock:
            if self._pool is not None:
                self._pool.closeall()
                self._pool = None
                logger.info("Pool de connexions PostgreSQL fermé")

    # --- Connexion ad-hoc (hors pool), conservée pour des tests de connectivité ponctuels ---

    def connect(self):
        """Ouvre une connexion ad-hoc hors pool (ex: test de connectivité)."""
        conn = psycopg2.connect(
            host=self.config.DB_HOST,
            port=self.config.DB_PORT,
            dbname=self.config.DB_NAME,
            user=self.config.DB_USER,
            password=self.config.DB_PASSWORD,
        )
        self._adhoc_connection = conn
        logger.info(
            f"Connexion ad-hoc établie à PostgreSQL: {self.config.DB_HOST}:{self.config.DB_PORT}/{self.config.DB_NAME}"
        )
        return conn

    def disconnect(self):
        """Ferme la connexion ad-hoc ouverte par connect()."""
        if self._adhoc_connection is not None:
            self._adhoc_connection.close()
            self._adhoc_connection = None
            logger.info("Connexion ad-hoc PostgreSQL fermée")


# Instance globale de connexion (pool partagé par Flask et FastAPI)
db = DatabaseConnection()
atexit.register(db.close_pool)

def get_db_connection():
    """Retourne l'instance de connexion à la base de données"""
    return db
