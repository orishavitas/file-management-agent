"""
Extracts learning signals from:
  1. Gmail message headers (sender, labels)
  2. Move log (moves.jsonl) for auto-feedback on executed moves
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import TYPE_CHECKING

from loguru import logger

if TYPE_CHECKING:
    from src.learning.store import LearningStore


class PatternExtractor:
    """Extracts learning signals from Gmail messages and the move log."""

    def __init__(self, store: "LearningStore") -> None:
        self.store = store

    def extract_from_gmail_message(self, message: dict) -> None:
        """
        Extract sender and label signals from a Gmail message dict.
        message: full Gmail API message object (format='full')
        """
        headers = {
            h["name"].lower(): h["value"]
            for h in message.get("payload", {}).get("headers", [])
        }
        sender = self._parse_sender(headers.get("from", ""))
        labels = message.get("labelIds", [])

        if sender:
            self.store.upsert_sender(sender, increment_count=True)
            logger.debug(f"Recorded sender: {sender}")

        for label in labels:
            # Normalize label: remove CATEGORY_ prefix, lowercase
            label_name = label.lower().removeprefix("category_")
            if label_name in ("inbox", "sent", "unread", "starred", "important"):
                continue  # Skip generic Gmail labels
            self.store.upsert_label(label_name)
            logger.debug(f"Recorded label: {label_name}")

    def extract_from_move_log(self, log_path: str) -> int:
        """
        Read moves.jsonl and feed executed moves as 'correct' feedback.
        Returns count of patterns updated.
        """
        log = Path(log_path)
        if not log.exists():
            return 0

        updated = 0
        for line in log.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                if entry.get("status") != "executed":
                    continue
                product = entry.get("product", "")
                subfolder = entry.get("subfolder", "")
                rule = entry.get("source_rule", "unknown")
                if product and subfolder:
                    self.store.update_pattern(product, subfolder, rule, correct=True)
                    updated += 1
            except (json.JSONDecodeError, KeyError) as exc:
                logger.warning(f"Bad log entry: {exc}")
        return updated

    @staticmethod
    def _parse_sender(from_header: str) -> str:
        """Extract email address from 'Name <email@domain.com>' format."""
        match = re.search(r"<([^>]+)>", from_header)
        if match:
            return match.group(1).lower()
        # Raw email with no angle brackets
        if "@" in from_header:
            return from_header.strip().lower()
        return ""
