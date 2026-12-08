from Database.database import get_connection
from Models.users import User

def create_user(username, password, level='beginner'):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute('''INSERT INTO student.Utilizatori (username, password,
            current_level, created_at) VALUES (:1, :2, :3, CURRENT_TIMESTAMP)''',
            [username, password, level])
        connection.commit()
    finally:
        cursor.close()
        connection.close()

def find_by_username(username):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute('''SELECT user_id, username, password, current_level, created_at
        FROM student.Utilizatori WHERE username = :1''', [username])
        record = cursor.fetchone()

        if record:
            return User(
                user_id=record[0],
                name=record[1],
                email=None,
                password=record[2],
                created_at=record[4],
                level=record[3]
            )

        return None
    finally:
        cursor.close()
        connection.close()