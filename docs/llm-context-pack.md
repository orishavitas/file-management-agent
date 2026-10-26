# LLM Context Pack - file-management-agent

Date: 2026-05-18  
Purpose: give another LLM enough context to understand what this repo is, what has already been built, what operating rules must be preserved, and what the next work should be.

## How To Use This Pack

Paste this file into the target LLM and use this prompt:

```text
You are reviewing the file-management-agent repo. Use the attached context pack as the source of truth. First summarize what the repo does, what has already been completed, and what is still pending. Then recommend the next implementation sequence. Preserve the safety rules: no deletion without backup and rollback, no direct live Dropbox mutation unless explicitly approved, and keep TODO.md, CHANGELOG.md, AGENTS.md, and .codex/state current when work lands.
```

Recommended attachments if the target LLM can accept more files:
- `docs/filing-system-architecture-review.html` for the presentation-ready visual review.
- `docs/structure-analysis.md` for the full SOP analysis.
- `config/filing-rules.yaml` and `config/structure-sop.yaml` for exact routing/SOP rules.
- `CHANGELOG.md`, `TODO.md`, `AGENTS.md`, `CLAUDE.md`, and `.codex/state/LAST_RUN.md` for current project state.

## Executive Summary

This repo contains two coexisting systems:

1. Python file-management agent:
   - Watches Downloads and Gmail attachments.
   - Classifies files by product and file type.
   - Queues proposed moves in SQLite.
   - Lets a human review/approve/redirect moves.
   - Moves approved files into the Dropbox product-line tree.
   - Audits the product-line folder structure against SOP rules.
   - Learns from approved moves, Gmail sender/label signals, and review corrections.

2. Helm dashboard:
   - Root-level Next.js app inside the same repo.
   - Developer command center for project status, sprints, tasks, todos, GitHub PRs, and Vercel deploy state.
   - Uses Auth.js, Drizzle/Neon, GitHub App integration, Vercel token storage, and local UI components.

Current state:
- Python MVP core is mostly complete.
- Sprint 1 local watch/review/audit flows have test coverage and smoke evidence.
- Sprint 2 SOP enforcement is complete.
- The filing-system architecture review HTML exists and explains current structure, problems, optimization proposals, Apex example, and BrandMe V2 example.
- Helm dashboard scaffold is implemented but still needs live Neon/auth/provider smoke tests.
- Gmail OAuth setup is still pending because it requires browser credentials flow.
- Graphify CLI is currently not on PATH in this shell, so graph refresh for the latest HTML work is blocked.

## Non-Negotiable Operating Rules

Source files: `AGENTS.md`, `CLAUDE.md`, `.codex/state/DECISIONS.md`

- Update `TODO.md` whenever task status or scope changes materially.
- Update `CHANGELOG.md` for meaningful code, doc, or workflow changes.
- Update `AGENTS.md` with durable confirmed patterns and gotchas after significant iterations.
- Use `.codex/state/TASK_STATE.md`, `.codex/state/LAST_RUN.md`, and `.codex/state/DECISIONS.md` as long-task handoff state.
- Session handoff is only produced when explicitly requested, using `docs/session-handoff.md`.
- Direct user tasks proceed under repo-local guidance; this repo currently has no `.agent-harness/inbox/`.
- Do not delete files or folders as a first action. If deletion is required, create and verify a backup plus rollback point before removing anything.
- Git non-destructive operations are allowed by default. Destructive git operations require backup/rollback first.
- Once a command shape has been approved in this repo, reuse that approval for the same shape unless broader, destructive, or tooling requires a fresh approval.
- No live Dropbox renames or deletion without explicit approval.
- `scripts/typo_sweep.py` is dry-run by default. Live mode requires explicit `--no-dry-run`.
- `audit --sop` is read-only.
- Monday posting must be mocked in tests; real board posting is a side effect, not a test dependency.
- Use repo-local bounded Codex mode: `workspace-write` plus `on-request`; no full-access/no-approval mode on the host.

## Baseline File Manifest

### Project Control And Agent Guidance

