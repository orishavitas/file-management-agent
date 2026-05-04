# Work Plan — File Management Agent
**Date:** 2026-04-28  
**Status:** MVP code complete → finishing integration, hardening, and ship

---

## Current State

All core modules are implemented and 40 unit tests pass:
- `agent.py` — all 6 CLI commands wired (`watch`, `review`, `audit`, `sync`, `learn`, `corrections`)
- `src/watcher/` — watchdog-based file monitor
- `src/classifier/` — 2-stage product + subfolder matcher
- `src/queue/` — SQLite WAL queue
- `src/executor/` — mover + terminal review UI
- `src/auditor/` — folder scanner + markdown reporter
- `src/gmail/` — OAuth2 auth + 4-tier Gmail fetcher
- `src/learning/` — pattern store, extractor, scorer, YAML mirror
- `config/filing-rules.yaml` — 22 products, 30 rules, 3 folder templates

**Remaining work:** end-to-end integration testing, Gmail credential wiring, `products.yaml` → `filing-rules.yaml` alignment in docs, and production hardening.

---

## Sprint 1 — End-to-End Integration (local, no external APIs)

**Goal:** Prove the full `watch → classify → review → move` pipeline works on real files.

### Tasks

**S1-T1: Smoke-test `python agent.py watch` against real Downloads folder**
- Set up `.env` from `.env.example` with real local paths
- Drop 5 test files into Downloads matching known products (e.g., `APEX_render_v3.png`, `swell_quote_2026.pdf`)
- Confirm watcher detects them, classifier routes them correctly, items appear in queue
- Acceptance: `python agent.py review` shows all 5 items with correct product + subfolder

**S1-T2: Smoke-test `python agent.py review` batch-approve flow**
- From the queue populated in S1-T1, run `review`
- Test commands: `a1` (approve 1), `a` (approve all), `s` (skip), `q` (quit)
- Confirm: files moved to correct Dropbox subfolders, `logs/moves.jsonl` entries written, queue status updated
- Acceptance: all moved files land in correct `product line_23.10.19/[Product]/[subfolder]/` paths

**S1-T3: Smoke-test `python agent.py audit`**
- Run against real `product line_23.10.19/` folder
- Confirm report generated at `reports/audit_YYYY-MM-DD.md`
- Verify all 22 products appear, missing folders identified
- Acceptance: report file created, no crash, gap count is non-zero (expected given 3/22 compliance rate)

**S1-T4: Smoke-test `--dry-run` flag across all commands**
- Run `python agent.py watch --dry-run`, `review --dry-run`, `audit --dry-run`
- Confirm: no files moved, no folders created, log entries show `dry_run=true`
- Acceptance: Dropbox state unchanged after full dry-run pass

**S1-T5: Fix any classification errors found in S1-T1/T2**
- Capture any mis-routed files from the real run
- Add / adjust rules in `config/filing-rules.yaml` as needed
- Add regression tests for each mis-route found
- Acceptance: same 5 test files classify correctly after fix, all tests still pass

---

## Sprint 2 — Gmail Integration

**Goal:** Wire OAuth credentials, prove `sync --source gmail` fetches and classifies real attachments.

### Tasks

**S2-T1: Set up Gmail OAuth credentials**
- Create OAuth2 credentials in Google Cloud Console (project already exists at ori@compulocks.com)
- Download `credentials.json` → `config/gmail_credentials.json` (gitignored)
- Set `AGENT_GMAIL_CREDENTIALS_PATH` in `.env`
- Run `python agent.py sync --source gmail --dry-run --days 1` to trigger browser OAuth flow
- Save resulting token to `config/gmail_token.json`
- Acceptance: token file created, no auth errors

**S2-T2: Smoke-test Gmail attachment fetch**
- Run `python agent.py sync --source gmail --days 7`
- Confirm: attachments matching known products fetched to `staging/`, classified, enqueued
- Acceptance: at least 1 real attachment routed correctly; staging files cleaned after queue insert

**S2-T3: Test 4-tier query strategy coverage**
- Check logs to verify which tier matched for each email (label / sender / product keyword / has:attachment fallback)
- Confirm no duplicate message IDs across tiers
- Acceptance: log shows tier used per message, no duplicate IDs in queue

