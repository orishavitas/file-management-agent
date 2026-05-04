from __future__ import annotations

import time
from pathlib import Path
from typing import TYPE_CHECKING
from loguru import logger
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

if TYPE_CHECKING:
    from src.classifier.matcher import Matcher
    from src.queue.manager import QueueManager
    from src.config import Settings

# Fast-path: skip these extensions before even calling classifier
_IGNORE_EXTENSIONS = {".tmp", ".crdownload", ".part", ".lnk"}


class DownloadsHandler(FileSystemEventHandler):
    """
    Handles new file creation events in the Downloads folder.
    Classifies the file and enqueues it for review.
    """

    def __init__(self, matcher: "Matcher", queue: "QueueManager", settings: "Settings") -> None:
        super().__init__()
        self.matcher = matcher
        self.queue = queue
        self.settings = settings

    def on_created(self, event: FileCreatedEvent) -> None:  # type: ignore[override]
        if event.is_directory:
            return

        # Ensure path is a string (watchdog may pass bytes on some systems)
        path = event.src_path
        if isinstance(path, bytes):
            path = path.decode("utf-8")

        ext = Path(path).suffix.lower()
        if ext in _IGNORE_EXTENSIONS:
            return

        # Small delay to ensure file is fully written before classifying
        time.sleep(0.5)

        try:
            result = self.matcher.classify(path, product_line_path=self.settings.product_line_path)
        except Exception as exc:
            logger.error(f"Classifier error for {path}: {exc}")
            return

        if result is None:
            logger.debug(f"Ignored: {Path(path).name}")
            return

        self.queue.enqueue(
            source_path=path,
            dest_path=result.dest_path or "",
            product=result.product or "",
            subfolder=result.subfolder or "",
            confidence=result.confidence,
            source_rule=result.source_rule,
        )
        logger.info(
            f"Queued: {Path(path).name} → "
            f"{_display_dest(result.product, result.subfolder)} "
            f"({result.confidence})"
        )


def _display_dest(product: str | None, subfolder: str | None) -> str:
    if not product:
        return "UNMATCHED/???"
    if subfolder == "_common/_inbox":
        return "_common/_inbox"
    return f"{product}/{subfolder or '???'}"
