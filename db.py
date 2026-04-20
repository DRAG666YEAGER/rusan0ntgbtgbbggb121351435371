import sqlite3

conn = sqlite3.connect("users.db")
cursor = conn.cursor()


def init_db():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            gender TEXT,
            age INTEGER
        )
    """)
    conn.commit()


def add_user(user_id, gender, age):
    cursor.execute(
        "INSERT OR REPLACE INTO users (user_id, gender, age) VALUES (?, ?, ?)",
        (user_id, gender, age)
    )
    conn.commit()


def get_user(user_id):
    cursor.execute(
        "SELECT gender, age FROM users WHERE user_id = ?",
        (user_id,)
    )
    return cursor.fetchone()