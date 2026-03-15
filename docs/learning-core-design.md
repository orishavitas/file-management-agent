# Learning Core — Design Document

**Date:** 2026-03-15
**Status:** Design / Pre-implementation
**Ref:** Architecture.md, PRD.md, filing-rules.yaml

---

## 1. Overview and Purpose

The static classifier (`src/classifier/matcher.py`) applies rules from `config/filing-rules.yaml` to every incoming file. Those rules are authoritative but incomplete: they know nothing about who sent a file, which Gmail label was on the email, or that a specific supplier always sends Apex CAD files. Every time the human reviewer approves, skips, or redirects a move, that signal is currently lost.

The **Learning Core** captures those signals and turns them into computable certainty. It sits between the classifier and the review queue, enriching every `ClassificationResult` with a `certainty` score on a 1–5 scale. High-certainty items can be auto-approved or batch-approved without reading. Low-certainty items surface for manual attention.

### Design constraints

- **Never overrides static rules.** `filing-rules.yaml` is the human's ground truth. Learned patterns only add weight; they cannot contradict a static HIGH-confidence rule. Conflicts between static and learned are always surfaced as certainty=1.
- **Fully transparent.** All learned patterns are mirrored to `data/learned-rules.yaml` in human-readable form. Humans can inspect, edit, or delete any entry.
- **Incremental.** The learning core is additive. The agent works correctly without it; adding it improves automation over time.
- **No external dependencies beyond what already exists.** Uses SQLite (already present), Gmail API (already authorized), and standard Python.

### Certainty scale

| Level | Meaning | Review action |
|-------|---------|---------------|
| 5 | Confirmed multiple times by static + learned signals | Auto-approvable (opt-in flag) |
| 4 | Strong learned signal (sender rule, confirmed Gmail label) | Batch-approvable without reading |
| 3 | Static rule match + some supporting learned data | Batch-approvable, visually flagged |
| 2 | Weak — single data point, no static rule support | Manual review required |
| 1 | Conflict between static and learned, or first-time file type | Always manual, never auto-approved |

---

## 2. Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                          INBOX SOURCES                                 │
│   Downloads/                       Gmail attachments                   │
└────────┬────────────────────────────────┬───────────────────────────── ┘
         │                               │
         ▼                               ▼
┌─────────────────────────────────────────────────────────────────────── ┐
│                           CLASSIFIER                                   │
│                    src/classifier/matcher.py                           │
│                                                                        │
│   1. Load filing-rules.yaml                                            │
│   2. Match product (alias + SKU)                                       │
│   3. Match subfolder (keyword > extension)                             │
│   4. Emit ClassificationResult(product, subfolder, static_confidence) │
└────────────────────────────┬───────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────── ┐
│                        LEARNING CORE  ← NEW                            │
│                          src/learning/                                 │
│                                                                        │
│   ┌──────────────┐   ┌──────────────┐   ┌──────────────────────────┐  │
│   │ extractor.py │   │  scorer.py   │   │       store.py           │  │
│   │              │   │              │   │                          │  │
│   │ Gmail labels │──▶│ combine:     │   │ learned_patterns table   │  │
│   │ Subject parse│   │  static conf │   │ gmail_senders table      │  │
│   │ Thread ctx   │   │  + learned   │   │ gmail_labels table       │  │
│   │ Move log     │   │  certainty   │   │ corrections table        │  │
│   │ Corrections  │   │  → 1-5 score │   │                          │  │
│   └──────────────┘   └──────┬───────┘   └──────────────────────────┘  │
│                             │                        ▲                 │
│                             │           ┌────────────┘                 │
│                   ┌─────────┘           │                              │
│                   │              ┌──────────────┐                      │
│                   │              │  mirror.py   │                      │
│                   │              │              │                      │
│                   │              │ export →     │                      │
│                   │              │ data/learned │                      │
│                   │              │ -rules.yaml  │                      │
│                   │              │              │                      │
│                   │              │ import ←     │                      │
│                   │              │ human edits  │                      │
│                   │              └──────────────┘                      │
└───────────────────┼─────────────────────────────────────────────────── ┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────────────── ┐
│                     ENRICHED CLASSIFICATION RESULT                     │
│        ClassificationResult + certainty(1-5) + signals[]              │
└────────────────────────────┬───────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────── ┐
│                      PENDING QUEUE (SQLite)                            │
│                       data/queue.db                                    │
│          pending_moves.certainty column added to existing table        │
└────────────────────────────┬───────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────── ┐
│                         REVIEW CLI                                     │
│   certainty=5 → auto-approved (if opt-in flag set)                     │
│   certainty=4 → shown in fast-batch tier                               │
│   certainty=3 → shown in review list, flagged yellow                   │
│   certainty=1-2 → shown in manual review tier, never auto-approved    │
└─────────────────────────────────────────────────────────────────────── ┘
         │
         ▼ (after execute)
