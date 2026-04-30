from argparse import Namespace

import agent
from src.learning.mirror import export_to_yaml
from src.learning.store import LearningStore


def _set_env(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("AGENT_DOWNLOADS_PATH", str(tmp_path / "downloads"))
    monkeypatch.setenv("AGENT_PRODUCT_LINE_PATH", str(tmp_path / "product-line"))
    monkeypatch.setenv("AGENT_STAGING_PATH", str(tmp_path / "staging"))
    monkeypatch.setenv("AGENT_DB_PATH", str(tmp_path / "queue.db"))
    monkeypatch.setenv("AGENT_LOG_PATH", str(tmp_path / "moves.jsonl"))
    monkeypatch.setenv("AGENT_GMAIL_CREDENTIALS_PATH", str(tmp_path / "gmail_credentials.json"))
    monkeypatch.setenv("AGENT_GMAIL_TOKEN_PATH", str(tmp_path / "gmail_token.json"))


def test_cmd_learn_exports_patterns_from_move_log(tmp_path, monkeypatch, capsys):
    _set_env(monkeypatch, tmp_path)
    log_path = tmp_path / "moves.jsonl"
    log_path.write_text(
        '{"status":"executed","product":"Apex","subfolder":"_Docs/Quotes","source_rule":"keyword:quote"}\n',
        encoding="utf-8",
    )

    agent.cmd_learn(Namespace(import_yaml=False))

    output = capsys.readouterr().out
    assert "Updated 1 patterns from move log." in output
    assert (tmp_path / "learned-rules.yaml").exists()


def test_cmd_corrections_prints_recent_entries(tmp_path, monkeypatch, capsys):
    _set_env(monkeypatch, tmp_path)
    store = LearningStore(str(tmp_path / "learning.db"))
    store.record_correction(
        source_path=str(tmp_path / "staging" / "quote.pdf"),
        original_product="Apex",
        original_subfolder="Renderings/01-renders",
        corrected_product="Apex",
        corrected_subfolder="_Docs/Quotes",
        source_rule="keyword:render",
    )

    agent.cmd_corrections(Namespace())

    output = capsys.readouterr().out
    assert "Recent corrections (1):" in output
    assert "quote.pdf: Apex/Renderings/01-renders → Apex/_Docs/Quotes" in output


def test_cmd_learn_import_reads_mirror_file(tmp_path, monkeypatch, capsys):
    _set_env(monkeypatch, tmp_path)
    store = LearningStore(str(tmp_path / "learning.db"))
    store.update_pattern("Apex", "_Docs/Quotes", "keyword:quote", correct=True)
    mirror_path = tmp_path / "learned-rules.yaml"
    export_to_yaml(store, str(mirror_path))

    other_dir = tmp_path / "other"
    other_dir.mkdir()
    monkeypatch.setenv("AGENT_DB_PATH", str(other_dir / "queue.db"))
    other_mirror = other_dir / "learned-rules.yaml"
    other_mirror.write_text(mirror_path.read_text(encoding="utf-8"), encoding="utf-8")

    agent.cmd_learn(Namespace(import_yaml=True))

    output = capsys.readouterr().out
    assert "Imported" in output
    imported_store = LearningStore(str(other_dir / "learning.db"))
    assert imported_store.get_patterns("Apex")
