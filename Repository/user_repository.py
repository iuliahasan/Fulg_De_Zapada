from Database.database import get_connection
from Models.users import User

def create_user(username, password, level='beginner'):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            '''INSERT INTO Utilizatori (username, password, current_level, created_at, xp, streak)
               VALUES (?, ?, ?, CURRENT_TIMESTAMP, 0, 0)''',
            [username, password, level]
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()

def find_by_username(username):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            '''SELECT userId, username, password, created_at, xp, streak, last_active, current_level
               FROM Utilizatori WHERE username = ?''',
            [username]
        )
        record = cursor.fetchone()

        if record:
            return User(
                user_id=record[0],
                name=record[1],
                password=record[2],
                created_at=record[3],
                xp=record[4] or 0,
                streak=record[5] or 0,
                last_active=record[6],
                level=record[7] or 'beginner'
            )

        return None

    finally:
        cursor.close()
        connection.close()