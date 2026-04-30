# Sprint 2 — SOP Enforcement & Routing Rewrite
**Created:** 2026-04-30
**Status:** Ready for Codex pickup
**Goal:** Implement the SOP defined in `docs/structure-analysis.md` as machine-checkable rules, fix product routing to match the real Dropbox structure, and add a Monday board violation reporter.

Reference documents (read before starting any task):
- `docs/structure-analysis.md` — Opus-generated SOP (canonical source of truth)
- `docs/product-line-structure.md` — raw folder tree log
- `config/filing-rules.yaml` — current product + rule definitions
- `CLAUDE.md` — architecture rules, quality gates

Quality gates (must pass before every commit):
```
python -m pytest tests/ -x -v
python -m mypy src/ agent.py --ignore-missing-imports
python -m ruff check src/ agent.py
```

---

## S2-T1 — Create `config/structure-sop.yaml`
**Assignee:** Codex
**Status:** ready
**Effort:** small

Create `config/structure-sop.yaml` by lifting the appendix rule block verbatim from `docs/structure-analysis.md` (Section "Appendix — Concrete rule set the agent can load") and expanding it with any missing fields.

The file must contain all of:
- `sop_version`
- `template.required_subfolders` (the canonical 7)
- `naming.sku_folder_regex`, `forbidden_substrings`, `allowed_status_suffixes`, `strip_chars`, `trim_trailing_whitespace`
- `typo_rewrites` (Grafics→Graphics, Tamplates→Templates, Competetores→Competitors, reserch→research, kEY FILES→Key Files)
- `case_insensitive_matches`
- `product_line_aliases` (MADA (temp)→MADA, Cling→Cling-legacy, Cling 2→Cling)
- `routing.landing_zone`, `global_unsorted`, `sku_confidence_threshold`, `product_line_confidence_threshold`
- `ignored_files`
- `archive_targets`
- `extension_routing`
- `filename_keyword_routing`

Acceptance: file loads cleanly with `yaml.safe_load`, no parse errors.

---

## S2-T2 — SOP Validator (`src/auditor/sop_validator.py`)
**Assignee:** Codex
**Status:** ready (do S2-T1 first)
**Effort:** medium

Create `src/auditor/sop_validator.py`. This module walks the real product line directory and checks every machine-enforceable rule from the SOP. It must NOT move or rename anything — read-only.

**Class:** `SOPValidator(product_line_path: str, sop_path: str)`
**Method:** `validate() -> list[Violation]`

`Violation` is a dataclass:
```python
@dataclass
class Violation:
    severity: str          # "error" | "warning" | "info"
    product: str           # top-level product folder name
    path: str              # relative path of offending file/folder
    rule: str              # short rule ID, e.g. "file-at-root", "forbidden-substring"
    message: str           # human-readable description
    auto_fixable: bool     # True if the agent can fix without human approval
```

Rules to implement (from `docs/structure-analysis.md` Section 6.1):

| Rule ID | Trigger | Severity | Auto-fixable |
|---|---|---|---|
| `file-at-product-root` | File directly at product-line folder root | error | False |
| `file-at-sku-root` | File directly at SKU folder root (not in one of the 7 template folders) | error | False |
| `missing-template-folder` | SKU folder missing one of the 7 required subfolders | warning | True |
| `extra-subfolder` | SKU folder has a child not in the allowed set | warning | False |
| `forbidden-substring` | Folder name contains TEMP, "not to use", "New folder" | error | False |
| `trailing-whitespace` | Folder name has trailing spaces | error | True |
| `bidi-mark` | Folder name contains U+200E or U+200F | error | True |
| `old-suffix` | Folder name contains (OLD) | warning | False |
| `typo-in-name` | Folder name matches a typo_rewrites key | error | True |
| `wrong-case-key-files` | `kEY FILES` or similar case drift | error | True |
| `dump-file` | Folder/file name matches wetransfer_*, *-YYYYMMDDTHHMMSSZ-* patterns | warning | False |

Wire the validator into `agent.py` as a new `audit --sop` flag that runs both `Scanner` (existing) and `SOPValidator`, and writes a combined report to `reports/sop_audit_YYYY-MM-DD.md`.

Write tests in `tests/test_sop_validator.py` using tmp_path. Cover: file-at-root, missing-template-folder, forbidden-substring, trailing-whitespace, typo-in-name. All tests must pass quality gates.

---

## S2-T3 — Fix product name mismatches in `filing-rules.yaml`
**Assignee:** Codex
**Status:** ready
**Effort:** small

The real Dropbox folder names differ from `filing-rules.yaml` product names. Fix the mismatches so the mover builds correct destination paths.

Mismatches to fix (from `docs/structure-analysis.md` Section 3.3):

