# Last Run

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
