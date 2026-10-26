"""
Integration tests — full pipeline: classify → enqueue → review.

Covers Sprint 1 / S1-T1 and S1-T2 acceptance criteria without the watcher
daemon and without touching real Dropbox paths.
"""
import json
from pathlib import Path

import pytest
from watchdog.events import FileCreatedEvent

from src.classifier.matcher import Matcher
from src.config import Settings
from src.executor.mover import Mover
from src.executor.reviewer import _approve_items, _redirect_item
from src.learning.store import LearningStore
from src.queue.manager import QueueManager
from src.watcher.handler import DownloadsHandler

RULES_PATH = str(Path(__file__).parent.parent / "config" / "filing-rules.yaml")

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def env(tmp_path, monkeypatch):
    downloads = tmp_path / "downloads"
    product_line = tmp_path / "product-line"
    staging = tmp_path / "staging"
    db = tmp_path / "queue.db"
    log = tmp_path / "moves.jsonl"
    learning_db = tmp_path / "learning.db"

    for d in (downloads, product_line, staging):
        d.mkdir()

    monkeypatch.setenv("AGENT_DOWNLOADS_PATH", str(downloads))
    monkeypatch.setenv("AGENT_PRODUCT_LINE_PATH", str(product_line))
    monkeypatch.setenv("AGENT_STAGING_PATH", str(staging))
    monkeypatch.setenv("AGENT_DB_PATH", str(db))
    monkeypatch.setenv("AGENT_LOG_PATH", str(log))
    monkeypatch.setenv("AGENT_GMAIL_CREDENTIALS_PATH", "config/gmail_credentials.json")
    monkeypatch.setenv("AGENT_GMAIL_TOKEN_PATH", "config/gmail_token.json")

    settings = Settings()
    matcher = Matcher(rules_path=RULES_PATH)
    queue = QueueManager(str(db))
    mover = Mover(product_line_path=str(product_line), log_path=str(log), dry_run=False)
    store = LearningStore(str(learning_db))

    return {
        "downloads": downloads,
        "product_line": product_line,
        "settings": settings,
        "matcher": matcher,
        "queue": queue,
        "mover": mover,
        "store": store,
        "log": log,
    }


# ---------------------------------------------------------------------------
# S1-T1 — Classify and enqueue via DownloadsHandler
# ---------------------------------------------------------------------------

TEST_FILES = [
    # (filename, expected_product, expected_subfolder)
    ("APEX_render_v3.png",        "Apex",   "_common/_inbox"),
    ("apex_quote_2026.pdf",       "Apex",   "_common/_inbox"),
    ("swell_quote_2026.pdf",      "Swell",  "_common/_inbox"),
    ("cling_bom_final.xlsx",      "Cling",  "_common/_inbox"),
    ("apex_logo_blue.ai",         "Apex",   "_common/_inbox"),
]


@pytest.mark.parametrize("filename,expected_product,expected_subfolder", TEST_FILES)
def test_handler_classifies_and_enqueues(env, filename, expected_product, expected_subfolder):
    src = env["downloads"] / filename
    src.write_bytes(b"dummy")

    handler = DownloadsHandler(
        matcher=env["matcher"],
        queue=env["queue"],
        settings=env["settings"],
    )
    handler.on_created(FileCreatedEvent(str(src)))

    pending = env["queue"].list_pending()
    assert len(pending) == 1
    item = pending[0]
    assert item["product"] == expected_product
    assert item["subfolder"] == expected_subfolder
    assert item["confidence"] == "HIGH"


def test_handler_enqueues_all_five_test_files(env):
    handler = DownloadsHandler(
        matcher=env["matcher"],
        queue=env["queue"],
        settings=env["settings"],
    )
    for filename, _, _ in TEST_FILES:
        src = env["downloads"] / filename
        src.write_bytes(b"dummy")
        handler.on_created(FileCreatedEvent(str(src)))

    pending = env["queue"].list_pending()
    assert len(pending) == len(TEST_FILES)
    products = {item["product"] for item in pending}
    assert "Apex" in products
    assert "Swell" in products
    assert "Cling" in products


def test_handler_ignores_temp_files(env):
    src = env["downloads"] / "download.crdownload"
    src.write_bytes(b"partial")

    handler = DownloadsHandler(
        matcher=env["matcher"],
        queue=env["queue"],
        settings=env["settings"],
    )
    handler.on_created(FileCreatedEvent(str(src)))

    assert env["queue"].list_pending() == []


