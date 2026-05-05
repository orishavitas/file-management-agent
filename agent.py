"""
File Management Agent — CLI entrypoint.

Usage:
  python agent.py watch                      # Watch Downloads folder
  python agent.py review                     # Batch-approve pending moves
  python agent.py audit                      # Audit folder structure
  python agent.py sync --source gmail        # Sync Gmail attachments
  python agent.py sync --source gmail --days 14
  python agent.py --dry-run review           # Preview without moving
"""
import argparse
import sys
from pathlib import Path

from loguru import logger
from src.config import Settings
from src.log_setup import setup_logging


def _settings(dry_run: bool = False) -> Settings:
    s = Settings()  # type: ignore[call-arg]
    if dry_run:
        s.dry_run = True
    return s


def cmd_watch(args: argparse.Namespace) -> None:
    """Start file system watcher — blocks until Ctrl+C."""
    settings = _settings(args.dry_run)
    setup_logging()

    from src.classifier.matcher import Matcher
    from src.queue.manager import QueueManager
    from src.watcher.handler import DownloadsHandler
    from src.watcher.observer import start_watcher

    rules_path = str(Path(__file__).parent / "config" / "filing-rules.yaml")
    matcher = Matcher(rules_path=rules_path)
    queue = QueueManager(settings.db_path)
    handler = DownloadsHandler(matcher=matcher, queue=queue, settings=settings)
    observer = start_watcher(settings.downloads_path, handler)

    logger.info(f"Watching {settings.downloads_path} — press Ctrl+C to stop")
    try:
        while observer.is_alive():
            observer.join(timeout=1)
    except KeyboardInterrupt:
        observer.stop()
        observer.join()
        logger.info("Watcher stopped.")


def cmd_review(args: argparse.Namespace) -> None:
    """Interactive batch-approve review session."""
    settings = _settings(args.dry_run)
    setup_logging()

    from src.queue.manager import QueueManager
    from src.executor.mover import Mover
    from src.executor.reviewer import run_review_session
    from src.learning.store import LearningStore

    queue = QueueManager(settings.db_path)
    mover = Mover(
        product_line_path=settings.product_line_path,
        log_path=settings.log_path,
        dry_run=settings.dry_run,
    )
    # Load the learning DB for review-time corrections without coupling the executor to settings lookups.
    learning_store = LearningStore(settings.learning_db_path)
    run_review_session(queue=queue, mover=mover, learning_store=learning_store)


def cmd_audit(args: argparse.Namespace) -> None:
    """Audit folder structure against expected templates."""
    settings = _settings()
    setup_logging()

    from src.auditor.scanner import Scanner
    from src.auditor.reporter import generate_report, generate_sop_report
    from src.auditor.sop_validator import SOPValidator

    rules_path = str(Path(__file__).parent / "config" / "filing-rules.yaml")
    sop_path = str(Path(__file__).parent / "config" / "structure-sop.yaml")
    scanner = Scanner(
        product_line_path=settings.product_line_path,
        rules_path=rules_path,
    )
    results = scanner.scan()
    include_sop = getattr(args, "sop", False)
    if include_sop:
        validator = SOPValidator(
            product_line_path=settings.product_line_path,
            sop_path=sop_path,
        )
        violations = validator.validate()
        report_path = generate_sop_report(results, violations)
    else:
        violations = []
        report_path = generate_report(results)

    logger.info(f"Audit complete. Report: {report_path}")
    print(f"\nAudit report: {report_path}")

    # Print summary to terminal
    gaps = [r for r in results if r["missing"]]
    if gaps:
        print(f"\n{len(gaps)} products have missing folders:")
        for r in gaps:
            print(f"  {r['product']}: {len(r['missing'])} missing")
    else:
        print("All products compliant!")

    if include_sop:
        errors = [v for v in violations if v.severity == "error"]
        warnings = [v for v in violations if v.severity == "warning"]
        print(f"SOP violations: {len(errors)} errors, {len(warnings)} warnings")
        if getattr(args, "post_monday", False):
            from src.reporter.monday_reporter import default_monday_reporter

            result = default_monday_reporter().post_violations(violations)
            print(f"Monday SOP items: {result.created} created, {result.skipped} skipped")


