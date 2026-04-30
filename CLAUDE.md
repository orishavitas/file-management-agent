# File Management Agent — Claude Code Rules

## Architecture
- One file = one concern. Max ~150 lines per file.
- All modules communicate via SQLite queue (data/queue.db). No direct cross-module imports except in agent.py.
- Settings injected via constructor from src/config.py. Never use os.environ directly in business logic.
- Use loguru logger: `from loguru import logger`. Never use print() in src/.
- Setup logging via `from src.log_setup import setup_logging` (NOT `src.logging` — avoids stdlib shadow).

## Running
- Package manager: uv. Use `uv run ...` from terminal; in Bash tool `uv` may not be on PATH — use `python -m pytest` directly.
- Run tests: `uv run pytest tests/ -x -v` (or `python -m pytest tests/ -x -v`)
- Type check: `uv run mypy src/ agent.py --ignore-missing-imports`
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

## Known quirks
- `tests/conftest.py` is required — without it `src` is not on sys.path and all tests fail with ModuleNotFoundError.
- Classifier `Matcher` takes single `rules_path` arg pointing to `config/filing-rules.yaml` (not separate products/rules files).
- Learning store uses a separate sibling path derived from `Settings.learning_db_path`, not string replacement.
- `src/log_setup.py` not `src/logging.py` — avoids shadowing Python stdlib `logging` module.

## Required project artifacts
- Update `TODO.md` at sprint end and when a task lands or changes materially.
- Update `CHANGELOG.md` for every meaningful code/doc/workflow change.
- Update `AGENTS.md` with confirmed patterns and gotchas after each significant iteration.
- Produce a session handoff only when asked, using `docs/session-handoff.md`.

## Instruction precedence
- If a repo-local or user-provided `system/agent-instructions` file exists, load and follow it before implementation work.
- If project guidance lives in an external vault, the vault path must be provided explicitly; once provided, its rules/guides are treated as active operating constraints.
