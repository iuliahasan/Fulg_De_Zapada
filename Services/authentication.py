from Repository.user_repository import find_by_username, create_user

import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def authenticate(username, password):
    """Intoarce obiectul Utilizator daca datele sunt corecte, altfel None."""
    user = find_by_username(username)

    if user is None or user.password != hash_password(password):
        return None

    return user

def register(username, password):
    if not username or not password:
        return False

    if find_by_username(username) is not None:
        return False

    create_user(username, hash_password(password))

    return True