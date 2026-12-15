import os
import sqlite3
import threading
from dotenv import load_dotenv
from Database.database import get_connection

load_dotenv()

SQLITE_DB_PATH = os.path.join("Web", "fulg.db")

def sync_sqlite_to_oracle():
    if not os.path.exists(SQLITE_DB_PATH):
        return

    sqlite_conn = None
    oracle_conn = None

    try:
        sqlite_conn = sqlite3.connect(f"file:{SQLITE_DB_PATH}?mode=ro", uri=True)
        sqlite_conn.row_factory = sqlite3.Row
        s_cursor = sqlite_conn.cursor()
        oracle_conn = get_connection()
        o_cursor = oracle_conn.cursor()
        s_cursor.execute("SELECT username, password, current_level FROM Utilizatori")

        for user in s_cursor.fetchall():
            o_cursor.execute(
                "SELECT COUNT(*) FROM Utilizatori WHERE username = :1",
                [user["username"]]
            )

            if o_cursor.fetchone()[0] == 0:
                o_cursor.execute(
                    """INSERT INTO Utilizatori (username, password, level_name, created_at) 
                       VALUES (:1, :2, :3, CURRENT_TIMESTAMP)""",
                    [user["username"], user["password"], user["current_level"] or "beginner"]
                )
            else:
                o_cursor.execute(
                    "UPDATE Utilizatori SET level_name = :1 WHERE username = :2",
                    [user["current_level"] or "beginner", user["username"]]
                )

        s_cursor.execute("SELECT username, question, answer FROM Conversatii")

        for conv in s_cursor.fetchall():
            o_cursor.execute(
                """SELECT COUNT(*) FROM Conversatii 
                   WHERE username = :1 AND question = :2 AND answer = :3""",
                [conv["username"], conv["question"], conv["answer"]]
            )

            if o_cursor.fetchone()[0] == 0:
                o_cursor.execute(
                    """INSERT INTO Conversatii (username, question, answer, time) 
                       VALUES (:1, :2, :3, CURRENT_TIMESTAMP)""",
                    [conv["username"], conv["question"], conv["answer"]]
                )

        s_cursor.execute("SELECT topic, title, difficulty, duration_minutes FROM Study_Modules")

        for mod in s_cursor.fetchall():
            o_cursor.execute(
                """SELECT COUNT(*) FROM student.Study_Modules 
                   WHERE LOWER(topic) = LOWER(:1) AND LOWER(title) = LOWER(:2)""",
                [mod["topic"], mod["title"]]
            )

            if o_cursor.fetchone()[0] == 0:
                o_cursor.execute(
                    """INSERT INTO student.Study_Modules (topic, title, difficulty, duration_minutes) 
                       VALUES (:1, :2, :3, :4)""",
                    [mod["topic"], mod["title"], int(mod["difficulty"]), int(mod["duration_minutes"])]
                )

        oracle_conn.commit()

    except Exception as e:
        print(f"[SYNC WARNING]: {e}")

    finally:
        if sqlite_conn:
            sqlite_conn.close()
        if oracle_conn:
            oracle_conn.close()

def start_background_sync(stop_event, interval_seconds=10):
    """Rulează sincronizarea în fundal la fiecare 10 secunde."""

    def _worker():
        while not stop_event.is_set():
            sync_sqlite_to_oracle()
            stop_event.wait(interval_seconds)

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()

    return thread