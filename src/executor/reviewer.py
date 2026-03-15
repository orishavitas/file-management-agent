from __future__ import annotations

from typing import TYPE_CHECKING
from loguru import logger

if TYPE_CHECKING:
    from src.queue.manager import QueueManager
    from src.executor.mover import Mover

_CONFIDENCE_COLORS = {
    "HIGH": "\033[32m",    # green
    "MEDIUM": "\033[33m",  # yellow
    "LOW": "\033[31m",     # red
}
_RESET = "\033[0m"


def _fmt_confidence(conf: str) -> str:
    color = _CONFIDENCE_COLORS.get(conf, "")
    return f"{color}{conf}{_RESET}"


def run_review_session(queue: "QueueManager", mover: "Mover", batch_size: int = 50) -> None:
    """
    Interactive batch-approve terminal session.

    Commands:
      a        — approve all pending
      a<N>     — approve next N items
      s        — skip current item
      s<N>     — skip next N items
      q        — quit
      ?        — show help
    """
    while True:
        items = queue.list_pending(limit=batch_size)
        if not items:
            print("No pending moves.")
            return

        _print_list(items)

        try:
            cmd = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nAborted.")
            return

        if cmd == "q":
            print("Quit.")
            return
        elif cmd == "?" or cmd == "help":
            _print_help()
        elif cmd == "a":
            _approve_items(items, queue, mover)
        elif cmd.startswith("a") and cmd[1:].isdigit():
            n = int(cmd[1:])
            _approve_items(items[:n], queue, mover)
        elif cmd == "s":
            if items:
                queue.mark_skipped(items[0]["id"])
                print(f"Skipped: {items[0]['source_path']}")
        elif cmd.startswith("s") and cmd[1:].isdigit():
            n = int(cmd[1:])
            for item in items[:n]:
                queue.mark_skipped(item["id"])
            print(f"Skipped {min(n, len(items))} items.")
        else:
            print(f"Unknown command: {cmd!r}. Type ? for help.")


def _print_list(items: list[dict]) -> None:
    print(f"\nPending moves ({len(items)} items):")
    for i, item in enumerate(items, 1):
        conf = _fmt_confidence(item["confidence"])
        src = item["source_path"].split("/")[-1].split("\\")[-1]  # basename
        dest = f"{item['product']}/{item['subfolder']}/" if item["product"] else "??? (unmatched)"
        print(f"[{i:>3}]  {src:<40} → {dest:<50} ({conf})")
    print()


def _print_help() -> None:
    print("""
Commands:
  a        approve all pending items
  a<N>     approve next N items   (e.g. a10)
  s        skip current item
  s<N>     skip next N items      (e.g. s3)
  q        quit
  ?        show this help
""")


def _approve_items(items: list[dict], queue: "QueueManager", mover: "Mover") -> None:
    approved = 0
    failed = 0
    for item in items:
        if item["product"] is None or item["subfolder"] is None:
            print(f"  [SKIP] LOW confidence — manual review needed: {item['source_path']}")
            continue
        result = mover.move(item["source_path"], item["product"], item["subfolder"])
        if result is not None:
            queue.mark_executed(item["id"])
            approved += 1
        else:
            queue.mark_failed(item["id"], "Move failed — see logs")
            failed += 1
    print(f"Approved: {approved} moved, {failed} failed.")
