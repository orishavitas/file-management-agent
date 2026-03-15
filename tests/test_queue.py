import pytest
from pathlib import Path
from src.queue.schema import init_db
from src.queue.manager import QueueManager


@pytest.fixture
def db_path(tmp_path):
    path = str(tmp_path / "test_queue.db")
    init_db(path)
    return path


def test_enqueue_and_count(db_path):
    q = QueueManager(db_path)
    q.enqueue(
        source_path="/downloads/apex_render.png",
        dest_path="/dropbox/Apex/Renderings/01-renders/apex_render.png",
        product="Apex",
        subfolder="Renderings/01-renders",
        confidence="HIGH",
        source_rule="extension:.png",
    )
    assert q.count_pending() == 1


def test_claim_next(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/file.pdf", "/dst/file.pdf", "Apex", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    assert item is not None
    assert item["status"] == "processing"
    assert item["product"] == "Apex"


def test_claim_next_empty(db_path):
    q = QueueManager(db_path)
    assert q.claim_next() is None


def test_mark_executed(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/a.pdf", "/dst/a.pdf", "Swell", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    q.mark_executed(item["id"])
    assert q.count_pending() == 0


def test_mark_failed(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/b.pdf", "/dst/b.pdf", "Swell", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    q.mark_failed(item["id"], "File locked")
    pending = q.list_pending(limit=10)
    assert len(pending) == 0


def test_list_pending_limit(db_path):
    q = QueueManager(db_path)
    for i in range(5):
        q.enqueue(f"/src/{i}.pdf", f"/dst/{i}.pdf", "Apex", "_Docs", "MEDIUM", "ext:.pdf")
    assert len(q.list_pending(limit=3)) == 3
    assert len(q.list_pending(limit=10)) == 5


def test_mark_approved(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/c.pdf", "/dst/c.pdf", "Apex", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    q.mark_approved(item["id"])
    approved = q.list_approved()
    assert len(approved) == 1
    assert approved[0]["status"] == "approved"


def test_mark_skipped(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/d.pdf", "/dst/d.pdf", "Swell", "_Docs", "LOW", "no_product_match")
    item = q.list_pending(limit=1)[0]
    q.mark_skipped(item["id"])
    assert q.count_pending() == 0
