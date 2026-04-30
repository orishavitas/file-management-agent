from src.config import Settings


def test_settings_loads_from_env(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENT_DOWNLOADS_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_PRODUCT_LINE_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_DB_PATH", str(tmp_path / "queue.db"))
    monkeypatch.setenv("AGENT_LOG_PATH", str(tmp_path / "moves.jsonl"))
    monkeypatch.setenv("AGENT_STAGING_PATH", str(tmp_path / "staging"))
    monkeypatch.setenv("AGENT_GMAIL_CREDENTIALS_PATH", "config/gmail_credentials.json")
    monkeypatch.setenv("AGENT_GMAIL_TOKEN_PATH", "config/gmail_token.json")

    s = Settings()
    assert str(tmp_path) in s.downloads_path
    assert s.dry_run is False
    assert s.learning_db_path == str(tmp_path / "learning.db")
    assert s.learned_rules_path == str(tmp_path / "learned-rules.yaml")


def test_settings_dry_run_flag(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENT_DOWNLOADS_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_PRODUCT_LINE_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_DB_PATH", str(tmp_path / "queue.db"))
    monkeypatch.setenv("AGENT_LOG_PATH", str(tmp_path / "moves.jsonl"))
    monkeypatch.setenv("AGENT_STAGING_PATH", str(tmp_path / "staging"))
    monkeypatch.setenv("AGENT_GMAIL_CREDENTIALS_PATH", "config/gmail_credentials.json")
    monkeypatch.setenv("AGENT_GMAIL_TOKEN_PATH", "config/gmail_token.json")
    monkeypatch.setenv("AGENT_DRY_RUN", "true")

    s = Settings()
    assert s.dry_run is True
