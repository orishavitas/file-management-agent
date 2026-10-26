# TODO

## Active

### Filing System v2 — base-tree fork (POC restructure complete)
- [x] Compare family SKU 01 vs. SKU 02 lane depth in the base tree — confirmed with user (2026-07-20): SKU 01 and SKU 02 are identical placeholder representatives; SKU 02's thinner set is just an unfleshed-out placeholder, not a designed difference. Every SKU gets the full lane set.
- [x] Fix typos/casing in the base tree: `Exterenal Refrences` -> External References, `Prodoction Files` -> Production Files, `Rendering Gprahics` -> Rendering Graphics, `presentations` -> Presentations (casing) — applied in `config/filing-rules.yaml`.
- [x] Rewrite `config/filing-rules.yaml` (all `subfolder:` values + all `folder_templates` entries) against the confirmed real base tree (`Development/Documents/Media/Presentations/Production/Rendering`) — full cutover done, all tests/mypy/ruff pass.
- [x] POC restructure applied to the real BrandMe V2 (140BW) test folder (2026-07-21): 1,464 files moved cleanly into the new 6-lane structure across 4 products (BrandMe V2 stand, Double Base Plate, Light Kit, Printer Tray), 53 items flagged and staged in `_move_after_owner_review`/`_common/_inbox`, 0 errors. Full pre-move backup verified byte-for-byte against post-move state — nothing lost. See `docs/session-handoff.md` for the full report.
- [ ] Owner triage of the 53 flagged items in `_move_after_owner_review` and `_common/_inbox` (duplicates, cross-product misfiles, phantom nested Dropbox mirror, unclassifiable archives) — no deadline, purely owner-paced.
- [ ] Re-attach v1's governance zones (`_common/_inbox`, `_production-batches`, `_move_after_owner_review`) to v2's renamed lanes at scale — still open: family level, SKU level, or both. This POC placed them at the product-line root only (one folder), not yet decided for the full multi-product-line rollout.
- [ ] Decide the 5 structural gap lanes surfaced by the scan (vendor pricing, box info, product page, mail, logo) before rolling this cutover out beyond the POC folder — current rules default them into adjacent existing lanes.
- [ ] If this POC is approved for real rollout: apply the same restructure to the other Stands folders (Rise, 3-Dots, Apex, POWER MOVE, etc.) referenced in the earlier review deck.

### Sprint 2 - SOP Enforcement (Codex)
- No active Sprint 2 tasks.

### Backlog
- [ ] Gmail OAuth setup (S2-T1 from work plan) - requires browser flow from Shepard-Commander
- [ ] Helm: run real Neon migration and smoke-test Google/GitHub/Vercel flows with production-like env vars.
- [ ] Restore/install the Graphify CLI on PATH, then rerun `graphify update .` for the filing-system review HTML change.
- [ ] If auto-approve or stored review tiers are added later, introduce a real queue `certainty` column and score items at enqueue time.
- [x] Sprint 1 - S1-T3: Smoke-test `python agent.py audit` against real product line folder.
- [x] Sprint 1 - S1-T4: Smoke-test `--dry-run` flag across all commands.

## Done
- [x] Reviewed the user's hand-built "base tree" folder-structure concept against the live v1 five-lane proposal; confirmed the product-shape fork (family / standalone / standalone+accessories) and that tied accessories get the full lane set.
- [x] Built and published three artifacts for department review: a v1->v2 evolution deck, an interactive live now/after folder simulation (BrandMe V2, LIFT SWIFT, Apex), and a combined single-page deck merging both plus open-questions/think-tank framing.
- [x] Created `docs/missing-bom-pdfs-report.html` with a read-only scan of missing same-stem `M_*.pdf` BOM/manufacturing exports under the Dropbox product-line root.
- [x] Created `docs/filing-system-architecture-review-live-simulation.html` as a duplicate review artifact with a new live folder-structure simulation section for Rise, BrandMe V2, 3-Dots, Apex, and POWER MOVE examples.
- [x] Created `docs/llm-context-pack.md` as a portable briefing packet for feeding another LLM the repo baseline, completed work, open work, and safety/maintenance rules.
- [x] Created a designed filing-system architecture review that consolidates Claude/Opus SOP findings, current architecture, current audit problems, empty-folder patterns, structure visualizations with a toggleable architecture chart, Apex and BrandMe V2 current-vs-proposed examples, graphical optimization contribution mapping, and optimization proposals.
- [x] Engrain deletion safety hard truth: backup and rollback point must precede any required deletion.
- [x] Add safe low-friction Codex worker setup and discard full-access/Bash-only parts.
- [x] Assimilate Legion Swarm and vault operating guidance into repo memory.
- [x] Preserve `source_rule` in move execution logs so learning extraction can attribute successful moves correctly.
- [x] Derive `learning.db` and `learned-rules.yaml` paths from `Settings` instead of string replacement.
- [x] Wire review redirects into `LearningStore` so successful corrections populate `corrections` and adjust learned patterns.
- [x] Show `Scorer` certainty in the review list without changing the queue schema.
- [x] Feed Gmail sender/label learning signals from `GmailFetcher` into the learning store during message processing.
- [x] Add CLI and integration coverage for `learn`, `corrections`, and mirror import/export flows.
- [x] Add end-to-end coverage for Gmail sync learning so sender/label extraction is exercised through the public sync path.
- [x] Decide to keep certainty display-only for now; persisting it would require enqueue-time scoring and a queue schema migration.
- [x] Establish repo-maintained memory/changelog/TODO/handoff conventions.
- [x] Sprint 1 S1-T1: Integration test proves watch -> classify -> enqueue pipeline on 5 real product filenames.
- [x] Sprint 1 S1-T2: Integration test proves review approve and redirect flows move files to correct subfolders and write log entries.
- [x] Sprint 2 S2-T1: Created `config/structure-sop.yaml` from the governing SOP appendix.
- [x] Sprint 2 S2-T2: Added read-only SOP validator, `audit --sop`, combined SOP report, and validator tests.
- [x] Sprint 2 S2-T3: Fixed Dropbox product-name mismatches in `filing-rules.yaml`.
- [x] Sprint 2 S2-T4: Rewrote routing so default moves land in `_common/_inbox`, with SKU-folder routing only when filename SKU and subfolder are unambiguous.
- [x] Sprint 2 S2-T5: Added `scripts/typo_sweep.py`, dry-run by default, with tmp_path-only tests for typo, bidi, and whitespace cleanup.
- [x] Sprint 2 S2-T6: Added Monday SOP violation reporter and `audit --sop --post-monday` CLI wiring with mocked-call coverage.
- [x] Scaffold Helm dashboard MVP with Next.js, Auth.js, Drizzle/Neon schema, local project core, GitHub/Vercel server integration surfaces, and compact dark UI.
