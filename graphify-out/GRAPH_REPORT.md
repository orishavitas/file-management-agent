# Graph Report - C:\Users\OriShavit\Documents\GitHub\file-management-agent  (2026-05-06)

## Corpus Check
- 105 files · ~106,998 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 475 nodes · 1021 edges · 61 communities detected
- Extraction: 48% EXTRACTED · 52% INFERRED · 0% AMBIGUOUS · INFERRED: 529 edges (avg confidence: 0.7)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]
- [[_COMMUNITY_Community 17|Community 17]]
- [[_COMMUNITY_Community 18|Community 18]]
- [[_COMMUNITY_Community 19|Community 19]]
- [[_COMMUNITY_Community 20|Community 20]]
- [[_COMMUNITY_Community 21|Community 21]]
- [[_COMMUNITY_Community 22|Community 22]]
- [[_COMMUNITY_Community 23|Community 23]]
- [[_COMMUNITY_Community 24|Community 24]]
- [[_COMMUNITY_Community 25|Community 25]]
- [[_COMMUNITY_Community 26|Community 26]]
- [[_COMMUNITY_Community 27|Community 27]]
- [[_COMMUNITY_Community 28|Community 28]]
- [[_COMMUNITY_Community 29|Community 29]]
- [[_COMMUNITY_Community 30|Community 30]]
- [[_COMMUNITY_Community 31|Community 31]]
- [[_COMMUNITY_Community 32|Community 32]]
- [[_COMMUNITY_Community 33|Community 33]]
- [[_COMMUNITY_Community 34|Community 34]]
- [[_COMMUNITY_Community 35|Community 35]]
- [[_COMMUNITY_Community 36|Community 36]]
- [[_COMMUNITY_Community 37|Community 37]]
- [[_COMMUNITY_Community 38|Community 38]]
- [[_COMMUNITY_Community 39|Community 39]]
- [[_COMMUNITY_Community 40|Community 40]]
- [[_COMMUNITY_Community 41|Community 41]]
- [[_COMMUNITY_Community 42|Community 42]]
- [[_COMMUNITY_Community 43|Community 43]]
- [[_COMMUNITY_Community 44|Community 44]]
- [[_COMMUNITY_Community 45|Community 45]]
- [[_COMMUNITY_Community 46|Community 46]]
- [[_COMMUNITY_Community 47|Community 47]]
- [[_COMMUNITY_Community 48|Community 48]]
- [[_COMMUNITY_Community 49|Community 49]]
- [[_COMMUNITY_Community 50|Community 50]]
- [[_COMMUNITY_Community 51|Community 51]]
- [[_COMMUNITY_Community 52|Community 52]]
- [[_COMMUNITY_Community 53|Community 53]]
- [[_COMMUNITY_Community 54|Community 54]]
- [[_COMMUNITY_Community 55|Community 55]]
- [[_COMMUNITY_Community 56|Community 56]]
- [[_COMMUNITY_Community 57|Community 57]]
- [[_COMMUNITY_Community 58|Community 58]]
- [[_COMMUNITY_Community 59|Community 59]]
- [[_COMMUNITY_Community 60|Community 60]]

## God Nodes (most connected - your core abstractions)
1. `LearningStore` - 61 edges
2. `QueueManager` - 45 edges
3. `PatternExtractor` - 32 edges
4. `Matcher` - 30 edges
5. `GmailFetcher` - 26 edges
6. `Settings` - 25 edges
7. `DownloadsHandler` - 25 edges
8. `getDb()` - 24 edges
9. `Mover` - 24 edges
10. `SOPValidator` - 21 edges

## Surprising Connections (you probably didn't know these)
- `cmd_audit()` --calls--> `test_cmd_audit_sop_writes_combined_report()`  [INFERRED]
  C:\Users\OriShavit\Documents\GitHub\file-management-agent\agent.py → C:\Users\OriShavit\Documents\GitHub\file-management-agent\tests\test_sop_validator.py
- `Extracts learning signals from:   1. Gmail message headers (sender, labels)   2.` --uses--> `LearningStore`  [INFERRED]
  C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\extractor.py → C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\store.py
- `Extracts learning signals from Gmail messages and the move log.` --uses--> `LearningStore`  [INFERRED]
  C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\extractor.py → C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\store.py
- `Extract sender and label signals from a Gmail message dict.         message: ful` --uses--> `LearningStore`  [INFERRED]
  C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\extractor.py → C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\store.py
