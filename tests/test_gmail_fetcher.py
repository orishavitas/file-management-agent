from pathlib import Path
from types import SimpleNamespace

from src.gmail.fetcher import GmailFetcher
from src.learning.extractor import PatternExtractor
from src.learning.store import LearningStore


class FakeExecute:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def execute(self) -> dict:
        return self.payload


class FakeMessages:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def get(self, userId: str, msgId: str, format: str) -> FakeExecute:
        return FakeExecute(self.payload)


class FakeUsers:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def messages(self) -> FakeMessages:
        return FakeMessages(self.payload)


class FakeService:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def users(self) -> FakeUsers:
        return FakeUsers(self.payload)


class FakeQueue:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def enqueue(
        self,
        source_path: str,
        dest_path: str,
        product: str,
        subfolder: str,
        confidence: str,
        source_rule: str,
    ) -> None:
        self.calls.append(
            {
                "source_path": source_path,
                "dest_path": dest_path,
                "product": product,
                "subfolder": subfolder,
                "confidence": confidence,
                "source_rule": source_rule,
            }
        )


class FakeMatcher:
    def classify(
        self,
        source_path: str,
        product_line_path: str | None = None,
    ) -> SimpleNamespace:
        return SimpleNamespace(
            product="Apex",
            subfolder="_common/_inbox",
            dest_path=str(Path(product_line_path or "") / "_common" / "_inbox" / Path(source_path).name),
            confidence="HIGH",
            source_rule="keyword:quote",
        )


def test_process_message_extracts_learning_signals(tmp_path):
    payload = {
        "labelIds": ["CATEGORY_QUOTES", "INBOX"],
        "payload": {
            "headers": [{"name": "From", "value": "Supplier <supplier@example.com>"}],
            "parts": [
                {
                    "filename": "quote.pdf",
                    "body": {"attachmentId": "att-1"},
                }
            ],
        },
    }
    store = LearningStore(str(tmp_path / "learning.db"))
    fetcher = GmailFetcher.__new__(GmailFetcher)
    fetcher._service = FakeService(payload)
    fetcher.matcher = FakeMatcher()
    fetcher.queue = FakeQueue()
    fetcher.settings = SimpleNamespace(
        staging_path=str(tmp_path / "staging"),
        product_line_path=str(tmp_path / "product-line"),
    )
    fetcher.learning_extractor = PatternExtractor(store)
    fetcher._download_attachment = lambda msg_id, attach_id: b"pdf-bytes"

    enqueued = fetcher._process_message("msg-1")

    assert enqueued == 1
    assert store.get_sender("supplier@example.com") is not None
    label = store.get_label("quotes")
    assert label is not None
    assert len(fetcher.queue.calls) == 1
    assert Path(fetcher.queue.calls[0]["source_path"]).exists()


def test_sync_deduplicates_query_hits_and_learns_once(tmp_path):
    payload = {
        "labelIds": ["CATEGORY_QUOTES", "INBOX"],
        "payload": {
            "headers": [{"name": "From", "value": "Supplier <supplier@example.com>"}],
            "parts": [
                {
                    "filename": "quote.pdf",
                    "body": {"attachmentId": "att-1"},
                }
            ],
        },
    }
    store = LearningStore(str(tmp_path / "learning.db"))
    fetcher = GmailFetcher.__new__(GmailFetcher)
    fetcher._service = FakeService(payload)
    fetcher.matcher = FakeMatcher()
    fetcher.queue = FakeQueue()
    fetcher.settings = SimpleNamespace(
        staging_path=str(tmp_path / "staging"),
        product_line_path=str(tmp_path / "product-line"),
    )
    fetcher.learning_extractor = PatternExtractor(store)
    fetcher._download_attachment = lambda msg_id, attach_id: b"pdf-bytes"
    fetcher._build_queries = lambda days: ["q1", "q2"]
    fetcher._search = lambda query: [{"id": "msg-1"}]
    fetcher._already_processed = lambda msg_id: False

    enqueued = fetcher.sync(days=7)

    assert enqueued == 1
    sender = store.get_sender("supplier@example.com")
    assert sender is not None
    assert sender["message_count"] == 1
    assert len(fetcher.queue.calls) == 1