**S2-T4: Validate rate limit safety**
- Run sync against 30 days of email
- Confirm no `429 Too Many Requests` errors (quota = 250 units/s, daily batch well under limit)
- Acceptance: run completes without quota errors; total messages processed logged

**S2-T5: Integration test for full Gmail → move flow**
- Sync real attachments → run `review` → approve → confirm files land in Dropbox
- Acceptance: end-to-end flow completes, `moves.jsonl` contains entries sourced from `gmail`

---

## Sprint 3 — Hardening & Ship

**Goal:** Production-ready: robust error handling, clean config, no secrets exposure, operator runbook.

### Tasks

**S3-T1: Verify no secrets in any output or log**
- Audit `logs/moves.jsonl` after Sprint 1+2 runs — confirm no paths expose tokens or credentials
- Check logger output for any accidental token/credential leakage
- Acceptance: `grep -r "CLIENT_ID\|CLIENT_SECRET\|token\|password" logs/` returns zero hits on credential values

**S3-T2: Locked-file handling validation**
- Drop a file into Downloads that is held open by another process
- Confirm: watcher retries 3x with 0.5s delay, then logs failure and continues (no crash)
- Acceptance: queue shows `status=failed`, error logged, watcher continues monitoring

**S3-T3: Missing-destination folder creation prompt**
- Approve a move where the destination subfolder does not exist yet
- Confirm: executor creates missing folder (with confirmation prompt if interactive), logs `mkdir` action
- Acceptance: folder created, file moved, log entry includes `created_dirs=true`

**S3-T4: Populate `config/products.yaml` as deprecated alias (or remove doc references)**
- Architecture.md references `config/products.yaml` but actual source is `config/filing-rules.yaml`
- Update Architecture.md and PRD.md to reference `filing-rules.yaml` throughout
- Acceptance: no dangling references to `products.yaml` in docs

**S3-T5: Update `docs/Roadmap.md` with real sprint status**
- Fill in backlog with tasks from this work plan
- Mark Sprint 1 items as done once completed
- Acceptance: Roadmap reflects actual state, not template placeholders

**S3-T6: Write operator runbook in README.md**
- Section: First-time setup (`.env`, Gmail OAuth, verify Dropbox path)
- Section: Daily workflow (`watch` command, `review` session, expected output)
- Section: Weekly workflow (`audit` command, reading the gap report)
- Section: Troubleshooting (common errors, where logs live, how to reset queue)
- Acceptance: a new operator can get to first successful move in <15 minutes following the README

**S3-T7: Add integration test for `agent.py` CLI dispatch**
- Test each CLI command (`watch`, `review`, `audit`, `sync`, `learn`, `corrections`) with `--help` or `--dry-run`
- Use subprocess or click test runner
- Acceptance: all commands reachable without ImportError, `--help` returns 0 exit code

---

## Backlog (Post-MVP)

| Priority | Task |
|----------|------|
| P1 | Monday.com integration — create board items for newly moved files |
| P1 | Auto-move high-confidence (≥4) files without review prompt (opt-in via config) |
| P2 | Google Drive folder as additional inbox source |
| P2 | Notification hook (desktop toast or Slack) when queue exceeds N items |
| P3 | Web UI for review session (replaces terminal UI) |
| P3 | Multi-user / team mode |

---

## Definition of Done (MVP)

- [ ] `python agent.py watch` detects new Downloads files and classifies them
- [ ] `python agent.py review` shows pending list, batch-approve works (`a`, `a10`, `s`, `q`)
- [ ] `python agent.py audit` outputs gap report for all 22 products
- [ ] `python agent.py sync --source gmail` fetches and classifies Gmail attachments
- [ ] Move log written correctly; dry-run mode leaves no side effects
- [ ] No API tokens or secrets exposed in any log or output
- [ ] README runbook: new operator reaches first successful move in <15 min
- [ ] All 40+ unit tests pass; integration tests pass on real paths

---

## Quality Gates (run before every commit)

```bash
uv run pytest tests/ -x -v
uv run mypy src/ agent.py --ignore-missing-imports
uv run ruff check src/ agent.py
```
