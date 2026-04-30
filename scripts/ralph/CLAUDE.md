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

## Required project artifacts
- Update `TODO.md` at sprint end and when a task is completed or materially re-scoped.
- Update `CHANGELOG.md` for each meaningful change set.
- Update root `AGENTS.md` with durable memory after significant work.
- Produce a session handoff only when explicitly requested, following `docs/session-handoff.md`.

## Instruction precedence
- Load and follow `system/agent-instructions` first if it exists in the repo or is provided by the user.
- If the project uses an external vault for rules/guides, that path must be provided and then treated as active guidance for all subsequent work.
