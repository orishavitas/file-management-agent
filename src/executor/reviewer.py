from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.learning.store import LearningStore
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


def run_review_session(
    queue: "QueueManager",
    mover: "Mover",
    learning_store: "LearningStore | None" = None,
    batch_size: int = 50,
) -> None:
    """
    Interactive batch-approve terminal session.

    Commands:
      a        — approve all pending
      a<N>     — approve next N items
      s        — skip current item
      s<N>     — skip next N items
      r DEST   — redirect current item to Product/subfolder and learn from it
      q        — quit
      ?        — show help
    """
    while True:
        items = queue.list_pending(limit=batch_size)
        if not items:
            print("No pending moves.")
            return

        _print_list(items, learning_store)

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
        elif cmd.startswith("r "):
            _redirect_item(items[0], cmd[2:].strip(), queue, mover, learning_store)
        else:
            print(f"Unknown command: {cmd!r}. Type ? for help.")


def _print_list(items: list[dict], learning_store: "LearningStore | None" = None) -> None:
    print(f"\nPending moves ({len(items)} items):")
    for i, item in enumerate(items, 1):
        conf = _fmt_confidence(item["confidence"])
        src = Path(item["source_path"]).name
        dest = _display_destination(item)
        certainty = _certainty_text(item, learning_store)
        print(f"[{i:>3}]  {src:<40} -> {dest:<50} ({conf}{certainty})")
    print()


def _print_help() -> None:
    print("""
Commands:
  a        approve all pending items
  a<N>     approve next N items   (e.g. a10)
  s        skip current item
  s<N>     skip next N items      (e.g. s3)
  r DEST   redirect current item  (e.g. r Apex/_Docs/Quotes)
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
        if item.get("dest_path"):
            result = mover.move_to_path(
                item["source_path"],
                item["dest_path"],
                item["product"],
                item["subfolder"],
                source_rule=item.get("source_rule"),
            )
        else:
            result = mover.move(
                item["source_path"],
                item["product"],
                item["subfolder"],
                source_rule=item.get("source_rule"),
            )
        if result is not None:
            queue.mark_executed(item["id"])
            approved += 1
        else:
            queue.mark_failed(item["id"], "Move failed — see logs")
            failed += 1
    print(f"Approved: {approved} moved, {failed} failed.")


def _display_destination(item: dict) -> str:
    if not item["product"]:
        return "??? (unmatched)"
    if item.get("subfolder") == "_common/_inbox":
        return "_common/_inbox/"
    return f"{item['product']}/{item['subfolder']}/"


def _certainty_text(item: dict, learning_store: "LearningStore | None") -> str:
    if learning_store is None:
        return ""
    if item["confidence"] == "LOW":
        return ", certainty=1"
    if not item.get("product") or not item.get("subfolder") or not item.get("source_rule"):
        return ""

    # Score at display time so the current review UI can expose learning without a queue schema migration.
    from src.learning.scorer import Scorer

    certainty = Scorer(learning_store).score(
        item["product"],
        item["subfolder"],
        item["source_rule"],
        item["confidence"],
    )
    return f", certainty={certainty}"


def _redirect_item(
    item: dict,
    destination: str,
    queue: "QueueManager",
    mover: "Mover",
    learning_store: "LearningStore | None",
) -> None:
    # Keep redirect parsing strict so corrections always land in a usable Product/subfolder shape.
    parsed = destination.split("/", 1)
    if len(parsed) != 2 or not parsed[0].strip() or not parsed[1].strip():
        print("Invalid redirect. Use Product/subfolder.")
        return

    product, subfolder = parsed[0].strip(), parsed[1].strip()
    source_rule = item.get("source_rule")
    result = mover.move(item["source_path"], product, subfolder, source_rule=source_rule)
    if result is None:
        queue.mark_failed(item["id"], "Move failed — see logs")
        print(f"Redirect failed: {item['source_path']}")
        return

    # Record the human correction only after a successful move so learning mirrors real outcomes.
    if learning_store is not None:
        learning_store.record_correction(
            source_path=item["source_path"],
            original_product=item.get("product"),
            original_subfolder=item.get("subfolder"),
            corrected_product=product,
            corrected_subfolder=subfolder,
            source_rule=source_rule,
        )
        if source_rule and item.get("product") and item.get("subfolder"):
            learning_store.update_pattern(item["product"], item["subfolder"], source_rule, correct=False)
        if source_rule:
            learning_store.update_pattern(product, subfolder, source_rule, correct=True)

    queue.mark_executed(item["id"])
    print(f"Redirected: {Path(item['source_path']).name} -> {product}/{subfolder}/")
