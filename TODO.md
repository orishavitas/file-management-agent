# TODO

## Active

### Sprint 2 - SOP Enforcement (Codex)
- No active Sprint 2 tasks.

### Backlog
- [ ] Gmail OAuth setup (S2-T1 from work plan) - requires browser flow from Shepard-Commander
- [ ] Helm: run real Neon migration and smoke-test Google/GitHub/Vercel flows with production-like env vars.
- [ ] If auto-approve or stored review tiers are added later, introduce a real queue `certainty` column and score items at enqueue time.
- [x] Sprint 1 - S1-T3: Smoke-test `python agent.py audit` against real product line folder.
- [x] Sprint 1 - S1-T4: Smoke-test `--dry-run` flag across all commands.

## Done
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