| File | Role | LLM action |
|---|---|---|
| `AGENTS.md` | Codex operating memory, confirmed patterns, gotchas, Graphify rule. | Treat as durable repo contract. |
| `CLAUDE.md` | Claude Code engineering rules, quality gates, architecture constraints. | Treat as implementation contract. |
| `TODO.md` | Current backlog and completed work. | Use for next-work planning. |
| `CHANGELOG.md` | Historical changes and evidence of what landed. | Use to reconstruct completed work. |
| `.codex/state/DECISIONS.md` | Durable decisions and safety constraints. | Preserve these decisions. |
| `.codex/state/TASK_STATE.md` | Current objective and smallest safe next step. | May be stale; compare with TODO and LAST_RUN. |
| `.codex/state/LAST_RUN.md` | Latest run evidence, commands, blockers, next safe step. | Use as current execution state. |
| `docs/session-handoff.md` | Handoff template. | Use only if asked to produce handoff. |

### Product, Architecture, And Roadmap

| File | Role | LLM action |
|---|---|---|
| `README.md` | Top-level map of Python agent and Helm dashboard. | Start here for orientation. |
| `docs/WORK_PLAN.md` | Original MVP/Sprint roadmap. | Compare against TODO/CHANGELOG for current state. |
| `docs/PRD.md` | Product requirements for the Python agent. | Use for intended user journeys and success criteria. |
| `docs/MRD.md` | Market/business framing. | Optional unless discussing why the agent exists. |
| `docs/Architecture.md` | Original architecture. | Use carefully; some names are stale (`products.yaml` became `filing-rules.yaml`). |
| `docs/Roadmap.md` | Lightweight roadmap stub. | Low value; TODO and WORK_PLAN are more current. |
| `docs/learning-core-design.md` | Learning system design. | Useful for future certainty/auto-approval work. |
| `docs/helm-dashboard.md` | Helm app stack and live-use notes. | Use for dashboard continuation. |

### Filing System SOP And Review Artifacts

| File | Role | LLM action |
|---|---|---|
| `docs/structure-analysis.md` | Governing SOP analysis from live product-line structure. | Primary source for folder structure rules. |
| `docs/product-line-structure.md` | Raw product-line scan. | Use for evidence if exact folder examples are needed. |
| `docs/sprint-2-sop-enforcement.md` | Sprint 2 execution packet and acceptance criteria. | Shows how SOP work was implemented. |
| `config/structure-sop.yaml` | Machine-checkable SOP. | Use as exact validator input. |
| `config/filing-rules.yaml` | Product and routing rule source of truth. | Use as exact classifier input. |
| `docs/filing-system-architecture-review.html` | Presentation-ready review of current/proposed structure. | Use for stakeholder explanation. |

### Runtime, Tooling, And Env

| File | Role | LLM action |
|---|---|---|
| `pyproject.toml` | Python dependencies and dev tooling. | Note Python version is `>=3.14`, while docs mention 3.11+. Verify before changing. |
| `.env.example` | Required environment variables for both systems. | Never replace with real secrets. |
| `package.json` | Helm dashboard scripts and dependencies. | Use for web app verification. |
| `drizzle.config.ts` | Drizzle schema/migration config. | Use for Neon migration work. |
| `next.config.ts` | Next.js config. | Low complexity. |
| `graphify-out/GRAPH_REPORT.md` | Code graph summary. | Read before architecture/codebase questions. |

### Helpers

| File | Role | LLM action |
|---|---|---|
| `scripts/codex-guard.ps1` | Pre-worker guard. | Run before handing work to an interactive Codex worker. |
| `scripts/codex-handoff.ps1` | Handoff helper. | Run before stopping/transferring partially completed work. |
| `scripts/typo_sweep.py` | Dry-run-first folder cleanup tool. | Do not run live without explicit approval. |

## Current Repo Shape

Python agent directories:
- `agent.py`: CLI entrypoint.
- `src/classifier/`: product and subfolder matching.
- `src/watcher/`: Downloads watcher.
- `src/gmail/`: Gmail OAuth and attachment fetch.
- `src/queue/`: SQLite pending queue.
- `src/executor/`: mover and review UI.
- `src/auditor/`: structure scanner, SOP validator, report writer.
- `src/learning/`: learning store, extractor, scorer, mirror.
- `src/reporter/`: Monday SOP violation reporter.
- `config/`: human-editable classification and SOP rules.
- `tests/`: unit/integration coverage.

Helm dashboard directories:
- `app/`: Next.js App Router routes.
- `components/`: UI components.
- `lib/`: auth, database, actions, integrations, encryption, view models.
- `drizzle/`: SQL migrations.

## What Was Built

### Python Agent Core

