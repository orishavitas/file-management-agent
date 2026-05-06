# Changelog

## 2026-05-06
- Fixed SOP validator false positives: `TEMP` forbidden-substring now uses word-boundary matching so filenames containing "template" no longer trigger errors.
- Added `ignored_product_dirs` to `config/structure-sop.yaml` for shared utility folders (`_Drawings`, `_Docs & Tamplates`, `Accessories`, etc.) that are not product folders and should not be SOP-validated.
- Updated `SOPValidator` to load and honor `ignored_product_dirs` — validator now skips those directories entirely.
- Audit noise reduced: 993 errors → 253 errors, 181 warnings → 27 warnings; remaining 101 are auto-fixable (typos, Key Files casing, bidi marks), 150 are genuine manual-review items (New folder junk, dump files).

## 2026-05-05 (2)
- Smoke-tested `python agent.py audit` against real product line — reports 13 products with missing folders and 993 SOP errors / 181 warnings.
- Smoke-tested `--dry-run` across watch, review, learn, and corrections — all commands respect the flag without errors.
- Fixed `UnicodeEncodeError` on Windows cp1252 consoles: replaced `→` with `->` in `print()` calls in `agent.py` and `src/executor/reviewer.py` (loguru handles encoding separately and was unaffected).
- Marked S1-T3 and S1-T4 done in TODO.

## 2026-05-05
- Added the Helm dashboard as a root-level Next.js 15 App Router app with TypeScript, Tailwind, Auth.js, Drizzle/Neon, TanStack Query provider, Octokit, Vercel helpers, and lucide-based UI.
- Added Helm database schema and initial SQL migration for users/auth tables, projects, sprints, tasks, todos, user integrations, and GitHub/Vercel snapshots.
- Added protected dashboard, project detail, settings, login, Server Actions, provider route handlers, AES-256-GCM token encryption, and scoped Helm verification scripts.
- Added a development-only Auth.js fallback secret so local scaffolding can boot before production secrets are configured.
- Documented Helm setup and environment expectations in `docs/helm-dashboard.md`.

## 2026-05-04
- Engrained repo-local authorization guidance: once a command shape is approved, reuse that approval without asking again unless scope broadens, becomes newly destructive, or tooling requires a fresh prompt.
- Added a Monday SOP violation reporter that posts error-severity audit findings through injectable MCP search/create calls.
- Added `audit --sop --post-monday` CLI wiring and mocked-call tests for payload construction, deduplication, and posting summary output.
- Rewrote incoming-file routing so default approved moves land in `_common/_inbox` instead of product subfolders.
- Added SKU-aware routing to existing SKU folders when a filename contains a SKU code and the subfolder rule is high confidence.
- Updated watcher, Gmail sync, reviewer approval, mover execution, and integration tests to honor queued destination paths.
- Added `scripts/typo_sweep.py`, a dry-run-first SOP cleanup helper for typo rewrites, bidi mark stripping, and trailing-whitespace normalization.

## 2026-05-03
- Ignored local pytest scratch directories and generated egg-info metadata to keep future git status output focused on source changes.
- Engrained deletion safety as a hard truth: deletion requires a verified backup and rollback point first.
- Added repo-local Codex worker setup with safe `workspace-write` approvals, persistent `.codex/state/` handoff files, and PowerShell guard/handoff helpers.
- Assimilated Legion Swarm/vault operating guidance into `AGENTS.md`, including autonomous scoped execution, vault ownership boundaries, and evidence-first completion expectations.
- Renamed the 10-port, Charge station, and Table Stand product entries in `config/filing-rules.yaml` to match the real Dropbox folder names.
- Added filing-rule and classifier regression coverage for the corrected product names.
- Added a read-only SOP validator for machine-checkable product-line structure violations, plus `audit --sop` combined reporting and tests.

## 2026-05-02
- Added `config/structure-sop.yaml` as the machine-checkable Sprint 2 SOP rule set.
- Captured the canonical 7-folder template, naming cleanup rules, product-line aliases, routing thresholds, archive targets, ignored files, and extension/keyword routing from `docs/structure-analysis.md`.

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
