import sqlite3
from .config import DB_PATH


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pw TEXT);
        CREATE TABLE IF NOT EXISTS docs(
            id TEXT PRIMARY KEY, user_id INTEGER, name TEXT, path TEXT,
            status TEXT, pages INTEGER DEFAULT 0, chunks INTEGER DEFAULT 0,
            created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY, doc_id TEXT, user_id INTEGER, role TEXT,
            content TEXT, sources TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
