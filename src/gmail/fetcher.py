from __future__ import annotations

import base64
from pathlib import Path
from typing import TYPE_CHECKING
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

if TYPE_CHECKING:
    from google.oauth2.credentials import Credentials
    from src.queue.manager import QueueManager
    from src.classifier.matcher import Matcher
    from src.config import Settings
    from src.learning.extractor import PatternExtractor


class GmailFetcher:
    """
    Fetches Gmail attachments matching product keywords and enqueues them.

    4-tier query strategy (minimize API quota):
      T1: label queries (structured, precise)
      T2: sender queries (known suppliers)
      T3: product keyword sweep
      T4: has:attachment fallback (last resort)
    """

    def __init__(
        self,
        credentials: "Credentials",
        matcher: "Matcher",
        queue: "QueueManager",
        settings: "Settings",
        learning_extractor: "PatternExtractor | None" = None,
    ) -> None:
        from googleapiclient.discovery import build
        self._service = build("gmail", "v1", credentials=credentials)
        self.matcher = matcher
        self.queue = queue
        self.settings = settings
        self.learning_extractor = learning_extractor

    def sync(self, days: int = 7) -> int:
        """
        Run a full sync sweep. Returns number of attachments enqueued.
        """
        queries = self._build_queries(days)
        seen_msg_ids: set[str] = set()
        enqueued = 0

        for query in queries:
            messages = self._search(query)
            for msg_stub in messages:
                msg_id = msg_stub["id"]
                if msg_id in seen_msg_ids:
                    continue
                if self._already_processed(msg_id):
                    seen_msg_ids.add(msg_id)
                    continue
                seen_msg_ids.add(msg_id)
                try:
                    n = self._process_message(msg_id)
                    enqueued += n
                except Exception as exc:
                    logger.warning(f"Failed to process message {msg_id}: {exc}")

        logger.info(f"Gmail sync complete: {enqueued} attachments enqueued")
        return enqueued

    def _build_queries(self, days: int) -> list[str]:
        """Build 4-tier query list."""
        newer = f"newer_than:{days}d"
        # Get product names for keyword sweep
        products = [p["name"] for p in self.matcher._data["products"] if p.get("status") != "archive"]
        # T3: keyword sweep (chunk to avoid URL length limits)
        keyword_chunks = [products[i:i+5] for i in range(0, len(products), 5)]
        kw_queries = [
            f"has:attachment {newer} ({' OR '.join(chunk)})"
            for chunk in keyword_chunks
        ]
        return [
            # T1: label-based (precise)
            f"label:quote has:attachment {newer}",
            f"label:invoice has:attachment {newer}",
            f"label:supplier has:attachment {newer}",
            # T2: common supplier domains
            f"from:alibaba.com has:attachment {newer}",
            f"from:aliexpress.com has:attachment {newer}",
            # T3: product keywords
            *kw_queries,
            # T4: fallback — all attachments
            f"has:attachment {newer}",
        ]

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _search(self, query: str) -> list[dict]:
        """Search Gmail and return list of message stubs."""
        try:
            result = self._service.users().messages().list(
                userId="me", q=query, maxResults=100
            ).execute()
            return result.get("messages", [])
        except Exception as exc:
            logger.debug(f"Gmail search returned no results for: {query!r} ({exc})")
            return []

    def _already_processed(self, msg_id: str) -> bool:
        """Check if this Gmail message was already processed (by source_path prefix)."""
        with self.queue._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM pending_moves WHERE source_path LIKE ? LIMIT 1",
                (f"{msg_id}_%",),
            ).fetchone()
        return row is not None

    def _process_message(self, msg_id: str) -> int:
        """Download attachments from a message and enqueue them. Returns count enqueued."""
        msg = self._service.users().messages().get(
            userId="me", msgId=msg_id, format="full"
        ).execute()
        # Learn once per message so sender/label signals stay tied to the email, not attachment count.
        if self.learning_extractor is not None:
            self.learning_extractor.extract_from_gmail_message(msg)
        parts = self._extract_parts(msg.get("payload", {}))
        enqueued = 0

        for part in parts:
            filename = part.get("filename", "")
            if not filename or not part.get("body", {}).get("attachmentId"):
                continue

            attach_id = part["body"]["attachmentId"]
            data = self._download_attachment(msg_id, attach_id)
            if data is None:
                continue

            # Save to staging
            staging = Path(self.settings.staging_path)
            staging.mkdir(parents=True, exist_ok=True)
            local_path = staging / f"{msg_id}_{filename}"
            local_path.write_bytes(data)

            # Classify and enqueue
            result = self.matcher.classify(str(local_path))
            if result is None:
                local_path.unlink(missing_ok=True)
                continue

            dest_path = ""
            if result.product and result.subfolder:
                dest_path = str(
                    Path(self.settings.product_line_path)
                    / result.product
                    / result.subfolder
                    / filename
                )

            self.queue.enqueue(
                source_path=str(local_path),
                dest_path=dest_path,
                product=result.product or "",
                subfolder=result.subfolder or "",
                confidence=result.confidence,
                source_rule=f"gmail:{result.source_rule}",
            )
            enqueued += 1
            logger.info(f"Enqueued from Gmail: {filename} → {result.product}/{result.subfolder} ({result.confidence})")

        return enqueued

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _download_attachment(self, msg_id: str, attach_id: str) -> bytes | None:
        """Download attachment data. Returns bytes or None on failure."""
        try:
            att = self._service.users().messages().attachments().get(
                userId="me", messageId=msg_id, id=attach_id
            ).execute()
            data = att.get("data", "")
            return base64.urlsafe_b64decode(data)
        except Exception as exc:
            logger.warning(f"Failed to download attachment {attach_id}: {exc}")
            return None

    def _extract_parts(self, payload: dict) -> list[dict]:
        """Recursively extract all message parts."""
        parts = []
        if "parts" in payload:
            for part in payload["parts"]:
                parts.extend(self._extract_parts(part))
        else:
            parts.append(payload)
        return parts