┌─────────────────────────────────────────────────────────────────────── ┐
│             CORRECTION FEEDBACK LOOP                                   │
│   Review CLI skip / redirect → corrections table                       │
│   store.py adjusts certainty on source pattern                         │
│   mirror.py regenerates data/learned-rules.yaml                        │
└─────────────────────────────────────────────────────────────────────── ┘
```

---

## 3. Module Interfaces

### 3.1 `src/learning/extractor.py`

Responsible for pulling signals from Gmail and from the move log. Does not write to the database itself — returns structured signal objects that `store.py` persists.

```python
@dataclass
class LearnedSignal:
    signal_type: str          # "gmail_label" | "sender" | "subject_pattern" | "thread"
    signal_value: str         # the raw value (label name, email address, pattern string)
    product: str | None       # matched product, or None if product-agnostic
    subfolder: str | None     # matched subfolder, or None if product-level only
    certainty: int            # initial certainty score (1-5)
    source: str               # "gmail_sync" | "move_log" | "correction"


class GmailSignalExtractor:
    def __init__(self, gmail_service, store: LearningStore): ...

    def sync_labels(self) -> list[LearnedSignal]:
        """
        Fetch all Gmail labels via users.labels.list.
        Match label names against keyword_rules in filing-rules.yaml.
        Return one LearnedSignal per matched label.
        """

    def extract_from_message(self, message_id: str) -> list[LearnedSignal]:
        """
        Given a Gmail message ID, extract:
          - sender email → LearnedSignal(signal_type="sender", ...)
          - subject line patterns → LearnedSignal(signal_type="subject_pattern", ...)
          - labels on message → LearnedSignal(signal_type="gmail_label", ...)
        Returns list of signals; caller stores them.
        """

    def extract_thread_context(self, thread_id: str) -> list[LearnedSignal]:
        """
        If any message in thread has a confirmed product, emit one
        LearnedSignal(signal_type="thread", ...) per attachment in thread.
        Certainty=4.
        """


class MoveLogExtractor:
    def __init__(self, log_path: str, store: LearningStore): ...

    def analyze(self) -> dict:
        """
        Read logs/moves.jsonl.
        For each executed move, cross-reference corrections table:
          correction_rate = correction_count / total_count per rule.
        Return summary dict: {rule_label: {total, corrections, correction_rate}}.
        Caller uses this to call store.adjust_certainty_for_rule().
        """
```

### 3.2 `src/learning/scorer.py`

Pure function module — no I/O, no database. Combines a static `ClassificationResult` with a list of matching `LearnedPattern` records into a final certainty score.

```python
@dataclass
class ScoredResult:
    product: str
    subfolder: str
    static_confidence: str       # "HIGH" | "MEDIUM" | "LOW" from static rules
    certainty: int               # 1-5 final score
    signals: list[str]           # human-readable explanation of what fired
    conflict: bool               # True if static and learned disagree on destination


def score(
    static_result: ClassificationResult,
    learned_patterns: list[LearnedPattern],
) -> ScoredResult:
    """
    Applies the combination matrix (see Section 5).
    Returns a ScoredResult with certainty 1-5 and signals list.
    """


def _detect_conflict(
    static_result: ClassificationResult,
    patterns: list[LearnedPattern],
) -> bool:
    """
    Returns True if any learned pattern disagrees on product or subfolder
    versus what the static rule selected.
    """
