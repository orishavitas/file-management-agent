# Last Run

## 2026-05-18 - LLM Context Pack

What changed:
- Reviewed the repo baseline files that explain and maintain the project: `AGENTS.md`, `CLAUDE.md`, `README.md`, `TODO.md`, `CHANGELOG.md`, `.codex/state/*`, core docs, SOP docs, config rules, Graphify report, and Helm/tooling config.
- Added `docs/llm-context-pack.md` as a single portable briefing packet for another LLM.
- Updated `CHANGELOG.md`, `TODO.md`, and `AGENTS.md` so the packet is tracked as a maintained project artifact.

Commands run:
- `powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\.codex\skills\codex-session-monitor\scripts\Start-CodexSessionMonitor.ps1"`
- `Get-Content graphify-out\GRAPH_REPORT.md`
- `rg --files ...` to identify baseline docs/config/scripts.
- Focused `Get-Content` reads across governance, plan, SOP, config, Graphify, and state files.

Result:
- Session monitor was already running.
- Context pack created at `docs/llm-context-pack.md`.
- No live Dropbox mutation, deletion, commit, push, or external API call was performed.

Next safe step:
- Feed `docs/llm-context-pack.md` to the target LLM, optionally with `docs/filing-system-architecture-review.html`, `docs/structure-analysis.md`, `config/filing-rules.yaml`, and `config/structure-sop.yaml`.

## 2026-05-14 - Filing System Architecture Review HTML

What changed:
- Added `docs/filing-system-architecture-review.html` as a standalone Compulocks-styled architecture review for the filing system.
- Added concrete current-vs-proposed folder examples for `Apex` and `Stands/BrandMe V2 (140B)`, including live folder metrics and readable ASCII trees.
- Updated `CHANGELOG.md` and `TODO.md` to record the review artifact and example expansion.

Commands run:
- `rg -n "Concrete Product Examples|Apex current folder structure|Apex proposed folder structure|BrandMe V2 current folder structure|BrandMe V2 proposed folder structure|Optimization Contribution Graphic" docs\filing-system-architecture-review.html`
- `rg -n "[^\x00-\x7F]" docs\filing-system-architecture-review.html`
- `rg -n "section-num|section-title" docs\filing-system-architecture-review.html`
- `graphify update .`

Result:
- HTML artifact restored and verified to contain sections 01 through 10, including section 06 concrete product examples.
- ASCII/non-ASCII check for the HTML returned no matches.
- `graphify update .` was blocked because `graphify` is not available on PATH in this shell.

Next safe step:
- Restore/install the Graphify CLI on PATH, then rerun `graphify update .` from the repo root.

## 2026-05-05 - Helm Dashboard MVP Scaffold

What changed:
- Added root-level Next.js 15 App Router scaffold with TypeScript, Tailwind, local shadcn-compatible UI primitives, Auth.js v5, Drizzle/Neon, TanStack Query provider, Octokit, Vercel helpers, and lucide icons.
- Added Drizzle schema modules plus `drizzle/0000_helm_foundation.sql` for Auth.js tables, projects, sprints, tasks, todos, user integrations, GitHub repo snapshots, and Vercel deployment snapshots.
- Added protected routes for `/`, `/projects/[id]`, `/settings`, and `/login`; Server Actions for project/sprint/task/todo/integration mutations; and route handlers for Auth.js, GitHub install/callback/repos, and Vercel projects.
- Added AES-256-GCM Vercel token encryption, server-side GitHub App installation client, server-side Vercel client, development Auth.js fallback secret, `.env.example` Helm vars, README pointers, and `docs/helm-dashboard.md`.

Commands run:
- `corepack pnpm install` (elevated because Corepack needed AppData/network access)
- `corepack pnpm typecheck`
- `corepack pnpm lint`
- `corepack pnpm build` (elevated because sandbox blocked Next worker spawn with `EPERM`)
- Started `corepack pnpm dev --hostname 127.0.0.1 --port 3000` in the background and checked `/login`.