def cmd_sync(args: argparse.Namespace) -> None:
    """Sync Gmail attachments into the pending queue."""
    if args.source != "gmail":
        print(f"Unknown source: {args.source}. Only 'gmail' is supported in v1.")
        sys.exit(1)

    settings = _settings(args.dry_run)
    setup_logging()

    from src.gmail.auth import get_credentials
    from src.gmail.fetcher import GmailFetcher
    from src.classifier.matcher import Matcher
    from src.learning.extractor import PatternExtractor
    from src.learning.store import LearningStore
    from src.queue.manager import QueueManager

    rules_path = str(Path(__file__).parent / "config" / "filing-rules.yaml")
    creds = get_credentials(settings.gmail_credentials_path, settings.gmail_token_path)
    matcher = Matcher(rules_path=rules_path)
    queue = QueueManager(settings.db_path)
    # Reuse the shared learning DB during sync so Gmail metadata becomes visible to later review sessions.
    learning_store = LearningStore(settings.learning_db_path)
    extractor = PatternExtractor(learning_store)
    fetcher = GmailFetcher(
        credentials=creds,
        matcher=matcher,
        queue=queue,
        settings=settings,
        learning_extractor=extractor,
    )

    days = getattr(args, "days", settings.gmail_poll_days)
    enqueued = fetcher.sync(days=days)
    print(f"Gmail sync complete: {enqueued} attachments enqueued. Run 'review' to process them.")


def cmd_learn(args: argparse.Namespace) -> None:
    """Extract patterns from move log and update learning store."""
    settings = _settings()
    setup_logging()

    from src.learning.store import LearningStore
    from src.learning.extractor import PatternExtractor
    from src.learning.mirror import export_to_yaml, import_from_yaml

    store = LearningStore(settings.learning_db_path)
    extractor = PatternExtractor(store)

    if getattr(args, "import_yaml", False):
        count = import_from_yaml(store, settings.learned_rules_path)
        print(f"Imported {count} pattern entries from {settings.learned_rules_path}")
        return

    # Extract from move log
    updated = extractor.extract_from_move_log(settings.log_path)
    print(f"Updated {updated} patterns from move log.")

    # Export mirror YAML
    out = export_to_yaml(store, settings.learned_rules_path)
    print(f"Exported learned patterns -> {out}")
    print(f"Edit {out} to adjust certainty, then run: python agent.py learn --import")


def cmd_corrections(args: argparse.Namespace) -> None:
    """Show recent human corrections from the learning store."""
    settings = _settings()
    setup_logging()

    from src.learning.store import LearningStore

    store = LearningStore(settings.learning_db_path)
    corrections = store.get_corrections(limit=20)

    if not corrections:
        print("No corrections recorded yet.")
        return

    print(f"\nRecent corrections ({len(corrections)}):\n")
    for c in corrections:
        orig = f"{c['original_product']}/{c['original_subfolder']}" if c['original_product'] else "UNMATCHED"
        corr = f"{c['corrected_product']}/{c['corrected_subfolder']}"
        src = Path(c["source_path"]).name
        print(f"  {src}: {orig} → {corr}  [{c['created_at'][:10]}]")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="File Management Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without moving files")

    subparsers = parser.add_subparsers(dest="command", required=True)

    # watch
    subparsers.add_parser("watch", help="Watch Downloads folder for new files")

    # review
    subparsers.add_parser("review", help="Batch-approve pending file moves")

    # audit
    audit_parser = subparsers.add_parser("audit", help="Audit folder structure against templates")
    audit_parser.add_argument("--sop", action="store_true", help="Include structure SOP validation")
    audit_parser.add_argument(
        "--post-monday",
        action="store_true",
        help="Post SOP error violations to the Monday board",
    )

    # sync
    sync_parser = subparsers.add_parser("sync", help="Sync attachments from an inbox source")
    sync_parser.add_argument("--source", required=True, choices=["gmail"], help="Source to sync from")
    sync_parser.add_argument("--days", type=int, default=7, help="How many days back to search (default: 7)")

    # learn
    learn_parser = subparsers.add_parser("learn", help="Extract patterns from move log and update learning store")
    learn_parser.add_argument("--import", dest="import_yaml", action="store_true", help="Import corrections from data/learned-rules.yaml")

    # corrections
    subparsers.add_parser("corrections", help="Show recent human corrections")

    args = parser.parse_args()

    dispatch = {
        "watch": cmd_watch,
        "review": cmd_review,
        "audit": cmd_audit,
        "sync": cmd_sync,
        "learn": cmd_learn,
        "corrections": cmd_corrections,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
