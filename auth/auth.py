import sqlite3
import hashlib
from dotenv import load_dotenv
import os

load_dotenv()

DB_PATH = os.getenv("DB_PATH")


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def get_db():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def create_user(email: str, password: str) -> int | None:
    """
    Creates a new user.
    Returns user_id if successful, None if email already exists.
    """
    try:
        db = get_db()
        cur = db.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email, hash_password(password)),
        )
        db.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        # Email already exists
        return None


def authenticate_user(email: str, password: str) -> int | None:
    db = get_db()
    cur = db.execute(
        "SELECT id FROM users WHERE email=? AND password_hash=?",
        (email, hash_password(password)),
    )
    row = cur.fetchone()
    return row[0] if row else None
