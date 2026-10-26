# Changelog

## 2026-07-21
- Corrected course after the previous session's proposal used the wrong reference structure (a review-deck reinterpretation, not the user's own hand-built tree). Re-read the real base tree at `Dropbox/Product Team/product line_23.10.19/New folder structure concpet  - base tree` directly and rebuilt everything against its actual lane names: `Development` (Cad files, External References, Research), `Documents` (Incoming: MRD/QA documentation/Quotes, Internal, Outgoing: Instructions/PRD/Product Brief/Spec Sheet), `Media` (Incoming/Internal), `Presentations` (Client/Internal), `Production` (BOM, Production Files, Production QA Tests, Production Graphics, Spec Sheet), `Rendering` (Keyshot Files, Rendering Graphics, Renders).
- Rewrote `config/filing-rules.yaml` a second time against the corrected real base tree — full cutover of every `subfolder:` value, `folder_templates.standard`/`minimal`, product list (added BrandMe V2, Double Base Plate, Light Kit, Printer Tray), and ignore patterns. Typos in the live base tree corrected in the rules file per TODO.md (`Exterenal Refrences` -> External References, `Prodoction Files` -> Production Files, `Rendering Gprahics` -> Rendering Graphics).
- Updated 8 test assertions across `tests/test_classifier.py`, `tests/test_auditor.py`, `tests/test_integration.py` that hardcoded old subfolder path strings — mechanical updates to match the intentional cutover, not logic changes. Full suite (85 tests), mypy, and ruff all pass clean.
- Confirmed with the user: SKU 01 and SKU 02 in the base tree are identical placeholder representatives — SKU 02's thinner listing was simply never fleshed out a second time, not a designed difference. Resolves the last blocking item from the 2026-07-20 TODO. Every SKU-level product gets the full 6-lane shape uniformly.
- Ran a 6-gate POC restructure (rules updated -> scan/gap-analysis -> user approval -> apply -> verify -> summary) against the real BrandMe V2 (140BW) test folder in Dropbox, acting as the file-management agent for this one session:
  - Delegated the exhaustive 1,517-file scan and gap analysis to a subagent (kept main context clean); built a designed HTML approval artifact (before/after trees per product, filterable flagged-items table, structural-gap list) for Gate 3 review.
  - User approved proceeding with all ambiguous items parked in review rather than guessed.
  - Took a full 13GB backup copy (`Stands/_BACKUP_brandme V2 (140BW) - test folder_2026-07-20/`) before any move, and dry-ran the apply script three times against sandbox copies to find and fix bugs (a missing `Production/*` REV-batch lane rule, junk/archive files being moved before their redirect logic could see them due to pipeline ordering, and archive filename collisions across REV batches) before touching the real folder.
  - Applied the restructure: 1,464 files moved cleanly into the new 6-lane structure across 4 products (the main stand renamed from `Brandme` to `BrandMe V2 (140BW)`, plus Double Base Plate, Light Kit, Printer Tray), 53 items flagged and routed to `_move_after_owner_review/` or `_common/_inbox/` untouched, 0 errors.
  - Verified Gate 5 by indexing every file in the backup and the restructured live folder by (filename, byte size) and diffing — confirmed zero files lost; the only "differences" were 9 archive files intentionally renamed with a source-batch prefix to avoid same-name collisions across different REV folders (e.g. two `150B-W-REV-C.zip` from different batches).

## 2026-07-20
- Reviewed the user's hand-built base-tree folder-structure concept (`Dropbox/Product Team/product line_23.10.19/New folder structure concpet - base tree`) against the live v1 five-lane proposal already in `docs/filing-system-architecture-review*.html`.
- Flagged base-tree issues for correction: typos (`Exterenal Refrences`, `Prodoction Files`, `Rendering Gprahics`), casing drift on `presentations`, and an unresolved lane-depth mismatch between family SKU 01 and SKU 02.
- Confirmed with the user: the new `Product = Family / standalone / standalone + accessories` fork is intentional, and tied accessories get the complete five-lane structure, not a lightweight subset.
- Published three Claude Artifacts (not committed to the repo — hosted separately): a v1->v2 evolution deck, an interactive live now/after simulation reading real folder contents from BrandMe V2 (140B), LIFT SWIFT (160B), and Apex, and a combined single-page deck merging both for a department-head review meeting, closing on open questions meant to seed a standing SOP think-tank.
- Fixed a bug in the interactive simulation where clicking a folder row failed to collapse its children: the JS added a `collapsed-hidden` class to `<li>` elements but the CSS rule only matched `.node.collapsed-hidden` (a sibling `<div>`); changed the selector to `li.collapsed-hidden` and added `stopPropagation()` so collapsing a nested folder no longer also toggles its ancestors.
- Fixed a second bug when merging the two decks into one page: a leftover `overflow-x:hidden` on `html, body` (carried over from the evolution deck's styles) suppressed the whole page's vertical scroll inside the artifact's sandboxed iframe; removed it since per-component horizontal overflow (tables, trees, TOC bar) was already handled locally.

## 2026-05-25
- Added `docs/missing-bom-pdfs-report.html`, a read-only audit report for missing same-stem `M_*.pdf` BOM/manufacturing exports under the Dropbox product-line root.

## 2026-05-24
- Added `docs/filing-system-architecture-review-live-simulation.html`, a duplicate of the filing-system architecture review with a new live simulation section based on the requested real Dropbox folders.
- The simulation covers Rise, BrandMe V2, 3-Dots, Apex, and POWER MOVE examples with before/after trees, safety tags, and owner-review notes while preserving the original HTML report unchanged.

## 2026-05-14
- Added `docs/llm-context-pack.md`, a portable LLM briefing packet that reviews the repo baseline files, current completion state, open work, safety rules, and recommended next sequence.
- Added `docs/filing-system-architecture-review.html`, a Compulocks design-system styled synthesis of the Claude/Opus filing-structure SOP, latest SOP audit evidence, current agent architecture, problem map, and optimization proposal sequence.
- Extended the filing-system review with live empty-folder frequency analysis, current structure visualization, and a five-lane streamlined folder proposal.
- Added a graphical optimization contribution section showing how each proposal reduces navigation noise, wrong-SKU risk, manual triage load, and root-level ambiguity.
- Added a section 05 toggle between the existing structure cards and an architecture-style hierarchical chart for the new proposed folder structure.
- Added concrete Apex and BrandMe V2 current-vs-proposed folder examples to the filing-system review, including live folder metrics and before/after ASCII trees.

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
