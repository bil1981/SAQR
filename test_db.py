#pip install psycopg2-binary
#========test 1  bdd ========
from data.database import get_db_connection

db = get_db_connection()
try:
    conn = db.connect()
    print('CONNECT_OK', conn.status)
    db.disconnect()
except Exception as e:
    print('CONNECT_ERROR', e)
    
#========test 2  bdd ========

#pip install psycopg2-binary
import psycopg2

# Configuration
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "db_poc_sakar"
DB_USER = "postgres"
DB_PASSWORD = "sakar"

try:
    # Connexion
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )
    
    print("✅ Connexion réussie !")

    # Test simple
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()

    print("📊 Version PostgreSQL :", version)

    cursor.close()
    conn.close()

except Exception as e:
    print("❌ Erreur de connexion :")
    print(e)
