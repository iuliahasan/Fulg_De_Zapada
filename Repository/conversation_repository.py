from Database.database import get_connection
from Models.conversation import Conversation
from Models.discussion import Discussion

def save_conversation(username, question, answer):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # 1. Cream o discutie noua in tabelul Discutii pentru ca mesajul sa fie vizibil si pe web
        title = question if len(question) <= 48 else question[:46].rstrip() + "…"
        cursor.execute(
            '''INSERT INTO Discutii (username, title, created_at, updated_at)
               VALUES (?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)''',
            [username, title]
        )
        discutie_id = cursor.lastrowid

        # 2. Salvam mesajul propriu-zis in tabelul Conversatii (mode='plan' pentru algoritmul genetic)
        cursor.execute(
            '''INSERT INTO Conversatii (discutie_id, username, mode, question, answer, time)
               VALUES (?, ?, 'plan', ?, ?, CURRENT_TIMESTAMP)''',
            [discutie_id, username, question, answer]
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()

def get_conversations_by_user(username):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            '''SELECT id, username, question, answer, time
               FROM Conversatii
               WHERE username = ?
               ORDER BY id ASC''',
            [username]
        )
        records = cursor.fetchall()

        return [
            Conversation(
                conversation_id=row[0],
                username=row[1],
                question=row[2],
                answer=row[3],
                time=row[4]
            )
            for row in records
        ]

    finally:
        cursor.close()
        connection.close()

def create_discussion(username, title='Conversație nouă'):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            '''INSERT INTO Discutii (username, title, created_at, updated_at)
               VALUES (?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)''',
            [username, title]
        )
        connection.commit()

        return cursor.lastrowid

    finally:
        cursor.close()
        connection.close()

def get_discussions_by_user(username):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            '''SELECT id, username, title, created_at, updated_at
               FROM Discutii
               WHERE username = ?
               ORDER BY updated_at DESC, id DESC''',
            [username]
        )

        return [
            Discussion(
                discussion_id=row[0],
                username=row[1],
                title=row[2],
                created_at=row[3],
                updated_at=row[4]
            )
            for row in cursor.fetchall()
        ]

    finally:
        cursor.close()
        connection.close()