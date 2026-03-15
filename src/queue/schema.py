import sqlite3
from pathlib import Path


DDL = """
CREATE TABLE IF NOT EXISTS pending_moves (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    source_path TEXT    NOT NULL,
    dest_path   TEXT    NOT NULL,
    product     TEXT    NOT NULL,
    subfolder   TEXT    NOT NULL,
    confidence  TEXT    NOT NULL,  -- HIGH | MEDIUM | LOW
    source_rule TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'pending',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    attempts    INTEGER NOT NULL DEFAULT 0,
    error       TEXT
);

CREATE INDEX IF NOT EXISTS idx_status_created
    ON pending_moves(status, created_at);
"""


def init_db(db_path: str) -> None:
    """Initialize database with WAL mode and create schema."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(DDL)
    conn.commit()
    conn.close()
