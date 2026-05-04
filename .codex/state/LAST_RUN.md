# Last Run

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
