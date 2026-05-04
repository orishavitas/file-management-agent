from src.executor import reviewer
from src.learning.store import LearningStore


class FakeQueue:
    def __init__(self) -> None:
        self.executed: list[int] = []
        self.failed: list[tuple[int, str]] = []

    def mark_executed(self, item_id: int) -> None:
        self.executed.append(item_id)

    def mark_failed(self, item_id: int, error: str) -> None:
        self.failed.append((item_id, error))


class FakeMover:
    def __init__(self, result: str | None = "/dest/file.pdf") -> None:
        self.result = result
        self.calls: list[tuple[str, str, str, str | None]] = []
        self.path_calls: list[tuple[str, str, str, str, str | None]] = []

    def move(
        self,
        source_path: str,
        product: str,
        subfolder: str,
        source_rule: str | None = None,
    ) -> str | None:
        self.calls.append((source_path, product, subfolder, source_rule))
        return self.result

    def move_to_path(
        self,
        source_path: str,
        dest_path: str,
        product: str,
        subfolder: str,
        source_rule: str | None = None,
    ) -> str | None:
        self.path_calls.append((source_path, dest_path, product, subfolder, source_rule))
        return self.result


class FakeStore:
    def __init__(self) -> None:
        self.corrections: list[tuple[str, str | None, str | None, str, str, str | None]] = []
        self.pattern_updates: list[tuple[str, str, str, bool]] = []

    def record_correction(
        self,
        source_path: str,
        original_product: str | None,
        original_subfolder: str | None,
        corrected_product: str,
        corrected_subfolder: str,
        source_rule: str | None = None,
    ) -> None:
        self.corrections.append(
            (
                source_path,
                original_product,
                original_subfolder,
                corrected_product,
                corrected_subfolder,
                source_rule,
            )
        )

    def update_pattern(
        self,
        product: str,
        subfolder: str,
        source_rule: str,
        correct: bool,
    ) -> None:
        self.pattern_updates.append((product, subfolder, source_rule, correct))


def test_redirect_item_records_correction_and_updates_patterns(capsys):
    queue = FakeQueue()
    mover = FakeMover()
    store = FakeStore()
    item = {
        "id": 7,
        "source_path": "/tmp/apex.pdf",
        "product": "Apex",
        "subfolder": "Renderings/01-renders",
        "source_rule": "keyword:render",
    }

    reviewer._redirect_item(item, "Apex/_Docs/Quotes", queue, mover, store)

    assert mover.calls == [
        ("/tmp/apex.pdf", "Apex", "_Docs/Quotes", "keyword:render")
    ]
    assert queue.executed == [7]
    assert store.corrections == [
        (
            "/tmp/apex.pdf",
            "Apex",
            "Renderings/01-renders",
            "Apex",
            "_Docs/Quotes",
            "keyword:render",
        )
    ]
    assert store.pattern_updates == [
        ("Apex", "Renderings/01-renders", "keyword:render", False),
        ("Apex", "_Docs/Quotes", "keyword:render", True),
    ]
    assert "Redirected" in capsys.readouterr().out


def test_redirect_item_rejects_invalid_destination(capsys):
    queue = FakeQueue()
    mover = FakeMover()
    store = FakeStore()
    item = {
        "id": 8,
        "source_path": "/tmp/bad.pdf",
        "product": "Apex",
        "subfolder": "_Docs/Quotes",
        "source_rule": "keyword:quote",
    }

    reviewer._redirect_item(item, "invalid-destination", queue, mover, store)

    assert mover.calls == []
    assert queue.executed == []
    assert store.corrections == []
    assert "Use Product/subfolder" in capsys.readouterr().out


def test_print_list_shows_learned_certainty(tmp_path, capsys):
    store = LearningStore(str(tmp_path / "learning.db"))
    for _ in range(15):
        store.update_pattern("Apex", "_Docs/Quotes", "keyword:quote", correct=True)

    reviewer._print_list(
        [
            {
                "id": 9,
                "source_path": "/tmp/apex_quote.pdf",
                "product": "Apex",
                "subfolder": "_Docs/Quotes",
                "confidence": "HIGH",
                "source_rule": "keyword:quote",
            }
        ],
        store,
    )

    assert "certainty=5" in capsys.readouterr().out


def test_approve_item_uses_resolved_dest_path():
    queue = FakeQueue()
    mover = FakeMover()
    item = {
        "id": 10,
        "source_path": "/tmp/apex_quote.pdf",
        "dest_path": "/product-line/_common/_inbox/apex_quote.pdf",
        "product": "Apex",
        "subfolder": "_common/_inbox",
        "confidence": "HIGH",
        "source_rule": "keyword:quote",
    }

    reviewer._approve_items([item], queue, mover)

    assert mover.path_calls == [
        (
            "/tmp/apex_quote.pdf",
            "/product-line/_common/_inbox/apex_quote.pdf",
            "Apex",
            "_common/_inbox",
            "keyword:quote",
        )
    ]
    assert mover.calls == []
    assert queue.executed == [10]


def test_print_list_shows_common_inbox_destination(capsys):
    reviewer._print_list(
        [
            {
                "id": 11,
                "source_path": "/tmp/apex_quote.pdf",
                "product": "Apex",
                "subfolder": "_common/_inbox",
                "confidence": "HIGH",
                "source_rule": "keyword:quote",
            }
        ]
    )

    assert "_common/_inbox/" in capsys.readouterr().out
