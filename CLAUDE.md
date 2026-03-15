# File Management Agent — Claude Code Rules

## Architecture
- One file = one concern. Max ~150 lines per file.
- All modules communicate via SQLite queue (data/queue.db). No direct cross-module imports except in agent.py.
- Settings injected via constructor from src/config.py. Never use os.environ directly in business logic.
- Use loguru logger: `from loguru import logger`. Never use print() in src/.
- Setup logging via `from src.log_setup import setup_logging` (NOT `src.logging` — avoids stdlib shadow).

## Running
- Package manager: uv. Always `uv run pytest`, `uv run python agent.py`, etc.
- Run tests: `uv run pytest tests/ -x -v`
- Type check: `uv run mypy src/ agent.py`
- Lint: `uv run ruff check src/ agent.py`

## Quality gates (must pass before committing)
1. `uv run pytest tests/ -x` — all pass
2. `uv run mypy src/ agent.py --ignore-missing-imports` — no errors
3. `uv run ruff check src/ agent.py` — no errors

## Config files
- config/filing-rules.yaml — single human-editable source of truth (products + rules merged)
- .env — secrets + paths. Never commit. See .env.example.

## Paths
- All paths from Settings (src/config.py), not hardcoded.
- Dropbox product line: AGENT_PRODUCT_LINE_PATH env var.
- Downloads inbox: AGENT_DOWNLOADS_PATH env var.
