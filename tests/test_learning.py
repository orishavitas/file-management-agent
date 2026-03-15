import pytest
from pathlib import Path
from src.learning.store import LearningStore


@pytest.fixture
def store(tmp_path):
    db_path = str(tmp_path / "learning.db")
    s = LearningStore(db_path)
    return s


def test_record_correction(store):
    store.record_correction(
        source_path="/staging/apex_quote.pdf",
        original_product="Apex",
        original_subfolder="Renderings/01-renders",
        corrected_product="Apex",
        corrected_subfolder="_Docs/Quotes",
        source_rule="ext:.pdf",
    )
    corrections = store.get_corrections(limit=10)
    assert len(corrections) == 1
    assert corrections[0]["corrected_subfolder"] == "_Docs/Quotes"


def test_update_pattern_correct(store):
    store.update_pattern("Apex", "_Docs/Quotes", "keyword:quote", correct=True)
    store.update_pattern("Apex", "_Docs/Quotes", "keyword:quote", correct=True)
    patterns = store.get_patterns("Apex")
    assert len(patterns) == 1
    assert patterns[0]["correct_count"] == 2
    assert patterns[0]["wrong_count"] == 0


def test_update_pattern_wrong(store):
    store.update_pattern("Swell", "Renderings/01-renders", "ext:.png", correct=False)
    patterns = store.get_patterns("Swell")
    assert patterns[0]["wrong_count"] == 1


def test_upsert_gmail_sender(store):
    store.upsert_sender("supplier@example.com", product="Apex", increment_count=True)
    store.upsert_sender("supplier@example.com", product="Apex", increment_count=True)
    sender = store.get_sender("supplier@example.com")
    assert sender is not None
    assert sender["message_count"] == 2
    assert sender["product"] == "Apex"


def test_upsert_gmail_label(store):
    store.upsert_label("quote", product="Apex", subfolder="_Docs/Quotes")
    label = store.get_label("quote")
    assert label is not None
    assert label["subfolder"] == "_Docs/Quotes"


def test_get_patterns_empty(store):
    result = store.get_patterns("NonExistentProduct")
    assert result == []


# ===== Scorer Tests =====

from src.learning.scorer import Scorer


class TestScorer:

    def test_high_confidence_no_history_returns_3(self, tmp_path):
        store = LearningStore(str(tmp_path / "l.db"))
        scorer = Scorer(store)
        result = scorer.score("Apex", "_Docs/Quotes", "keyword:quote", "HIGH", static_certainty=5)
        assert result == 3  # No history yet → conservative

    def test_high_confidence_with_good_history_returns_high(self, tmp_path):
        store = LearningStore(str(tmp_path / "l.db"))
        scorer = Scorer(store)
        # Simulate 15 correct moves
        for _ in range(15):
            store.update_pattern("Apex", "_Docs/Quotes", "keyword:quote", correct=True)
        result = scorer.score("Apex", "_Docs/Quotes", "keyword:quote", "HIGH", static_certainty=5)
        assert result == 5

    def test_low_confidence_always_returns_1(self, tmp_path):
        store = LearningStore(str(tmp_path / "l.db"))
        scorer = Scorer(store)
        # Even with perfect history, LOW confidence stays low
        for _ in range(20):
            store.update_pattern("Apex", "_Docs", "no_product_match", correct=True)
        result = scorer.score("Apex", "_Docs", "no_product_match", "LOW", static_certainty=1)
        assert result == 1

    def test_conflict_returns_1(self, tmp_path):
        store = LearningStore(str(tmp_path / "l.db"))
        scorer = Scorer(store)
        # More wrong than correct → conflict
        for _ in range(3):
            store.update_pattern("Swell", "Renderings/01-renders", "ext:.png", correct=True)
        for _ in range(8):
            store.update_pattern("Swell", "Renderings/01-renders", "ext:.png", correct=False)
        result = scorer.score("Swell", "Renderings/01-renders", "ext:.png", "MEDIUM", static_certainty=2)
        assert result == 1