```

### 3.3 `src/learning/store.py`

All SQLite reads and writes for the learning core. The single source of truth for learned state.

```python
class LearningStore:
    def __init__(self, db_path: str): ...

    # Pattern CRUD
    def upsert_pattern(self, signal: LearnedSignal) -> int: ...
    def get_patterns_for_file(
        self,
        filename: str,
        sender: str | None,
        gmail_labels: list[str],
    ) -> list[LearnedPattern]: ...
    def adjust_certainty(self, pattern_id: int, delta: int) -> None: ...
    def delete_pattern(self, pattern_id: int) -> None: ...
    def all_patterns(self) -> list[LearnedPattern]: ...

    # Sender tracking
    def upsert_sender(self, email: str, product: str, confirmed: bool) -> None: ...
    def get_sender(self, email: str) -> GmailSender | None: ...
    def promote_sender_if_threshold(self, email: str, threshold: int = 3) -> bool:
        """If confirmed_count >= threshold, elevate sender certainty to 4."""

    # Label tracking
    def upsert_label(self, label_name: str, label_id: str, subfolder: str, certainty: int) -> None: ...
    def get_label(self, label_name: str) -> GmailLabel | None: ...

    # Corrections
    def record_correction(
        self,
        queue_item_id: int,
        original_product: str,
        original_subfolder: str,
        corrected_product: str,
        corrected_subfolder: str,
    ) -> None: ...
    def correction_rate_by_rule(self) -> dict[str, float]: ...

    # Bulk import (from YAML mirror)
    def import_from_yaml(self, yaml_path: str) -> int:
        """Overwrite SQLite from human-edited YAML. Returns count of records written."""
```

### 3.4 `src/learning/mirror.py`

Synchronizes between SQLite (runtime) and `data/learned-rules.yaml` (human-editable).

```python
class LearningMirror:
    def __init__(self, store: LearningStore, yaml_path: str): ...

    def export(self) -> None:
        """
        Read all records from store.
        Write data/learned-rules.yaml in canonical format.
        Preserves any human-added 'note:' fields.
        Called automatically after every store write.
        """

    def import_edits(self) -> dict:
        """
        Read data/learned-rules.yaml.
        Validate schema (no unknown signal_types, certainty in 1-5).
        Diff against current SQLite state.
        Apply: update certainty, delete removed entries, add new entries.
        Returns summary: {updated: N, deleted: N, added: N, errors: []}.
        """

    def diff(self) -> list[str]:
        """
        Return human-readable list of differences between YAML and SQLite.
        Used by 'python agent.py learn --export --dry-run'.
        """
```

---

## 4. SQLite Schema

All four tables live in the existing `data/queue.db` database. Migration is additive — no changes to the existing `pending_moves` table structure, only a new `certainty` column added.

```sql
-- ============================================================
-- Migration: add certainty column to existing pending_moves
-- ============================================================
ALTER TABLE pending_moves
  ADD COLUMN certainty INTEGER NOT NULL DEFAULT 3;


-- ============================================================
-- learned_patterns
-- Core table for all signal→destination mappings.
-- ============================================================
CREATE TABLE IF NOT EXISTS learned_patterns (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,

    -- Signal that triggered this pattern
    signal_type      TEXT NOT NULL CHECK (signal_type IN (
                         'gmail_label',
                         'sender',
                         'subject_pattern',
                         'thread',
                         'filename_keyword',
                         'move_log'
                     )),
    signal_value     TEXT NOT NULL,   -- e.g. "quotes", "hiba@company.com", "apex quote"

    -- Where this signal routes to
    product          TEXT,            -- NULL = signal applies across all products
    subfolder        TEXT,            -- NULL = product-level match only

    -- Learning state
    certainty        INTEGER NOT NULL DEFAULT 2 CHECK (certainty BETWEEN 1 AND 5),
    hit_count        INTEGER NOT NULL DEFAULT 1,
    correction_count INTEGER NOT NULL DEFAULT 0,

    -- Metadata
    note             TEXT,            -- human-editable note (preserved on export/import)
    created_at       TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at       TEXT NOT NULL DEFAULT (datetime('now')),

    -- Uniqueness: one pattern per (signal_type, signal_value, product, subfolder)
    UNIQUE (signal_type, signal_value, product, subfolder)
);

CREATE INDEX IF NOT EXISTS idx_lp_signal ON learned_patterns (signal_type, signal_value);
CREATE INDEX IF NOT EXISTS idx_lp_product ON learned_patterns (product);