# ---------------------------------------------------------------------------
# S1-T2 — Approve flow: files move to correct subfolders, log written
# ---------------------------------------------------------------------------


def test_approve_moves_file_and_writes_log(env):
    src = env["downloads"] / "apex_quote_2026.pdf"
    src.write_bytes(b"pdf-data")

    handler = DownloadsHandler(
        matcher=env["matcher"],
        queue=env["queue"],
        settings=env["settings"],
    )
    handler.on_created(FileCreatedEvent(str(src)))

    pending = env["queue"].list_pending()
    assert len(pending) == 1

    _approve_items(pending, env["queue"], env["mover"])

    dest = env["product_line"] / "_common" / "_inbox" / "apex_quote_2026.pdf"
    assert dest.exists(), f"Expected file at {dest}"

    log_lines = env["log"].read_text().strip().splitlines()
    assert len(log_lines) == 1
    entry = json.loads(log_lines[0])
    assert entry["product"] == "Apex"
    assert entry["subfolder"] == "_common/_inbox"
    assert entry["status"] == "executed"


def test_approve_all_five_files_land_correctly(env):
    handler = DownloadsHandler(
        matcher=env["matcher"],
        queue=env["queue"],
        settings=env["settings"],
    )
    for filename, _, _ in TEST_FILES:
        src = env["downloads"] / filename
        src.write_bytes(b"dummy")
        handler.on_created(FileCreatedEvent(str(src)))

    pending = env["queue"].list_pending()
    assert len(pending) == len(TEST_FILES)

    _approve_items(pending, env["queue"], env["mover"])

    for filename, expected_product, expected_subfolder in TEST_FILES:
        if expected_subfolder == "_common/_inbox":
            dest = env["product_line"] / "_common" / "_inbox" / filename
        else:
            dest = env["product_line"] / expected_product / expected_subfolder / filename
        assert dest.exists(), f"Missing: {dest}"

    log_lines = env["log"].read_text().strip().splitlines()
    assert len(log_lines) == len(TEST_FILES)
    statuses = [json.loads(line)["status"] for line in log_lines]
    assert all(s == "executed" for s in statuses)


# ---------------------------------------------------------------------------
# S1-T2 — Redirect (r DEST) flow: correction recorded, file lands at new dest
# ---------------------------------------------------------------------------


def test_redirect_moves_to_corrected_dest_and_records_correction(env):
    src = env["downloads"] / "apex_render_v3.png"
    src.write_bytes(b"img-data")

    handler = DownloadsHandler(
        matcher=env["matcher"],
        queue=env["queue"],
        settings=env["settings"],
    )
    handler.on_created(FileCreatedEvent(str(src)))

    pending = env["queue"].list_pending()
    assert len(pending) == 1
    item = pending[0]
    assert item["subfolder"] == "_common/_inbox"

    # Operator corrects: should be _Docs/Quotes instead
    _redirect_item(item, "Apex/_Docs/Quotes", env["queue"], env["mover"], env["store"])

    wrong_dest = env["product_line"] / "_common" / "_inbox" / "apex_render_v3.png"
    right_dest = env["product_line"] / "Apex" / "_Docs/Quotes" / "apex_render_v3.png"
    assert not wrong_dest.exists()
    assert right_dest.exists()

    corrections = env["store"].get_corrections()
    assert len(corrections) == 1
    assert corrections[0]["corrected_subfolder"] == "_Docs/Quotes"


def test_handler_routes_sku_file_to_existing_sku_subfolder(env):
    sku_dir = env["product_line"] / "Apex" / "Apex iPad pro 11 - M4 2024 (11PAPX4B)"
    sku_dir.mkdir(parents=True)
    src = env["downloads"] / "apex_datasheet_11PAPX4B.pdf"
    src.write_bytes(b"pdf-data")

    handler = DownloadsHandler(
        matcher=env["matcher"],
        queue=env["queue"],
        settings=env["settings"],
    )
    handler.on_created(FileCreatedEvent(str(src)))

    pending = env["queue"].list_pending()
    assert len(pending) == 1
    item = pending[0]
    assert item["product"] == "Apex"
    assert item["subfolder"] == "Production/Spec Sheet"
    assert item["dest_path"] == str(sku_dir / "Production" / "Spec Sheet" / "apex_datasheet_11PAPX4B.pdf")

    _approve_items(pending, env["queue"], env["mover"])

    assert (sku_dir / "Production" / "Spec Sheet" / "apex_datasheet_11PAPX4B.pdf").exists()
