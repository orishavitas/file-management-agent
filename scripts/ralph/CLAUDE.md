# Ralph Instructions — File Management Agent

## Quality Checks (run before every commit)
1. `uv run pytest tests/ -x` — all tests pass
2. `uv run mypy src/ agent.py --ignore-missing-imports` — no errors
3. `uv run ruff check src/ agent.py` — no errors

## Architecture Rules
- One file = one concern. Max ~150 lines per file.
- All modules communicate via SQLite queue (data/queue.db).
- Settings injected via constructor from src/config.py.
- Use `from loguru import logger` — never print() in src/.
- Import logging setup via `from src.log_setup import setup_logging` (NOT src.logging).

## Current Focus
v1.0.0 — Core pipeline complete. Learning core (v1.1.0) in Chunk 5.

## Iteration Memory
(Updated by Ralph as work proceeds)
