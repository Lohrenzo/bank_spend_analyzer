import sqlite3
import hashlib


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


conn = sqlite3.connect("users.db")

email = input("Enter email: ")
password = input("Enter password: ")

conn.execute(
    "INSERT INTO users (email, password_hash) VALUES (?, ?)",
    (email, hash_password(password)),
)
conn.commit()
conn.close()

print("✅ User created successfully.")