Completed:
- CLI commands: `watch`, `review`, `audit`, `sync`, `learn`, `corrections`.
- Watcher pipeline: file creation -> classify -> enqueue.
- Review pipeline: list pending moves, approve, skip, redirect.
- Move execution: create destination when needed, move file, update queue, log JSONL.
- SQLite queue with WAL mode.
- Config-driven matcher using `config/filing-rules.yaml`.
- Gmail fetcher with learning signal extraction.
- Learning store, corrections, mirror import/export, and certainty display.
- Mover log preserves `source_rule`.
- Settings derive `learning_db_path` and `learned_rules_path` safely.
- Display-time certainty scoring is implemented; queue certainty persistence is intentionally deferred.

### SOP Enforcement

Completed:
- `config/structure-sop.yaml` created from `docs/structure-analysis.md`.
- Read-only `SOPValidator` added.
- `agent.py audit --sop` writes combined reports.
- Product-name mismatches fixed in `filing-rules.yaml`.
- Default routing changed to `<ProductLine>/_common/_inbox/`.
- Direct SKU/template routing only when filename contains a SKU code and subfolder rule is high confidence.
- `scripts/typo_sweep.py` added, dry-run by default.
- Monday SOP reporter added behind `audit --sop --post-monday`, with injectable/mocked MCP calls.
- Latest audit noise was reduced from 993 errors / 181 warnings to 253 errors / 27 warnings after shared utility folders were excluded from validation.

### Filing-System Architecture Review

Completed:
- `docs/filing-system-architecture-review.html` created as a Compulocks-style standalone review.
- Includes:
  - current architecture,
  - problem map,
  - usually empty folder analysis,
  - card/chart toggle for proposed structure,
  - optimization contribution graphic,
  - concrete Apex and BrandMe V2 current-vs-proposed examples.
- Apex live metrics in the review: 1,252 folders, 7,259 files, 367 empty folders.
- BrandMe V2 live metrics in the review: 313 folders, 1,518 files, 79 empty folders.

### Helm Dashboard

Completed:
- Root-level Next.js 15 app scaffold.
- Auth.js v5, Drizzle/Neon schema, TanStack Query provider.
- Protected dashboard, project detail, settings, login.
- GitHub App and Vercel server integration surfaces.
- AES-256-GCM Vercel token encryption.
- Scoped lint/typecheck/build scripts.

## Current Problems And Open Work

### Active Backlog From TODO

- Gmail OAuth setup:
  - Requires browser flow from Shepard-Commander.
  - Needs `config/gmail_credentials.json`, `AGENT_GMAIL_CREDENTIALS_PATH`, and token creation.

- Helm live smoke:
  - Run real Neon migration.
  - Smoke-test Google/GitHub/Vercel flows with production-like env vars.

- Graphify CLI:
  - `graphify update .` could not run because `graphify` is not on PATH.
  - Restore/install Graphify CLI, then rerun graph update.

- Certainty persistence:
  - If auto-approve or stored review tiers are added later, introduce a real queue `certainty` column and score items at enqueue time.

### Known Tooling Issues

- `uv` may not be globally installed or on PATH. Use `.venv` Python or `python -m pytest` if needed.
- Windows sandbox can deny default pytest temp directories; use explicit/elevated `--basetemp C:\tmp\...` when tmp_path setup fails.
- `graphify` is currently unavailable on PATH in this shell.
- Some older docs mention `products.yaml`; current source of truth is `config/filing-rules.yaml`.
- `pyproject.toml` says `requires-python = ">=3.14"` while project docs mention Python 3.11+. Verify before changing toolchain assumptions.

## Current Architecture Facts

From `graphify-out/GRAPH_REPORT.md`:
- God nodes:
  - `LearningStore`
  - `QueueManager`
  - `PatternExtractor`
  - `Matcher`
  - `GmailFetcher`
  - `Settings`
  - `DownloadsHandler`
  - `getDb()`
  - `Mover`
  - `SOPValidator`
- Main code communities:
  - CLI command dispatch.
  - Learning and mirror import/export.
  - Queue management.
  - Review CLI.
  - Classifier/matcher.
  - Mover.
  - SOP validator.
  - Watcher.
  - Typo sweep.
  - Filing rules tests.

## Product-Line Folder SOP

Current enforced template from `config/structure-sop.yaml`:

```text
SKU folder/
|-- Production/
|-- Renderings/
|-- _Assets/
|-- _Docs/
|-- _Pics n Movies/
|-- _Press/
`-- solid/
```

Current routing rule:

```text
Default:
  <ProductLine>/_common/_inbox/<filename>

