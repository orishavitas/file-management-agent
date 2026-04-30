# TODO

## Active
- [ ] If auto-approve or stored review tiers are added later, introduce a real queue `certainty` column and score items at enqueue time.
- [ ] Sprint 1 — S1-T3: Smoke-test `python agent.py audit` against real product line folder.
- [ ] Sprint 1 — S1-T4: Smoke-test `--dry-run` flag across all commands.
- [ ] Sprint 1 — S1-T5: Fix any classification errors found in real runs.

## Done
- [x] Preserve `source_rule` in move execution logs so learning extraction can attribute successful moves correctly.
- [x] Derive `learning.db` and `learned-rules.yaml` paths from `Settings` instead of string replacement.
- [x] Wire review redirects into `LearningStore` so successful corrections populate `corrections` and adjust learned patterns.
- [x] Show `Scorer` certainty in the review list without changing the queue schema.
- [x] Feed Gmail sender/label learning signals from `GmailFetcher` into the learning store during message processing.
- [x] Add CLI and integration coverage for `learn`, `corrections`, and mirror import/export flows.
- [x] Add end-to-end coverage for Gmail sync learning so sender/label extraction is exercised through the public sync path.
- [x] Decide to keep certainty display-only for now; persisting it would require enqueue-time scoring and a queue schema migration.
- [x] Establish repo-maintained memory/changelog/TODO/handoff conventions.
- [x] Sprint 1 S1-T1: Integration test proves watch → classify → enqueue pipeline on 5 real product filenames.
- [x] Sprint 1 S1-T2: Integration test proves review approve and redirect flows move files to correct subfolders and write log entries.
