# Agents Memory — File Management Agent

Updated by Ralph iterations. Records confirmed patterns and gotchas.

## Operating Rules
- Maintain `TODO.md` at sprint end and whenever a task meaningfully changes scope or status.
- Maintain `CHANGELOG.md` whenever code, docs, or workflow behavior changes.
- Maintain this `AGENTS.md` as durable memory: confirmed patterns, gotchas, and handoff-relevant decisions.
- Produce a session handoff only when explicitly requested, using `docs/session-handoff.md` as the template and source of truth.
- If `system/agent-instructions` or project vault guidance is present, load and follow it before making changes. Treat it as higher-priority local operating guidance than ad hoc repo notes.
- Legion Swarm operating posture is active when the vault path is provided: read vault index/governance and repo-local hard truths first, then act autonomously inside the requested scope.
- Treat the Legion vault as durable memory, not chat history; write back confirmed decisions or patterns to repo memory when allowed, and avoid Mapper-owned vault paths (`system/`, `projects/`, `raw/repos/`) unless explicitly acting as Mapper.
- Prefer bounded execution over repeated clarification: if the task scope is clear, implement, verify, and report; if scope conflicts with hard truths or cannot be acceptance-checked, stop with a concrete blocker.
- Evidence matters: for code work, use the narrowest relevant failing/green test loop available, then run the repo quality gate when practical before claiming completion.
- Codex low-friction mode is repo-local and bounded: use `.codex/config.toml` with `workspace-write` and `on-request`; do not use full-access/no-approval mode on the host machine.
- Use `.codex/state/TASK_STATE.md`, `.codex/state/LAST_RUN.md`, and `.codex/state/DECISIONS.md` as the handoff layer for long tasks or context-sensitive work.
- Codex may inspect git status/diffs, edit in-scope repo files, run local tests/linters/formatters, and stage files only when requested; commits, pushes, force pushes, branch deletion, credential changes, and global config changes require explicit instruction.
- Hard truth: once the user grants a command or command-prefix approval in this repo, treat that granted approval as reusable authorization for the same approved command shape and do not ask again unless the command is broader, destructive beyond the original scope, or the tooling requires a fresh approval prompt.
- Hard truth: git requests are pre-authorized by default. Run non-destructive git commands without asking; for destructive git operations, first create and verify a backup or rollback point, then continue within the requested scope.
- Run `scripts/codex-guard.ps1` before handing a task to an interactive Codex worker and `scripts/codex-handoff.ps1` before stopping or transferring a partially completed task.
- Hard truth: do not delete files or directories as a first move. If deletion is genuinely required, first create a backup and an explicit rollback point, verify both exist, then proceed only within the requested scope.

## Confirmed patterns
- Queue items already persist `source_rule`; execution and logging must preserve it end-to-end or the learning core loses rule fidelity.
- Derived artifact paths should come from `Settings`, not string replacement heuristics in command handlers.
- Review-time redirects are the first real producer for `corrections`; the learning signal should only be recorded after the corrected move succeeds.
- `Scorer` can be integrated at review display time without a queue schema migration, which keeps the wiring small while still surfacing certainty to the operator.
- Gmail learning should fire once per message, before attachment iteration, or sender/label counts will be inflated by multi-attachment emails.
- Mirror import summaries are only useful if unchanged entries are skipped; counting every valid row hides whether a human edit actually changed runtime state.
- Persisting certainty in the queue is not worth the complexity until scoring moves earlier in the pipeline; display-time scoring is the accurate minimal path for the current review-only UX.
- SOP validation is read-only: `audit --sop` reports violations to `reports/sop_audit_YYYY-MM-DD.md` and must not move, rename, or create product-line folders.
- Default incoming-file routing is `_common/_inbox`; only route into a SKU folder when the filename contains a SKU code, exactly one existing SKU folder matches, and the matched subfolder rule is HIGH confidence.
- `scripts/typo_sweep.py` is dry-run by default; live folder renames require explicit `--no-dry-run` and should only run against real Dropbox paths after human approval.
- Monday SOP reporting is a post-audit side effect: only `error` severity violations are candidates, dedupe searches must include the `[SOP]` item prefix and violation path, and tests must inject/mock MCP calls instead of touching the real board.
- Helm dashboard coexists with the Python agent as a root-level Next.js app; keep its flat directories (`app/`, `components/`, `lib/`, `drizzle/`) and do not move it under `src/`.
- Helm provider credentials must stay server-side: GitHub stores installation IDs, and Vercel tokens are encrypted with AES-256-GCM using `ENCRYPTION_KEY`.
- `docs/llm-context-pack.md` is the portable repo briefing for another LLM; refresh it when project direction, completed work, open work, or safety/maintenance rules materially change.
- Filing-system SOP artifacts iterate in named versions (v1 five-lane proposal, v2 product-shape fork) rather than replacing each other; when reviewing a new proposal, diff it explicitly against the prior version instead of treating it as a fresh start.
- The v2 product-shape fork (Family / standalone / standalone + accessories) is confirmed intent: tied accessories get the complete lane structure, not a lightweight subset, because they carry their own SKU, renders, and CAD.
- The user's own hand-built folder at `Dropbox/Product Team/product line_23.10.19/New folder structure concpet  - base tree` (note double space before "- base tree") is the actual source of truth for the v2 shape — not any review deck's reinterpretation of it. Its real lane names are `Development` (Cad files, External References, Research), `Documents` (Incoming: MRD/QA documentation/Quotes, Internal, Outgoing: Instructions/PRD/Product Brief/Spec Sheet), `Media` (Incoming/Internal), `Presentations` (Client/Internal), `Production` (BOM, Production Files, Production QA Tests, Production Graphics, Spec Sheet), `Rendering` (Keyshot Files, Rendering Graphics, Renders). Read that folder directly before trusting any prior summary of it.
- SKU 01 vs. SKU 02 in the base tree are identical placeholder representatives — SKU 02's thinner listing is just an unfleshed-out example, not a designed difference. Every SKU-level product gets the full lane set uniformly.
- When restructuring a real product folder end-to-end (scan -> propose -> apply -> verify), dry-run the apply script against a throwaway sandbox copy of the target folder first, not just the real folder with a backup. Backups protect against data loss; sandbox dry-runs catch logic bugs (missing lane rules, pipeline-ordering bugs where a later "explicit flag" pass runs after an earlier general sweep already moved the file) before they touch anything real.
- When a restructure script both (a) walks a source tree with a general lane-mapping rule and (b) has special-case redirect logic for specific files/subtrees (junk, known duplicates, cross-product misfiles), the special-case logic must run before the general sweep, or intercept per-file inside the same walk — never as a separate pass afterward, since by then the general sweep has already relocated the file to its normal destination and the special-case code silently finds nothing.

