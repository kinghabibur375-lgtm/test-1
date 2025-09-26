import sqlite3, os
from .settings import get_settings

def _conn():
    s = get_settings()
    os.makedirs(os.path.dirname(s.SQLITE_PATH), exist_ok=True)
    conn = sqlite3.connect(s.SQLITE_PATH)
    conn.execute(\"CREATE TABLE IF NOT EXISTS memory(key TEXT PRIMARY KEY, value TEXT)\")
    return conn

def memory_store(key: str, value: str):
    with _conn() as c:
        c.execute(\"REPLACE INTO memory(key,value) VALUES(?,?)\",(key,value))

def memory_recall(key: str) -> str | None:
    with _conn() as c:
        cur = c.execute(\"SELECT value FROM memory WHERE key=?\",(key,))
        row = cur.fetchone()
        return row[0] if row else None