Direct SKU route only when:
  1. filename contains a SKU code,
  2. exactly one existing SKU folder matches,
  3. subfolder rule is HIGH confidence.
```

Presentation proposal in `docs/filing-system-architecture-review.html`:

```text
product line/
|-- _shared/
|-- _archive/
|-- _deliveries/
`-- ProductLine/
    |-- _common/
    |   |-- _inbox/
    |   `-- Research/
    |-- _production-batches/
    `-- SKU folder/
        |-- 01 Brief/
        |-- 02 Engineering/
        |-- 03 Production/
        |-- 04 Media/
        `-- 05 Commercial/
```

Important: the five-lane structure is a proposal, not the live automation contract yet. Updating the live contract would require changing `config/filing-rules.yaml`, `config/structure-sop.yaml`, tests, docs, and operator runbooks.

## Recommended Next Implementation Sequence

1. Refresh Graphify:
   - Restore `graphify` on PATH.
   - Run `graphify update .`.
   - Commit or record graph changes only if expected.

2. Bring docs into alignment:
   - Update stale `products.yaml` references in `docs/Architecture.md`, `docs/PRD.md`, and any remaining docs.
   - Replace stale architecture diagrams with current module paths.
   - Update `docs/Roadmap.md` with actual state from TODO and WORK_PLAN.

3. Decide on five-lane proposal:
   - Keep current 7-folder SOP for live automation unless the team explicitly approves a migration.
   - If approved, create a migration plan with no deletion, owner review, backups, and staged rollout on new products first.

4. Finish Python agent production readiness:
   - Complete Gmail OAuth browser flow.
   - Run real Gmail sync dry-run.
   - Run full watch/review/move flow on controlled test files.
   - Verify no secrets leak in logs.

5. Finish Helm live readiness:
   - Configure `DATABASE_URL_UNPOOLED`, `DATABASE_URL`, `AUTH_SECRET`, Google OAuth, GitHub App, Vercel token, and `ENCRYPTION_KEY`.
   - Run `corepack pnpm db:migrate`.
   - Smoke-test auth, CRUD, GitHub linking, and Vercel linking.

6. Future automation:
   - Only after enough correction history exists, consider enqueue-time certainty and opt-in auto-approval.
   - Add a real queue `certainty` column only when the product decision is made.

## Quality Gates

Python:

```powershell
uv run pytest tests/ -x
uv run mypy src/ agent.py --ignore-missing-imports
uv run ruff check src/ agent.py
```

Fallback when `uv` is unavailable:

```powershell
python -m pytest tests/ -x
python -m mypy src/ agent.py --ignore-missing-imports
python -m ruff check src/ agent.py
```

Known local pattern from prior runs:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -x -q --basetemp C:\tmp\pytest-file-management
.\.venv\Scripts\python.exe -m mypy src/ agent.py --ignore-missing-imports
.\.venv\Scripts\python.exe -m ruff check src/ agent.py
```

Helm:

```powershell
corepack pnpm typecheck
corepack pnpm lint
corepack pnpm build
```

## Do Not Include In LLM Uploads Unless Needed

- `.env`
- `config/gmail_credentials.json`
- `config/gmail_token.json`
- `data/queue.db`
- `data/learning.db`
- `data/queue.db-shm`
- `data/queue.db-wal`
- real Dropbox files
- logs containing private file paths unless needed for debugging

## Short "What We Did" Summary

We built a local file-management automation system for Compulocks product files. The agent can classify incoming files, queue them, show a human review UI, execute approved moves, audit the Dropbox product-line folder structure, learn from corrections and Gmail signals, and report SOP violations. We also built a stakeholder-facing HTML review that explains the current folder architecture, where it fails, which folders are usually empty, and what a cleaner next structure could look like. In parallel, we scaffolded a Helm dashboard as a developer command center for project/task/provider visibility.

## Short "What We Want To Do" Summary

Next we want to stabilize the repo as a production-ready operating system:
- Keep repo memory/status files accurate.
- Finish Gmail OAuth and real sync validation.
- Finish Helm live environment validation.
- Restore Graphify updates.
- Align stale docs with the implemented `filing-rules.yaml` and SOP validator.
- Decide whether the proposed five-lane folder structure should become the actual automation contract.
- If approved, migrate safely with backups, review staging, and no blind deletion.
