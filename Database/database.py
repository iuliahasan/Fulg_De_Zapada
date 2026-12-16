import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "Web" / "fulg.db"

def init_pool():
    conn = get_connection()

    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS Utilizatori (
                userId INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                current_level TEXT DEFAULT 'beginner',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                xp INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                last_active TEXT
            );
            
            CREATE TABLE IF NOT EXISTS Discutii (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT 'Conversație nouă',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS Conversatii (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discutie_id INTEGER REFERENCES Discutii(id) ON DELETE CASCADE,
                username TEXT NOT NULL,
                mode TEXT NOT NULL DEFAULT 'research',
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                payload TEXT,
                rating INTEGER,
                quiz_done INTEGER DEFAULT 0,
                time TEXT DEFAULT CURRENT_TIMESTAMP
            );
            
            CREATE TABLE IF NOT EXISTS Study_Modules (
                module_id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT,
                title TEXT,
                difficulty INTEGER,
                duration_minutes INTEGER
            );
            """
        )
        conn.commit()
    finally:
        release_connection(conn)

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def release_connection(connection):
    if connection:
        connection.close()

def close_pool():
    print("Pool inchis cu succes")