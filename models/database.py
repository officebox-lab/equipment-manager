import sqlite3
import os

DB_PATH = os.environ.get("DB_PATH", "data/equipment.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            category TEXT,
            quantity INTEGER NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            borrower_name TEXT NOT NULL,
            borrower_email TEXT,
            quantity INTEGER NOT NULL DEFAULT 1,
            loaned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            due_date DATE,
            returned_at TIMESTAMP,
            note TEXT,
            FOREIGN KEY (item_id) REFERENCES items(id)
        );
    """)

    conn.commit()
    conn.close()
