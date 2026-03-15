import sqlite3
from typing import Optional
from src.queue.schema import init_db


class QueueManager:
    """SQLite-backed pending moves queue. Thread-safe via BEGIN IMMEDIATE."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        init_db(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def enqueue(
        self,
        source_path: str,
        dest_path: str,
        product: str,
        subfolder: str,
        confidence: str,
        source_rule: str,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """INSERT INTO pending_moves
                   (source_path, dest_path, product, subfolder, confidence, source_rule)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (source_path, dest_path, product, subfolder, confidence, source_rule),
            )
            return cur.lastrowid  # type: ignore[return-value]

    def count_pending(self) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM pending_moves WHERE status='pending'"
            ).fetchone()
            return row[0]

    def list_pending(self, limit: int = 50) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT * FROM pending_moves WHERE status='pending'
                   ORDER BY created_at LIMIT ?""",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def claim_next(self) -> Optional[dict]:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM pending_moves WHERE status='pending' ORDER BY created_at LIMIT 1"
            ).fetchone()
            if row is None:
                conn.rollback()
                return None
            item_id = row["id"]
            conn.execute(
                """UPDATE pending_moves
                   SET status='processing', attempts=attempts+1, updated_at=datetime('now')
                   WHERE id=?""",
                (item_id,),
            )
            conn.commit()
            # Fetch the updated row to return current state
            updated_row = conn.execute(
                "SELECT * FROM pending_moves WHERE id=?", (item_id,)
            ).fetchone()
            return dict(updated_row) if updated_row else None
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def mark_approved(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE pending_moves SET status='approved', updated_at=datetime('now') WHERE id=?",
                (item_id,),
            )

    def mark_skipped(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE pending_moves SET status='skipped', updated_at=datetime('now') WHERE id=?",
                (item_id,),
            )

    def mark_executed(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE pending_moves SET status='executed', updated_at=datetime('now') WHERE id=?",
                (item_id,),
            )

    def mark_failed(self, item_id: int, error: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """UPDATE pending_moves
                   SET status='failed', error=?, updated_at=datetime('now') WHERE id=?""",
                (error, item_id),
            )

    def list_approved(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM pending_moves WHERE status='approved' ORDER BY created_at"
            ).fetchall()
            return [dict(r) for r in rows]
