from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any
from loguru import logger
from watchdog.observers import Observer

if TYPE_CHECKING:
    from src.watcher.handler import DownloadsHandler


def start_watcher(watch_path: str, handler: "DownloadsHandler") -> Any:
    """
    Start a watchdog Observer on watch_path using the provided handler.
    Returns the observer (already started). Caller must call observer.stop() + join().
    """
    path = Path(watch_path)
    if not path.exists():
        logger.warning(f"Watch path does not exist: {path} — creating it")
        path.mkdir(parents=True, exist_ok=True)

    observer = Observer()
    observer.schedule(handler, str(path), recursive=False)
    observer.start()
    logger.info(f"Watching: {path}")
    return observer