- `Import corrections from YAML back to SQLite.     Only updates entries where cou` --uses--> `LearningStore`  [INFERRED]
  C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\mirror.py → C:\Users\OriShavit\Documents\GitHub\file-management-agent\src\learning\store.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (43): File Management Agent — CLI entrypoint.  Usage:   python agent.py watch, Sync Gmail attachments into the pending queue., Extract patterns from move log and update learning store., Show recent human corrections from the learning store., Start file system watcher — blocks until Ctrl+C., Interactive batch-approve review session., Audit folder structure against expected templates., BaseSettings (+35 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (41): decryptSecret(), encryptSecret(), keyFromEnv(), getOpenPullRequests(), githubForInstallation(), githubInstallUrl(), listInstallationRepos(), privateKey() (+33 more)

### Community 2 - "Community 2"
Cohesion: 0.08
Nodes (26): Read moves.jsonl and feed executed moves as 'correct' feedback.         Returns, Extract email address from 'Name <email@domain.com>' format., export_to_yaml(), Mirror: exports learned patterns from SQLite → YAML for human review/editing, a, Export all learned patterns to YAML. Returns output path., Interactive batch-approve terminal session.      Commands:       a        — a, Combines static certainty (from filing-rules.yaml) with learned pattern history, Returns a final certainty score (1-5).          Args:             product: Produ (+18 more)

### Community 3 - "Community 3"
Cohesion: 0.08
Nodes (29): cmd_audit(), cmd_corrections(), cmd_learn(), cmd_review(), cmd_sync(), cmd_watch(), _settings(), get_credentials() (+21 more)

### Community 4 - "Community 4"
Cohesion: 0.15
Nodes (16): Check if this Gmail message was already processed (by source_path prefix)., QueueManager, SQLite-backed pending moves queue. Thread-safe via BEGIN IMMEDIATE., import_from_yaml(), Import corrections from YAML back to SQLite.     Only updates entries where cou, init_db(), Initialize database with WAL mode and create schema., db_path() (+8 more)

### Community 5 - "Community 5"
Cohesion: 0.18
Nodes (15): _approve_items(), _certainty_text(), _display_destination(), _fmt_confidence(), _print_help(), _print_list(), _redirect_item(), run_review_session() (+7 more)

### Community 6 - "Community 6"
Cohesion: 0.17
Nodes (12): ClassificationResult, Result of classifying a single file., _load_yaml(), Matcher, Two-stage classifier:       1. Product match: filename against product names/ali, Match stem against product aliases and SKU prefixes. Longest alias first to avoi, Return product names with partial word overlap for LOW confidence hints., Returns (subfolder, confidence, rule_name). Keyword rules override extension rul (+4 more)

### Community 7 - "Community 7"
Cohesion: 0.15
Nodes (12): Mover, Moves a file from source to the correct product subfolder.     Writes a JSONL l, Append one JSON line to moves.jsonl., Move source_path into product_line/product/subfolder/.         Returns destinat, Move source_path to an already resolved destination under product_line_path., test_dry_run_does_not_move(), test_move_creates_destination_dir(), test_move_locked_file_logs_failure() (+4 more)

### Community 8 - "Community 8"
Cohesion: 0.22
Nodes (11): Read-only validator for machine-checkable product-line SOP rules., SOPValidator, _rules_by_id(), _sku(), _sop_path(), test_cmd_audit_sop_writes_combined_report(), test_sop_validator_flags_file_at_product_root(), test_sop_validator_flags_forbidden_substring() (+3 more)

### Community 9 - "Community 9"
Cohesion: 0.27
Nodes (12): FileSystemEventHandler, _display_dest(), DownloadsHandler, Handles new file creation events in the Downloads folder.     Classifies the fil, Integration tests — full pipeline: classify → enqueue → review.  Covers Sprint 1, test_approve_all_five_files_land_correctly(), test_approve_moves_file_and_writes_log(), test_handler_classifies_and_enqueues() (+4 more)

### Community 10 - "Community 10"
Cohesion: 0.25
Nodes (12): test_collect_renames_sorts_deepest_first(), test_dry_run_touches_nothing(), test_live_run_renames_typo_folder(), test_live_run_strips_bidi_marks(), test_trailing_whitespace_is_stripped_by_name_normalizer(), collect_renames(), load_sop(), main() (+4 more)

### Community 11 - "Community 11"
Cohesion: 0.26
Nodes (12): test_ambiguous_multiple_products_is_low_confidence(), test_bom_pdf_keyword_overrides_extension(), test_cad_file_classified_correctly(), test_corrected_dropbox_product_names_classify(), test_default_route_uses_common_inbox(), test_dest_path_none_without_product_line_path(), test_excel_file_to_docs(), test_ignored_file_returns_none() (+4 more)

### Community 12 - "Community 12"
Cohesion: 0.18
Nodes (10): Test that all products have name, aliases, and folder_template., S2-T3: canonical product names must match the real Dropbox folders., Test that all keyword rules have keywords, subfolder, and confidence., Test that all extension rules have extensions, subfolder, and confidence., Test that filing-rules.yaml can be loaded and has main sections., test_all_products_have_required_fields(), test_extension_rules_have_required_fields(), test_filing_rules_loads() (+2 more)

### Community 13 - "Community 13"
Cohesion: 0.5
Nodes (0): 

### Community 14 - "Community 14"
Cohesion: 0.67
Nodes (0): 

### Community 15 - "Community 15"
Cohesion: 0.67
Nodes (0): 

### Community 16 - "Community 16"
Cohesion: 0.67
Nodes (0): 

### Community 17 - "Community 17"
Cohesion: 0.67
Nodes (0): 

### Community 18 - "Community 18"
Cohesion: 1.0
Nodes (0): 

### Community 19 - "Community 19"
Cohesion: 1.0
Nodes (0): 

### Community 20 - "Community 20"
Cohesion: 1.0
Nodes (0): 

### Community 21 - "Community 21"
Cohesion: 1.0
Nodes (0): 

### Community 22 - "Community 22"
Cohesion: 1.0
Nodes (0): 

### Community 23 - "Community 23"
Cohesion: 1.0
Nodes (0): 

### Community 24 - "Community 24"
Cohesion: 1.0
Nodes (0): 

### Community 25 - "Community 25"
Cohesion: 1.0
Nodes (0): 

### Community 26 - "Community 26"
Cohesion: 1.0
Nodes (0): 

### Community 27 - "Community 27"
Cohesion: 1.0
Nodes (0): 

### Community 28 - "Community 28"
Cohesion: 1.0
Nodes (0): 

### Community 29 - "Community 29"
Cohesion: 1.0
Nodes (1): External reporting integrations.

### Community 30 - "Community 30"
Cohesion: 1.0
Nodes (0): 

### Community 31 - "Community 31"
Cohesion: 1.0
Nodes (0): 

### Community 32 - "Community 32"
Cohesion: 1.0
Nodes (0): 

### Community 33 - "Community 33"
Cohesion: 1.0
Nodes (0): 

### Community 34 - "Community 34"
Cohesion: 1.0
Nodes (0): 

### Community 35 - "Community 35"
Cohesion: 1.0
Nodes (0): 

### Community 36 - "Community 36"
Cohesion: 1.0
Nodes (0): 

### Community 37 - "Community 37"
Cohesion: 1.0
Nodes (0): 

### Community 38 - "Community 38"
Cohesion: 1.0
Nodes (0): 

### Community 39 - "Community 39"
Cohesion: 1.0
Nodes (0): 

### Community 40 - "Community 40"
Cohesion: 1.0
Nodes (0): 

### Community 41 - "Community 41"
Cohesion: 1.0
Nodes (0): 

### Community 42 - "Community 42"
Cohesion: 1.0
Nodes (0): 

### Community 43 - "Community 43"
Cohesion: 1.0
Nodes (0): 

### Community 44 - "Community 44"
Cohesion: 1.0
Nodes (0): 

### Community 45 - "Community 45"
Cohesion: 1.0
Nodes (0): 

### Community 46 - "Community 46"
Cohesion: 1.0
Nodes (0): 

### Community 47 - "Community 47"
Cohesion: 1.0
Nodes (0): 

### Community 48 - "Community 48"
Cohesion: 1.0
Nodes (0): 

### Community 49 - "Community 49"
Cohesion: 1.0
Nodes (0): 

### Community 50 - "Community 50"
Cohesion: 1.0
Nodes (0): 

### Community 51 - "Community 51"
Cohesion: 1.0
Nodes (0): 

### Community 52 - "Community 52"
Cohesion: 1.0
Nodes (0): 

### Community 53 - "Community 53"
Cohesion: 1.0
Nodes (0): 

### Community 54 - "Community 54"
Cohesion: 1.0
Nodes (0): 

### Community 55 - "Community 55"
Cohesion: 1.0
Nodes (0): 

### Community 56 - "Community 56"
Cohesion: 1.0
Nodes (0): 

### Community 57 - "Community 57"
Cohesion: 1.0
Nodes (0): 

### Community 58 - "Community 58"
Cohesion: 1.0
Nodes (0): 

### Community 59 - "Community 59"
Cohesion: 1.0
Nodes (0): 

### Community 60 - "Community 60"
Cohesion: 1.0
Nodes (0): 

## Knowledge Gaps
- **21 isolated node(s):** `Configure loguru: JSON file sink + colored terminal sink.`, `Walks the product line directory and compares each product folder     against it`, `Returns a list of dicts, one per active product found in the product line:`, `Return relative subfolder paths (up to 2 levels deep) as 'parent/child' strings.`, `Read-only validator for machine-checkable product-line SOP rules.` (+16 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 18`** (2 nodes): `layout.tsx`, `RootLayout()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 19`** (2 nodes): `page.tsx`, `LoginPage()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 20`** (2 nodes): `AppShell()`, `app-shell.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 21`** (2 nodes): `query-provider.tsx`, `QueryProvider()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 22`** (2 nodes): `project-form.tsx`, `ProjectForm()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 23`** (2 nodes): `sprint-form.tsx`, `SprintForm()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 24`** (2 nodes): `todo-form.tsx`, `TodoForm()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 25`** (2 nodes): `Badge()`, `badge.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 26`** (2 nodes): `Button()`, `button.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 27`** (2 nodes): `select-field.tsx`, `SelectField()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 28`** (2 nodes): `text-field.tsx`, `cn()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 29`** (2 nodes): `__init__.py`, `External reporting integrations.`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 30`** (1 nodes): `drizzle.config.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 31`** (1 nodes): `eslint.config.mjs`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 32`** (1 nodes): `middleware.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 33`** (1 nodes): `next-env.d.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 34`** (1 nodes): `next.config.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 35`** (1 nodes): `postcss.config.mjs`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 36`** (1 nodes): `tailwind.config.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 37`** (1 nodes): `page.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 38`** (1 nodes): `page.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 39`** (1 nodes): `route.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 40`** (1 nodes): `todo-list.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 41`** (1 nodes): `task-form.tsx`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 42`** (1 nodes): `auth.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 43`** (1 nodes): `view-models.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 44`** (1 nodes): `auth-schema.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 45`** (1 nodes): `enums.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 46`** (1 nodes): `integration-schema.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 47`** (1 nodes): `product-schema.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 48`** (1 nodes): `schema.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 49`** (1 nodes): `codex-guard.ps1`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 50`** (1 nodes): `codex-handoff.ps1`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 51`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 52`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 53`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 54`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 55`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 56`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 57`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 58`** (1 nodes): `__init__.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 59`** (1 nodes): `conftest.py`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 60`** (1 nodes): `next-auth.d.ts`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LearningStore` connect `Community 2` to `Community 0`, `Community 3`, `Community 4`, `Community 5`, `Community 7`, `Community 9`?**
  _High betweenness centrality (0.156) - this node is a cross-community bridge._
- **Why does `cmd_audit()` connect `Community 3` to `Community 0`, `Community 8`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 48 inferred relationships involving `LearningStore` (e.g. with `File Management Agent — CLI entrypoint.  Usage:   python agent.py watch` and `Start file system watcher — blocks until Ctrl+C.`) actually correct?**
  _`LearningStore` has 48 INFERRED edges - model-reasoned connections that need verification._
- **Are the 32 inferred relationships involving `QueueManager` (e.g. with `File Management Agent — CLI entrypoint.  Usage:   python agent.py watch` and `Start file system watcher — blocks until Ctrl+C.`) actually correct?**
  _`QueueManager` has 32 INFERRED edges - model-reasoned connections that need verification._
- **Are the 27 inferred relationships involving `PatternExtractor` (e.g. with `File Management Agent — CLI entrypoint.  Usage:   python agent.py watch` and `Start file system watcher — blocks until Ctrl+C.`) actually correct?**
  _`PatternExtractor` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 21 inferred relationships involving `Matcher` (e.g. with `File Management Agent — CLI entrypoint.  Usage:   python agent.py watch` and `Start file system watcher — blocks until Ctrl+C.`) actually correct?**
  _`Matcher` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Are the 18 inferred relationships involving `GmailFetcher` (e.g. with `File Management Agent — CLI entrypoint.  Usage:   python agent.py watch` and `Start file system watcher — blocks until Ctrl+C.`) actually correct?**
  _`GmailFetcher` has 18 INFERRED edges - model-reasoned connections that need verification._