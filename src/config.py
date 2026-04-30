from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="AGENT_",
        env_file_encoding="utf-8",
    )

    downloads_path: str
    product_line_path: str
    staging_path: str = "staging"
    db_path: str = "data/queue.db"
    log_path: str = "logs/moves.jsonl"
    gmail_credentials_path: str = "config/gmail_credentials.json"
    gmail_token_path: str = "config/gmail_token.json"
    gmail_poll_days: int = 7
    dry_run: bool = False

    @property
    def learning_db_path(self) -> str:
        return str(Path(self.db_path).with_name("learning.db"))

    @property
    def learned_rules_path(self) -> str:
        return str(Path(self.db_path).with_name("learned-rules.yaml"))