-- ============================================================
-- gmail_senders
-- Tracks sender email → product mapping.
-- After confirmed_count >= 3, certainty elevates to 4.
-- ============================================================
CREATE TABLE IF NOT EXISTS gmail_senders (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    email          TEXT NOT NULL UNIQUE,
    product        TEXT NOT NULL,
    certainty      INTEGER NOT NULL DEFAULT 2 CHECK (certainty BETWEEN 1 AND 5),
    hit_count      INTEGER NOT NULL DEFAULT 1,
    confirmed_count INTEGER NOT NULL DEFAULT 0,  -- moves confirmed without correction
    updated_at     TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_gs_email ON gmail_senders (email);


-- ============================================================
-- gmail_labels
-- Maps Gmail label names/IDs to subfolders.
-- Populated from users.labels.list sync.
-- ============================================================
CREATE TABLE IF NOT EXISTS gmail_labels (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    label_name  TEXT NOT NULL UNIQUE,
    label_id    TEXT NOT NULL,       -- Gmail API label ID (e.g. "Label_123")
    subfolder   TEXT NOT NULL,       -- target subfolder (e.g. "_Docs/Quotes")
    certainty   INTEGER NOT NULL DEFAULT 4 CHECK (certainty BETWEEN 1 AND 5),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);


-- ============================================================
-- corrections
-- Immutable log of every manual correction.
-- Used by MoveLogExtractor to compute per-rule correction rates.
-- ============================================================
CREATE TABLE IF NOT EXISTS corrections (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    queue_item_id         INTEGER NOT NULL REFERENCES pending_moves(id),
    original_product      TEXT NOT NULL,
    original_subfolder    TEXT NOT NULL,
    corrected_product     TEXT NOT NULL,
    corrected_subfolder   TEXT NOT NULL,
    correction_source     TEXT NOT NULL DEFAULT 'cli',  -- "cli" | "batch" | "yaml_import"
    created_at            TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_corr_queue ON corrections (queue_item_id);
CREATE INDEX IF NOT EXISTS idx_corr_product ON corrections (original_product, original_subfolder);
```

---

## 5. Scoring Algorithm

`scorer.py` implements the following combination matrix. The static classifier always runs first and returns `static_confidence` as HIGH / MEDIUM / LOW. The learning core queries `store.py` for all matching patterns for the current file, and the scorer combines them.

### Step 1 — Gather inputs

```
static_result   = ClassificationResult(product, subfolder, confidence=HIGH|MEDIUM|LOW)
learned_matches = store.get_patterns_for_file(filename, sender, gmail_labels)
```

`get_patterns_for_file` returns patterns ordered by certainty descending. The highest-certainty matching pattern is the `best_learned`.

### Step 2 — Conflict check

If `learned_matches` contains any pattern where `product != static_result.product` OR `subfolder != static_result.subfolder` (for non-null values), set `conflict = True`.

If `conflict = True`:
- **Final certainty = 1**
- Flag the item for manual review
- Do not apply combination matrix
- `signals = ["CONFLICT: static→{static.product}/{static.subfolder} vs learned→{pattern.product}/{pattern.subfolder}"]`

### Step 3 — Combination matrix (no conflict)

| Static confidence | Best learned certainty | Final certainty | Notes |
|-------------------|----------------------|-----------------|-------|
| HIGH | 5 | **5** | Auto-approvable |
| HIGH | 4 | **5** | Strong corroboration |
| HIGH | 3 | **4** | Good enough for fast batch |
| HIGH | 2 | **3** | Static solid, light learning |
| HIGH | none | **3** | Static alone is always 3+ |
| MEDIUM | 5 | **4** | Learning elevates medium |
| MEDIUM | 4 | **4** | |
| MEDIUM | 3 | **3** | |
| MEDIUM | 2 | **2** | |
| MEDIUM | none | **2** | Medium alone stays low |
| LOW | 5 | **4** | Learning helps but LOW stays capped |
| LOW | 4 | **3** | |
| LOW | 3 | **2** | |
| LOW | any / none | **1** | LOW with weak or no learning = manual |

Cap rule: **A LOW static confidence score can never produce a final certainty of 5.** Learning can improve but not fully override a fundamentally weak static match.

### Step 4 — Assemble signals list

Populate `ScoredResult.signals` with human-readable strings for every signal that fired, for example:

```
signals = [
  "static: keyword 'quote' → _Docs/Quotes (HIGH)",
  "gmail_label: 'quotes' → _Docs/Quotes (certainty=5, 23 hits)",
  "sender: hiba@company.com → Apex (certainty=4, 8 hits)",
]
```

These appear in the review CLI next to each pending move so the reviewer understands why a certainty level was assigned.

### Step 5 — Correction feedback (post-move)

When the reviewer corrects a move (skip or redirect):

1. `store.record_correction(...)` inserts into `corrections`.
2. Locate the `learned_patterns` row for the signal that drove the wrong classification.
3. Decrement `certainty` by 1 (floor = 1), increment `correction_count`.
4. Locate the pattern for the correct destination (if it exists) and increment `certainty` by 1 (ceil = 5), increment `hit_count`.
5. If no pattern exists for the correct destination, create one at certainty=2.
6. Call `mirror.export()` to regenerate `data/learned-rules.yaml`.

---

## 6. Gmail Query Strategy

The Gmail API charges quota per API call. The strategy uses targeted queries to minimize calls while maximizing signal coverage.

### Query tiers (run in order, stop when queue is satisfied)

**Tier 1 — Label-targeted queries (highest signal, lowest cost)**

For each `gmail_labels` row in the learning store, issue one query per label:

```
has:attachment label:{label_name} newer_than:{days}d
```

Examples:
```
has:attachment label:quotes newer_than:7d
has:attachment label:CAD newer_than:7d
has:attachment label:renders newer_than:7d
```

Each result immediately gets `certainty=4` minimum from the label mapping. These are the highest-ROI calls.

**Tier 2 — Known sender queries**

For each `gmail_senders` row with `certainty >= 4`:

```
has:attachment from:{email} newer_than:{days}d
```

Example:
```
has:attachment from:hiba@company.com newer_than:7d
```

Skip if the message was already returned in Tier 1 (deduplicate by message ID).

**Tier 3 — Product keyword queries**

For products with no confirmed senders or labels yet, sweep by product name:

```
has:attachment newer_than:{days}d (apex OR APX)
has:attachment newer_than:{days}d (swell OR SWL)
```

Only run for products that have had at least one prior move (avoid noisy results for products never seen by Gmail).

**Tier 4 — Fallback full scan (first run or --full flag)**

```
has:attachment newer_than:{days}d
```

Used on first run or when `--full` flag is passed to `python agent.py sync --source gmail --full`. Results feed the extractor which begins building the learned signal database.

### Deduplication

Track processed message IDs in memory during a single sync run. The same message ID returned by multiple label queries is processed once.

### Rate limit budget

| Tier | Estimated calls per sync | Quota units |
|------|--------------------------|-------------|
| Tier 1 (10 labels) | 10–30 | 300 |
| Tier 2 (20 senders) | 20–60 | 600 |
| Tier 3 (product sweep) | 10–30 | 300 |
| Tier 4 (fallback) | 1–5 | 50 |
| **Total per daily sync** | ~50–120 | **~1250** |

Well within the 250 quota units/second limit and typical daily quotas.

### Thread context extraction

When a message is fetched in any tier, check if its thread has other messages. If the thread subject or labels indicate a product with certainty >= 4, mark all attachments in that thread with `signal_type="thread"` at `certainty=4`. This means a single confirmed email in a thread raises the certainty of all other attachments in that thread without extra API calls — thread messages are returned as part of `users.threads.get`, which is a single call.

---

## 7. Human Editing Workflow

The YAML mirror makes the learning state inspectable and correctable without SQL knowledge.

### Viewing the current learned rules

```bash
python agent.py learn --export
```

Opens (or regenerates) `data/learned-rules.yaml`. The file is also auto-regenerated after every learning update.

### Editing certainty

Open `data/learned-rules.yaml` in any text editor. Find the pattern and change the `certainty:` value. Valid values are 1–5.

```yaml
  - signal_type: sender
    signal_value: unknown@mystery-supplier.com
    product: Edge Band
    subfolder: null
    certainty: 2      # ← change to 1 to always manual-review this sender
    hit_count: 2
    correction_count: 1
```

Then apply:

```bash
python agent.py learn --apply
```

`mirror.py` diffs the YAML against SQLite, applies updates, and reports a summary:

```
Applying learned-rules.yaml → data/queue.db
  Updated:  3 patterns (certainty changes)
  Deleted:  1 pattern (removed from YAML)
  Added:    0 patterns
  Errors:   0
Done.
```

### Deleting a bad pattern

Remove the entire YAML entry (all lines of the block), save, and run `python agent.py learn --apply`. The pattern is deleted from SQLite.

### Adding a pattern manually

Add a new block to the `patterns:` list in the YAML with `signal_type`, `signal_value`, `product`, `subfolder`, and `certainty`. Run `python agent.py learn --apply`. The pattern is inserted at `hit_count=0`.

### What you can and cannot edit

| Field | Editable | Notes |
|-------|----------|-------|
| `certainty` | Yes | Core use case |
| `note` | Yes | Free text, preserved across exports |
| `signal_type` | No | Used as key — changing breaks the lookup |
| `signal_value` | No | Used as key — changing creates a duplicate |
| `product` | No | Used as key |
| `subfolder` | No | Used as key |
| `hit_count` | No | Overwritten on next store write |
| `correction_count` | No | Overwritten on next store write |

The YAML header includes a reminder:
```yaml
# DO NOT edit signal_type, signal_value, product, or subfolder — these are keys.
# Edit certainty (1-5) or add/delete full blocks, then run: python agent.py learn --apply
```

---

## 8. CLI Command Reference

All new commands extend the existing `agent.py` CLI.

### `python agent.py learn`

```
python agent.py learn --from gmail-labels
```
Sync Gmail labels to the `gmail_labels` table. Matches each label name against `keyword_rules` in `filing-rules.yaml`. Emits new rows at `certainty=4`. Existing rows are not downgraded. Regenerates `data/learned-rules.yaml` on completion.

```
python agent.py learn --from move-log
```
Re-analyze `logs/moves.jsonl`. Computes per-rule correction rates. Rules with `correction_rate > 0.3` (30%) have their `certainty` decremented by 1. Prints a summary table.

```
python agent.py learn --apply
```
Read `data/learned-rules.yaml`, diff against SQLite, apply all changes. Validates schema before writing. Prints summary of changes.

```
python agent.py learn --export
```
Regenerate `data/learned-rules.yaml` from current SQLite state. Safe to run anytime — replaces the file. Notes added by the human are preserved if `--apply` was run since the last human edit.

```
python agent.py learn --export --dry-run
```
Print the diff between current SQLite and current YAML without writing anything.

```
python agent.py learn --status
```
Print a summary of the current learning state:
```
Learned rules: 47 patterns, 12 senders, 8 labels
Top patterns by hit count:
  gmail_label "quotes" → _Docs/Quotes        certainty=5  hits=23  corrections=0
  sender hiba@company.com → Apex             certainty=4  hits=8   corrections=1
  subject_pattern "apex quote" → Apex/Quotes certainty=5  hits=5   corrections=0
Correction rates by static rule:
  Images (default) — 34% corrected  (certainty reduced)
  CAD files        —  2% corrected  (healthy)
```

### `python agent.py correct`

```
python agent.py correct <queue_id> --dest "Product/subfolder"
```
Manually record a correction for a queue item. Updates the `corrections` table, adjusts certainty on the relevant learned pattern, and regenerates `data/learned-rules.yaml`.

Example:
```
python agent.py correct 47 --dest "Swell/_Docs/Quotes"
```

This command is also invoked automatically by the review CLI when the user redirects a move during a review session — it does not need to be called manually in normal use.

### `python agent.py sync` (extended)

The existing `sync --source gmail` command gains an optional flag:

```
python agent.py sync --source gmail --days 7 --learn
```

The `--learn` flag causes `extractor.extract_from_message()` to run on every fetched message, feeding sender and subject signals into the learning store in the same pass as the attachment download.

---

## 9. Integration Points with Existing Classifier

### 9.1 `ClassificationResult` — extended dataclass

The existing `ClassificationResult` in `src/classifier/matcher.py` gains two new fields:

```python
@dataclass
class ClassificationResult:
    product: str
    subfolder: str
    confidence: str          # "HIGH" | "MEDIUM" | "LOW" — unchanged
    source_rule: str         # unchanged

    # NEW — added by learning core
    certainty: int = 3       # 1-5 score; defaults to 3 if learning core not active
    signals: list[str] = field(default_factory=list)  # explanatory signal strings
    conflict: bool = False   # True if static and learned disagree
```

Backward compatible: existing code that reads `confidence` is unaffected. New code reads `certainty`.

### 9.2 Classifier call chain

The classifier in `matcher.py` does not call the learning core directly. Instead, `agent.py` (or `gmail_fetcher.py`) calls the classifier first, then calls the scorer:

```python
# In agent.py / gmail_fetcher.py (pseudocode)
from src.classifier.matcher import classify
from src.learning.store import LearningStore
from src.learning.scorer import score

store = LearningStore("data/queue.db")
result = classify(filepath)

learned = store.get_patterns_for_file(
    filename=result.source_path.name,
    sender=message.sender if from_gmail else None,
    gmail_labels=message.labels if from_gmail else [],
)
scored = score(result, learned)

queue.enqueue(scored)
```

This keeps `matcher.py` unchanged and the learning core optional — the agent works without it, it just uses the default `certainty=3`.

### 9.3 Queue table — migration

The only change to the existing `pending_moves` table is `ALTER TABLE pending_moves ADD COLUMN certainty INTEGER NOT NULL DEFAULT 3`. All existing rows get `certainty=3`. The review CLI reads this column to tier the display.

### 9.4 Review CLI — tiered display

The review CLI gains a tiered queue view based on `certainty`:

```
Auto-approved (certainty=5, --auto-approve enabled): 3 items  [skipped to execute]

Fast batch (certainty=4): 8 items
> a8  to approve all | s  to skip

Review list (certainty=3): 14 items
> a  approve  s  skip  r=redirect

Manual (certainty=1-2): 6 items [one at a time, no batch commands]
```

Items in the "Manual" tier display their `signals` list to explain why certainty is low.

### 9.5 Executor — feedback hook

After `executor.py` successfully moves a file, it calls:

```python
store.upsert_sender(email=move.source_sender, product=move.product, confirmed=True)
store.promote_sender_if_threshold(email=move.source_sender)
```

This is the passive sender-learning mechanism: confirmed moves increment `confirmed_count`, and once threshold (3) is reached, that sender is elevated to `certainty=4`.

### 9.6 `filing-rules.yaml` — read-only to learning core

The learning core reads `filing-rules.yaml` only for:
- Matching Gmail label names against `keyword_rules` (to auto-populate `gmail_labels` table)
- Validating that a `subfolder` in a learned pattern exists in the `folder_templates` section

The learning core never writes to `filing-rules.yaml`. That file is the human's domain.

---

## Appendix A — `learned-rules.yaml` Full Format

```yaml
# ============================================================
# LEARNED RULES — auto-generated by file-management agent
# Human-editable: edit certainty (1-5) or add/delete blocks.
# DO NOT edit signal_type, signal_value, product, subfolder —
# these are keys used internally. Changes will be ignored.
# After editing: run  python agent.py learn --apply
# ============================================================

last_updated: 2026-03-15T10:30:00Z
total_patterns: 47
total_senders: 12
total_labels: 8

patterns:
  - signal_type: gmail_label
    signal_value: quotes
    product: null
    subfolder: _Docs/Quotes
    certainty: 5
    hit_count: 23
    correction_count: 0
    note: "Auto-learned from Gmail label sync"

  - signal_type: sender
    signal_value: hiba@company.com
    product: Apex
    subfolder: null
    certainty: 4
    hit_count: 8
    correction_count: 1
    note: "Confirmed sender for Apex files"

  - signal_type: subject_pattern
    signal_value: "apex quote"
    product: Apex
    subfolder: _Docs/Quotes
    certainty: 5
    hit_count: 5
    correction_count: 0
    note: "Subject pattern: 'apex quote'"

gmail_senders:
  - email: hiba@company.com
    product: Apex
    certainty: 4
    hit_count: 8
    confirmed_count: 7

gmail_labels:
  - label_name: quotes
    label_id: Label_123
    subfolder: _Docs/Quotes
    certainty: 5
  - label_name: CAD
    label_id: Label_456
    subfolder: solid/_CAD dev
    certainty: 5
```

---

## Appendix B — File Locations

```
file-management-agent/
  src/
    learning/
      __init__.py
      extractor.py       # GmailSignalExtractor, MoveLogExtractor
      scorer.py          # score(), _detect_conflict()
      store.py           # LearningStore (SQLite CRUD)
      mirror.py          # LearningMirror (YAML export/import)
  data/
    queue.db             # existing — gains 4 new tables + certainty column
    learned-rules.yaml   # auto-generated, human-editable mirror
  docs/
    learning-core-design.md   # this document
```

No changes to `config/`, `logs/`, or any existing `src/` module except the two backward-compatible additions noted in Section 9.
