import sqlite3
from pathlib import Path
from typing import Optional


_DDL = """
CREATE TABLE IF NOT EXISTS learned_patterns (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    product       TEXT    NOT NULL,
    subfolder     TEXT    NOT NULL,
    source_rule   TEXT    NOT NULL,
    correct_count INTEGER NOT NULL DEFAULT 0,
    wrong_count   INTEGER NOT NULL DEFAULT 0,
    last_updated  TEXT    NOT NULL DEFAULT (datetime('now')),
    UNIQUE(product, subfolder, source_rule)
);

CREATE TABLE IF NOT EXISTS gmail_senders (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_email  TEXT    NOT NULL UNIQUE,
    product       TEXT,
    trust_score   REAL    NOT NULL DEFAULT 0.5,
    message_count INTEGER NOT NULL DEFAULT 0,
    last_seen     TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS gmail_labels (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    label_name    TEXT    NOT NULL UNIQUE,
    product       TEXT,
    subfolder     TEXT,
    match_count   INTEGER NOT NULL DEFAULT 0,
    last_updated  TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS corrections (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    source_path         TEXT    NOT NULL,
    original_product    TEXT,
    original_subfolder  TEXT,
    corrected_product   TEXT    NOT NULL,
    corrected_subfolder TEXT    NOT NULL,
    source_rule         TEXT,
    created_at          TEXT    NOT NULL DEFAULT (datetime('now'))
);
"""


class LearningStore:
    """SQLite store for learning core data — patterns, senders, labels, corrections."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init()

    def _init(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript(_DDL)
        conn.commit()
        conn.close()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    # --- Corrections ---

    def record_correction(
        self,
        source_path: str,
        original_product: Optional[str],
        original_subfolder: Optional[str],
        corrected_product: str,
        corrected_subfolder: str,
        source_rule: Optional[str] = None,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO corrections
                   (source_path, original_product, original_subfolder,
                    corrected_product, corrected_subfolder, source_rule)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (source_path, original_product, original_subfolder,
                 corrected_product, corrected_subfolder, source_rule),
            )

    def get_corrections(self, limit: int = 50) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM corrections ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    # --- Patterns ---

    def update_pattern(
        self, product: str, subfolder: str, source_rule: str, correct: bool
    ) -> None:
        col = "correct_count" if correct else "wrong_count"
        with self._connect() as conn:
            conn.execute(
                f"""INSERT INTO learned_patterns (product, subfolder, source_rule, {col})
                    VALUES (?, ?, ?, 1)
                    ON CONFLICT(product, subfolder, source_rule)
                    DO UPDATE SET {col} = {col} + 1, last_updated = datetime('now')""",
                (product, subfolder, source_rule),
            )

    def get_patterns(self, product: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM learned_patterns WHERE product = ? ORDER BY correct_count DESC",
                (product,),
            ).fetchall()
            return [dict(r) for r in rows]

    def list_products(self) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT DISTINCT product FROM learned_patterns ORDER BY product"
            ).fetchall()
            return [str(r["product"]) for r in rows]

    # --- Gmail Senders ---

    def upsert_sender(
        self, sender_email: str, product: Optional[str] = None, increment_count: bool = False
    ) -> None:
        with self._connect() as conn:
            count_delta = 1 if increment_count else 0
            conn.execute(
                """INSERT INTO gmail_senders (sender_email, product, message_count)
                   VALUES (?, ?, ?)
                   ON CONFLICT(sender_email)
                   DO UPDATE SET
                     product = COALESCE(?, product),
                     message_count = message_count + ?,
                     last_seen = datetime('now')""",
                (sender_email, product, count_delta, product, count_delta),
            )

    def get_sender(self, sender_email: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM gmail_senders WHERE sender_email = ?", (sender_email,)
            ).fetchone()
            return dict(row) if row else None

    # --- Gmail Labels ---

    def upsert_label(
        self, label_name: str, product: Optional[str] = None, subfolder: Optional[str] = None
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO gmail_labels (label_name, product, subfolder, match_count)
                   VALUES (?, ?, ?, 1)
                   ON CONFLICT(label_name)
                   DO UPDATE SET
                     product = COALESCE(?, product),
                     subfolder = COALESCE(?, subfolder),
                     match_count = match_count + 1,
                     last_updated = datetime('now')""",
                (label_name, product, subfolder, product, subfolder),
            )

    def get_label(self, label_name: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM gmail_labels WHERE label_name = ?", (label_name,)
            ).fetchone()
            return dict(row) if row else None