| Current name in rules | Actual Dropbox folder name | Fix |
|---|---|---|
| `10 port 200 watt` | `10 port - 200 watt` | rename product in rules to `10 port - 200 watt` |
| `Charge station LVSUN` | `Charge station_LVSUN` | rename to `Charge station_LVSUN` |
| `Table Stand IPAD Mini` | `Table Stand IPAD Mini and Idynamo` | rename to `Table Stand IPAD Mini and Idynamo` |

Also add the `_common/_inbox/` routing convention to the filing-rules.yaml header comment so future editors understand the landing zone pattern.

Update `tests/test_filing_rules.py` and `tests/test_classifier.py` to use the corrected names. Run quality gates.

---

## S2-T4 — Routing rewrite: land files at `_common/_inbox/`
**Assignee:** Codex
**Status:** ready (do S2-T3 first)
**Effort:** medium

Update the routing logic so the agent no longer tries to file directly into `Product/subfolder/`. Instead, follow the decision tree from `docs/structure-analysis.md` Section 6.3.

**Default route:** `<ProductLine>/_common/_inbox/<filename>`

**SKU-level route** (only when both conditions met):
1. SKU code appears verbatim in the filename (e.g. `11PAPX4B` in `spec_11PAPX4B_v2.pdf`)
2. Subfolder is unambiguous from keyword/extension rules

**Changes required:**

1. `src/classifier/matcher.py` — add a `dest_path` builder method that applies the decision tree. Currently `Matcher.classify()` returns product + subfolder; it should also return `dest_path` using `_common/_inbox/` as the default. Add `sku_code` extraction from filename (regex: `[0-9]{2,3}[A-Z]{2,6}[0-9A-Z]{0,4}`).

2. `src/watcher/handler.py` — use the new `dest_path` from the matcher result instead of building the path manually.

3. `src/executor/reviewer.py` — display `_common/_inbox/` as the destination when that's the route; do not show it as a raw subfolder path.

4. Tests — update `tests/test_integration.py` to verify files land in `_common/_inbox/` by default, and in the correct SKU subfolder only when a SKU code is present in the filename.

All quality gates must pass.

---

## S2-T5 — Typo sweep script (`scripts/typo_sweep.py`)
**Assignee:** Codex
**Status:** blocked (do NOT run against real Dropbox without human approval — dry-run only)
**Effort:** small

Create `scripts/typo_sweep.py`. This script reads `config/structure-sop.yaml` and applies `typo_rewrites` and `strip_chars` rules to the real product line folder, renaming folders in-place.

**Must have a `--dry-run` flag (default: True).** Without `--no-dry-run` explicitly passed, it prints what it would rename but touches nothing.

Output format (dry-run):
```
[DRY RUN] Would rename:
  Apex/Apex iPad pro 11 - M4 2024 (11PAPX4B)/Renderings/Grafics for renders
→ Apex/Apex iPad pro 11 - M4 2024 (11PAPX4B)/Renderings/Graphics for renders
... (N total renames)
```

Output format (live run):
```
Renamed: Apex/.../Grafics for renders → .../Graphics for renders
...
Summary: N renamed, M skipped, 0 errors
```

Write unit tests in `tests/test_typo_sweep.py` using tmp_path. Test: dry-run touches nothing, live run renames correctly, bidi marks stripped, trailing spaces stripped.

Quality gates must pass. Do NOT commit a run against real Dropbox paths — only tests against tmp_path.

---

## S2-T6 — Monday board violation reporter (`src/reporter/monday_reporter.py`)
**Assignee:** Codex
**Status:** ready
**Effort:** medium

Create `src/reporter/monday_reporter.py`. After an SOP audit, this module posts each `error`-severity violation as a Monday.com item to the board.

Board ID: `18408420731`
Group ID: `group_mm2d18h7` (`_inbox`)

Columns to write per item:
- Name: `[SOP] <product>: <rule-id> — <short message>`
- `text_mm2cmqtw` (Agent Role): `sop-validator`
- `text_mm2cwhna` (Repo): `file-management-agent`
- `long_text_mm2c6k5q` (Task): full violation message + path
- Status: `Active`

Use the `mcp__claude_ai_monday_com__create_item` MCP tool (available in the Claude Code environment).

The reporter must be callable from the CLI: add `agent.py audit --sop --post-monday` flag.

Deduplication: before creating an item, search for an existing open item with the same `[SOP]` prefix and path. If found, skip. Use `mcp__claude_ai_monday_com__search`.

Write tests in `tests/test_monday_reporter.py` that mock the MCP calls and verify the correct payload is built. Do not make real API calls in tests.

Quality gates must pass.

---

## Codex pickup instructions

When Codex picks up a task:
1. Read this file and the referenced docs first.
2. Read every file you plan to edit before editing it.
3. Run quality gates before committing.
4. Update this file: change the task's `Status` from `ready` → `in progress` → `done`.
5. Update `CHANGELOG.md` and `TODO.md` after each task.
6. Commit with a descriptive message following existing commit style.

Task order: S2-T1 → S2-T2 (needs T1), S2-T3 → S2-T4 (needs T3). T5 and T6 are independent.
