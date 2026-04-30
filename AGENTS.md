# Agents Memory — File Management Agent

Updated by Ralph iterations. Records confirmed patterns and gotchas.

## Operating Rules
- Maintain `TODO.md` at sprint end and whenever a task meaningfully changes scope or status.
- Maintain `CHANGELOG.md` whenever code, docs, or workflow behavior changes.
- Maintain this `AGENTS.md` as durable memory: confirmed patterns, gotchas, and handoff-relevant decisions.
- Produce a session handoff only when explicitly requested, using `docs/session-handoff.md` as the template and source of truth.
- If `system/agent-instructions` or project vault guidance is present, load and follow it before making changes. Treat it as higher-priority local operating guidance than ad hoc repo notes.

## Confirmed patterns
- Queue items already persist `source_rule`; execution and logging must preserve it end-to-end or the learning core loses rule fidelity.
- Derived artifact paths should come from `Settings`, not string replacement heuristics in command handlers.
- Review-time redirects are the first real producer for `corrections`; the learning signal should only be recorded after the corrected move succeeds.
- `Scorer` can be integrated at review display time without a queue schema migration, which keeps the wiring small while still surfacing certainty to the operator.
- Gmail learning should fire once per message, before attachment iteration, or sender/label counts will be inflated by multi-attachment emails.
- Mirror import summaries are only useful if unchanged entries are skipped; counting every valid row hides whether a human edit actually changed runtime state.
- Persisting certainty in the queue is not worth the complexity until scoring moves earlier in the pipeline; display-time scoring is the accurate minimal path for the current review-only UX.

## Gotchas
- This environment may not have `uv` or `pytest` installed even though repo instructions assume them; verification may be blocked unless the toolchain is installed.
- `data/queue.db` and `data/learning.db` must stay separate; any `replace("queue.db", "learning.db")` shortcut is unsafe.
- No repo-local `system/agent-instructions` file or `vault` directory was found during the 2026-04-28 resume pass; if those live outside the repo, their path must be provided explicitly.
- The repo passes checks in a local `.venv`, but the global shell still does not provide `uv`; use `.venv/bin/...` or install `uv` before assuming the documented commands work here.
- `Settings.learning_db_path` and `Settings.learned_rules_path` derive from the parent directory of `db_path`, not from the queue filename stem; tests that expect separate learning state must change directories, not just filenames.
