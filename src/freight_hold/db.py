import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from .config import DATABASE_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT NOT NULL, role TEXT NOT NULL, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS chat_links(chat_id TEXT PRIMARY KEY, customer_key TEXT NOT NULL, created_by TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT, customer_key TEXT, message TEXT NOT NULL, shipment_ref TEXT, status TEXT NOT NULL DEFAULT 'New', draft TEXT, sources TEXT, assigned_to TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, reminder_sent INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT, actor TEXT, action TEXT, ticket_id INTEGER, detail TEXT, created_at TEXT NOT NULL);
"""
def connect():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn

def audit(actor, action, ticket_id=None, detail=""):
    with connect() as db:
        db.execute("INSERT INTO audit(actor,action,ticket_id,detail,created_at) VALUES(?,?,?,?,?)",
                   (actor, action, ticket_id, detail, datetime.now(timezone.utc).isoformat()))
        db.commit()
