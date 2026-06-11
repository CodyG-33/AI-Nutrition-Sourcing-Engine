import sqlite3
import json
import os
from typing import Optional

CACHE_DB_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'sourcing_cache.db')

def get_db():
    conn = sqlite3.connect(CACHE_DB_PATH)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS api_cache (
            key TEXT PRIMARY KEY,
            value TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    return conn

def get_cache(key: str) -> Optional[dict]:
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT value FROM api_cache WHERE key = ?', (key,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return json.loads(row[0])
    return None

def set_cache(key: str, data: dict):
    conn = get_db()
    conn.execute(
        'INSERT OR REPLACE INTO api_cache (key, value, timestamp) VALUES (?, ?, CURRENT_TIMESTAMP)',
        (key, json.dumps(data))
    )
    conn.commit()
    conn.close()