## Gotchas
- This environment may not have `uv` or `pytest` installed even though repo instructions assume them; verification may be blocked unless the toolchain is installed.
- `data/queue.db` and `data/learning.db` must stay separate; any `replace("queue.db", "learning.db")` shortcut is unsafe.
- No repo-local `system/agent-instructions` file or `vault` directory was found during the 2026-04-28 resume pass; if those live outside the repo, their path must be provided explicitly.
- The repo passes checks in a local `.venv`, but the global shell still does not provide `uv`; use `.venv/bin/...` or install `uv` before assuming the documented commands work here.
- `Settings.learning_db_path` and `Settings.learned_rules_path` derive from the parent directory of `db_path`, not from the queue filename stem; tests that expect separate learning state must change directories, not just filenames.
- Legion Swarm currently expects `.agent-harness/inbox/` or explicit task packets in some flows, but this repo does not currently have `.agent-harness/inbox/`; direct user tasks should proceed under repo-local AGENTS/CLAUDE/TODO guidance.
- The downloaded Codex kit was Bash-oriented; this repo keeps PowerShell helpers instead to avoid Windows path and shell compatibility friction.
- Deletion safety applies even with full filesystem access: backup first, rollback point second, delete third.
- Windows cannot reliably create test paths with trailing spaces through normal `Path.mkdir`; test trailing-whitespace detection at the validator name-check layer instead of relying on filesystem traversal.
- This sandbox may deny access to the default pytest temp directory and generated `--basetemp` directories; use an approved/elevated pytest run with an explicit temp path when tmp_path setup fails with `PermissionError`.
- Helm linting is intentionally scoped to TypeScript app paths because repo-level `eslint .` can fail on old inaccessible Python pytest temp directories on Windows.
- When building interactive HTML Artifacts with a collapsible tree UI: a CSS class toggled onto an `<li>` (e.g. `collapsed-hidden`) will silently no-op if the stylesheet rule is scoped to a class combination that only exists on a different descendant element (e.g. `.node.collapsed-hidden` when `.node` is a child `<div>`, not the `<li>` itself) — match the selector to the exact element the JS mutates.
- Never put `overflow-x:hidden` on `html, body` in an Artifact meant to scroll — inside the artifact's sandboxed iframe it can suppress the whole page's vertical scroll, not just horizontal overflow. Scope horizontal-overflow fixes to the specific wide component (`overflow-x:auto` on the table/tree/nav container) instead.

## graphify

This project has a graphify knowledge graph at graphify-out/.

Rules:
- Before answering architecture or codebase questions, read graphify-out/GRAPH_REPORT.md for god nodes and community structure
- If graphify-out/wiki/index.md exists, navigate it instead of reading raw files
- After modifying code files in this session, run `graphify update .` to keep the graph current (AST-only, no API cost)

---

## Nexus Dispatch Contract

This repo uses Nexus for task dispatch and verification.

**Dispatch source:** .agent-harness/inbox/{task-id}.md — read the task packet before starting any work.
**Writeback:** .agent-harness/outbox/{task-id}.result.md — populate all required fields, no placeholders.
**Evidence:** .agent-harness/artifacts/{task-id}/test_results.txt — save test output here.
**monday:** Mirror-only behind NEXUS_MONDAY_ENABLED=false. Do not read monday for dispatch, state, or acceptance criteria.

### Required Result Fields

- summary, changed_files, commands_run, esults, isks, ollow_ups, monday_update

### Vault Ingest (Automatic)

Every session triggers vault ingest at Stop via session_stop.py → ault_ingest_agent.py (Mapper role).

**Manual re-run if hook failed:**
`ash
python C:\Users\OriShavit\Documents\GitHub\project_nexus\scripts\vault_ingest_agent.py --runtime codex --session-id manual --repo-path C:\Users\OriShavit\Documents\GitHub\file-management-agent
`

**Constraint:** Do not write directly to system/, projects/, or aw/repos/ in the vault.

### Completion Anchors

Every completed task must update TODO.md, MEMORY.md, and CHANGELOG.md before claiming done.
Name the completing agent and session date in each update.
