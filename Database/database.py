import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT") or 1521)

def init_pool():
    oracledb.create_pool(
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        min=1,
        max=10,
        pool_alias="new_pool"
    )

def get_connection():
    return oracledb.connect(pool_alias="new_pool")

def release_connection(connection):
    if connection:
        connection.close()

def close_pool():
    try:
        pool = oracledb.get_pool("new_pool")

        if pool:
            pool.close()
            print("Pool inchis cu succes")
    except oracledb.Error:
        pass

def seed_study_modules():
    """Populează tabela Study_Modules cu date inițiale dacă aceasta este goală."""
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM study_modules")
        count = cursor.fetchone()[0]

        if count == 0:
            modules = [
                ('python', 'Sintaxa de baza si Variabile', 2, 20),
                ('python', 'Liste, Dictionare si Functii', 4, 30),
                ('python', 'Programare Orientata pe Obiecte (OOP)', 6, 45),
                ('sql', 'Interogari SELECT si Filtrare WHERE', 2, 20),
                ('sql', 'JOIN-uri si Subinterogari', 5, 35),
                ('oracle', 'Optimizare Index si Tranzactii Oracle', 8, 50),
                ('algoritmi', 'Introducere in Algoritmi Genetici', 7, 45)
            ]

            cursor.executemany(
                """INSERT INTO study_modules (topic, title, difficulty, duration_minutes) 
                   VALUES (:1, :2, :3, :4)""",
                modules
            )

        connection.commit()
        print("[SYSTEM]: Tabela study_modules a fost populată automat.")

    finally:
        cursor.close()
        connection.close()