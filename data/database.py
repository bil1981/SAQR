"""
Module de connexion à la base de données PostgreSQL.
Ce module gère toutes les interactions avec la base de données.
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import logging
from config import config

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseConnection:
    """Classe pour gérer la connexion à PostgreSQL"""

    def __init__(self):
        self.config = config['default']
        self.connection = None

    def connect(self):
        """Établit la connexion à la base de données"""
        try:
            self.connection = psycopg2.connect(
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                dbname=self.config.DB_NAME,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD
            )
            logger.info(f"Connexion établie à PostgreSQL: {self.config.DB_HOST}:{self.config.DB_PORT}/{self.config.DB_NAME}")
            return self.connection
        except Exception as e:
            logger.error(f"Erreur de connexion à PostgreSQL: {e}")
            raise

    def disconnect(self):
        """Ferme la connexion à la base de données"""
        if self.connection:
            self.connection.close()
            self.connection = None
            logger.info("Connexion PostgreSQL fermée")

    def is_connected(self):
        """Vérifie si la connexion est active"""
        if not self.connection:
            return False
        try:
            # Test de connexion simple
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            return True
        except Exception:
            return False

    def ensure_connection(self):
        """S'assure qu'une connexion valide est disponible"""
        if not self.is_connected():
            self.disconnect()  # Ferme l'ancienne connexion si elle existe
            self.connect()

    def execute_query(self, query, params=None):
        """Exécute une requête SELECT et retourne les résultats"""
        try:
            self.ensure_connection()

            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params or ())
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise

    def execute_query_single(self, query, params=None):
        """Exécute une requête et retourne un seul résultat"""
        try:
            self.ensure_connection()

            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params or ())
                result = cursor.fetchone()
                return dict(result) if result else None
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise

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

# Instance globale de connexion
db = DatabaseConnection()

def get_db_connection():
    """Retourne l'instance de connexion à la base de données"""
    return db