Result:
- TypeScript passed.
- ESLint passed on the scoped Helm TypeScript surface.
- Next production build passed and generated routes for dashboard, project detail, settings, login, auth, GitHub, and Vercel endpoints.
- Local dev server is running at `http://127.0.0.1:3000`; `/login` returned `200 OK`.

Remaining risk:
- Live database migrations were not run because no Neon connection is configured for this task.
- Google OAuth, GitHub App install/callback, and Vercel token flows have build/type coverage only; they still need live env-var smoke tests.
- Existing unrelated dirty files from the Python agent worktree were preserved.

Next safe step:
- Configure Helm env vars, run `corepack pnpm db:migrate`, then smoke-test auth, project CRUD, task/todo updates, GitHub linking, and Vercel linking locally.

## 2026-05-04 - Sprint 2 S2-T6

What changed:
- Added `src/reporter/monday_reporter.py` with Monday payload building, error-only posting, and dedupe-by-path behavior through injectable MCP callables.
- Added `audit --sop --post-monday` CLI wiring and summary output.
- Added `tests/test_monday_reporter.py` for payload construction, severity filtering, dedupe skipping, and CLI reporter invocation.
- Updated TODO, changelog, sprint doc, and AGENTS memory.

Commands run:
- `.\.venv\Scripts\python.exe -m pytest tests/test_monday_reporter.py tests/test_sop_validator.py -q --basetemp C:\tmp\pytest-s2t6` (elevated because sandbox tmp_path setup was denied)
- `.\.venv\Scripts\python.exe -m ruff check src/reporter/monday_reporter.py tests/test_monday_reporter.py agent.py`
- `.\.venv\Scripts\python.exe -m mypy src/ agent.py --ignore-missing-imports`
- `.\.venv\Scripts\python.exe -m pytest tests/ -x -q --basetemp C:\tmp\pytest-s2t6-full` (elevated because sandbox tmp_path setup was denied)

Result:
- Focused Monday/SOP tests passed: 10 tests.
- Full test suite passed: 85 tests.
- Mypy passed.
- Ruff passed.

Remaining risk:
- The actual Claude/Monday MCP functions are not available inside this Python runtime, so the reporter is injectable and fully covered with mocks but has not posted to the real Monday board.
- A generated `.pytest-tmp-s2t6` directory in the repo could not be removed due to Windows permission denial, even after escalation.

Next safe step:
- Pick the next backlog task or provide/confirm the runtime binding for real Monday MCP calls before using `audit --sop --post-monday` live.

## 2026-05-04 - Sprint 2 S2-T5

What changed:
- Added `scripts/typo_sweep.py` for SOP typo rewrites, bidi mark stripping, and trailing-whitespace normalization.
- The script defaults to dry-run; live renames require `--no-dry-run`.
- Added `tests/test_typo_sweep.py` using only `tmp_path` fixtures.
- Updated TODO, changelog, sprint doc, and AGENTS memory.

Commands run:
- `.\.venv\Scripts\python.exe -m pytest tests/test_typo_sweep.py -q`
- `.\.venv\Scripts\python.exe -m ruff check scripts/typo_sweep.py tests/test_typo_sweep.py`
- `.\.venv\Scripts\python.exe -m pytest tests/ -x -q`
- `.\.venv\Scripts\python.exe -m mypy src/ agent.py --ignore-missing-imports`
- `.\.venv\Scripts\python.exe -m ruff check src/ agent.py scripts/typo_sweep.py tests/test_typo_sweep.py`

Result:
- Typo sweep tests passed: 5 tests.
- Full test suite passed: 81 tests.
- Mypy passed.
- Ruff passed.

Remaining risk:
- Live rename mode has only tmp_path coverage; it has not been run against the real Dropbox product line and should not be run there without explicit approval.

Next safe step:
- Sprint 2 S2-T6 Monday board violation reporter.

## 2026-05-04 - Sprint 2 S2-T4

