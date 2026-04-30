# Changelog

## 2026-04-30
- Added `tests/test_integration.py` — 10 end-to-end integration tests covering Sprint 1 S1-T1 and S1-T2.
- Tests exercise the full `watch → classify → enqueue → approve/redirect` pipeline using real filing rules and tmp_path isolation.
- Confirms all 5 representative product filenames (Apex, Swell, Cling) classify correctly with HIGH confidence.
- Confirms batch-approve moves files to correct `product-line/Product/subfolder/` destinations and writes `moves.jsonl` entries.
- Confirms redirect flow moves to corrected destination and records the correction in LearningStore.
- Confirms temp files (`.crdownload`) are ignored by the watcher handler.
- Created `.env` from `.env.example` with real local paths.

## 2026-04-28
- Fixed the review execution path to pass `source_rule` into `Mover` and persist it in `moves.jsonl` for both executed and failed moves.
- Added derived `Settings.learning_db_path` and `Settings.learned_rules_path`, and updated CLI commands to use them instead of brittle string replacement.
- Hardened learning mirror import handling for malformed YAML and replaced the private store connection dependency with a public product listing method.
- Added/updated tests for mover log contents and derived settings paths.
- Added repo operating artifacts and conventions for `TODO.md`, `CHANGELOG.md`, `AGENTS.md`, and the handoff template.
- Added explicit instruction-precedence rules for `system/agent-instructions` and external vault guidance when present or provided.
- Added a review-session redirect flow that records corrections, updates learned pattern counts, and moves the file to the corrected destination.
- Wired `Scorer` into the review list so pending items now surface `certainty=N` at display time.
- Added reviewer tests for redirect learning behavior and review-list certainty display.
- Installed a local `.venv` toolchain for verification and brought repo checks back to green (`pytest`, `mypy`, `ruff`).
- Wired `GmailFetcher` to run the learning extractor once per fetched message so sender and label signals are stored during sync.
- Added a focused Gmail fetcher test covering sender/label learning side effects during message processing.
- Added CLI tests for `cmd_learn` export/import and `cmd_corrections`, plus mirror tests covering no-op imports and changed-entry imports.
- Fixed `import_from_yaml()` so unchanged mirror entries are skipped instead of being counted as updates.
- Added sync-level Gmail coverage to prove duplicate query hits still learn sender/label signals only once through the public `sync()` path.
- Recorded the repo decision to keep certainty display-only until enqueue-time scoring and a queue schema migration are worth the added complexity.