What changed:
- Added classifier route decisions for `_common/_inbox` default routing and existing SKU-folder routing.
- Updated watcher and Gmail enqueue paths to store matcher-resolved destination paths.
- Updated reviewer approval and mover execution to honor queued destination paths.
- Updated integration, classifier, reviewer, executor, and Gmail tests for the new routing contract.
- Updated TODO, changelog, sprint doc, and AGENTS memory.

Commands run:
- `.\.venv\Scripts\python.exe -m pytest tests/test_classifier.py tests/test_integration.py tests/test_reviewer.py tests/test_executor.py tests/test_gmail_fetcher.py -q`
- `.\.venv\Scripts\python.exe -m ruff check src/ agent.py tests/test_classifier.py tests/test_integration.py tests/test_reviewer.py tests/test_executor.py tests/test_gmail_fetcher.py`
- `.\.venv\Scripts\python.exe -m mypy src/ agent.py --ignore-missing-imports`
- `.\.venv\Scripts\python.exe -m pytest tests/ -x -q`

Result:
- Focused test suite passed: 38 tests.
- Full test suite passed: 76 tests.
- Mypy passed.
- Ruff passed.

Remaining risk:
- SKU routing requires the matching SKU folder to already exist. If none or multiple match, the route intentionally falls back to `_common/_inbox`.

Next safe step:
- Sprint 2 S2-T5 typo sweep script, dry-run by default and no live Dropbox writes without explicit approval.

## 2026-05-04 - Checkpoint Before S2-T4

What changed:
- Added `.gitignore` rules for pytest scratch directories and generated egg-info metadata.
- Revalidated the current S2-T1/S2-T2/S2-T3 checkpoint before commit.

Commands run:
- `.\.venv\Scripts\python.exe -m pytest tests/ -x -q`
- `.\.venv\Scripts\python.exe -m mypy src/ agent.py --ignore-missing-imports`
- `.\.venv\Scripts\python.exe -m ruff check src/ agent.py`

Result:
- Full test suite passed: 69 tests.
- Mypy passed.
- Ruff passed.

Remaining risk:
- `audit --sop` still has tmp_path coverage only; it has not been smoke-tested against the real Dropbox product line.

Next safe step:
- Commit this checkpoint, then start Sprint 2 S2-T4 routing rewrite.

## 2026-05-03 - Sprint 2 S2-T2

What changed:
- Added `src/auditor/sop_validator.py` with read-only SOP violation detection.
- Added `audit --sop` CLI support and `reports/sop_audit_YYYY-MM-DD.md` combined reporting.
- Added `tests/test_sop_validator.py` coverage for required validator cases and CLI report generation.
- Updated TODO, changelog, sprint doc, and AGENTS memory.

Commands run:
- `.\.venv\Scripts\python.exe -m pytest tests/test_sop_validator.py -q`
- `.\.venv\Scripts\python.exe -m pytest tests/test_auditor.py tests/test_agent_cli.py -q`
- `.\.venv\Scripts\python.exe -m pytest tests/ -x -q`
- `.\.venv\Scripts\python.exe -m mypy src/ agent.py --ignore-missing-imports`
- `.\.venv\Scripts\python.exe -m ruff check src/ agent.py tests/test_sop_validator.py`
- After a final CLI robustness tweak, targeted tests plus mypy and ruff were rerun successfully.
- A final full-suite rerun was started and then intentionally interrupted by the user.

Result:
- Full test suite passed before the final `getattr(args, "sop", False)` robustness tweak: 69 tests.
- Post-tweak targeted tests passed: 12 tests.
- Post-tweak mypy passed.
- Post-tweak ruff passed.

Remaining risk:
- `audit --sop` has only tmp_path coverage; it has not been smoke-tested against the real Dropbox product line.

Next safe step:
- Sprint 2 S2-T4 routing rewrite: default new files to `_common/_inbox/`, with SKU-specific routing only when filename SKU and subfolder are unambiguous.
