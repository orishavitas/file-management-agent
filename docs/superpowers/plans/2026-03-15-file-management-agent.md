# File Management Agent — Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local Python agent that watches Downloads + Gmail, classifies files by product/type, presents a batch-approvable move list, executes approved moves, audits the Dropbox product line folder structure, and learns from corrections and Gmail signals over time.

**Architecture:** Micro-module design — one concern per file, ≤150 lines each. SQLite WAL queue as the central bus between ingestion (watcher/gmail) and output (reviewer/executor). Two-layer classification: static rules (`filing-rules.yaml`) + learning core overlay (certainty 1–5). All modules communicate through the queue; none import each other directly except via the CLI entrypoint.

**Tech Stack:** Python 3.11+, uv, pydantic-settings, loguru, watchdog v6, sqlite-utils, google-api-python-client, tenacity, httpx

**Spec docs:** `docs/Architecture.md`, `docs/PRD.md`, `docs/learning-core-design.md`

---

## File Map

| File | Responsibility |
|------|---------------|
| `pyproject.toml` | uv project config + all dependencies |
| `.env.example` | Template for required env vars |
| `.gitignore` | Exclude .env, data/, staging/, config/gmail_token.json |
| `CLAUDE.md` | Project-level architecture rules for Claude Code |
| `AGENTS.md` | Ralph inter-iteration memory (starts empty) |
| `src/__init__.py` | Empty |
| `src/config.py` | pydantic-settings Settings class (all env vars) |
| `src/log_setup.py` | loguru setup — JSON file + colored terminal |
| `src/queue/schema.py` | SQLite table DDL + sqlite-utils migration |
| `src/queue/manager.py` | enqueue / claim / update / list operations |
| `src/classifier/base.py` | ClassificationResult dataclass + config loader |
| `src/classifier/matcher.py` | Product matching + extension/keyword rules |
| `src/watcher/handler.py` | FileSystemEventHandler subclass |
| `src/watcher/observer.py` | watchdog Observer setup + start/stop |
| `src/executor/mover.py` | shutil.move + moves.jsonl writer |
| `src/executor/reviewer.py` | Terminal batch-approve UI loop |
| `src/gmail/auth.py` | OAuth2 flow + token refresh |
| `src/gmail/fetcher.py` | Gmail search + attachment download to staging/ |
| `src/auditor/scanner.py` | Walk product line, compare vs template |
| `src/auditor/reporter.py` | Generate markdown gap report |
| `agent.py` | CLI entrypoint — argparse, wires modules together |
| `config/filing-rules.yaml` | Products, extension rules, keyword rules, folder templates — single human-editable source of truth. Replaces products.yaml + rules.yaml. |
| `scripts/ralph/ralph.sh` | Ralph loop script |
| `scripts/ralph/prd.json` | Ralph user stories |
| `tests/test_classifier.py` | Unit tests for matcher logic |
| `tests/test_queue.py` | Unit tests for queue operations |
| `tests/test_executor.py` | Unit tests for mover (tmp dirs) |
| `tests/test_auditor.py` | Unit tests for scanner (fixture folder tree) |
| `src/learning/store.py` | SQLite CRUD — learned_patterns, gmail_senders, gmail_labels, corrections |
| `src/learning/extractor.py` | Extract patterns from Gmail labels/subjects/threads and move log |
| `src/learning/scorer.py` | Combine static certainty + learned patterns → final certainty 1–5 |
| `src/learning/mirror.py` | Export/import learned-rules.yaml ↔ SQLite (human editing round-trip) |
| `data/learned-rules.yaml` | Auto-generated human-readable mirror of learned patterns (editable) |
| `tests/test_learning.py` | Unit tests for scorer combination logic and store operations |

---

## Chunk 1: Bootstrap + Config Layer

### Task 1: Initialize uv project

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `.gitignore`

- [ ] **Step 1: Init uv project**

```bash
cd /c/Users/OriShavit/Documents/GitHub/file-management-agent
uv init --no-workspace
```

Expected: creates `pyproject.toml` with `[project]` table, `hello.py` stub (delete it).

- [ ] **Step 2: Add all dependencies**

```bash
uv add watchdog pydantic-settings loguru sqlite-utils "google-api-python-client>=2.120.0" "google-auth-oauthlib>=1.2.0" tenacity httpx pyyaml
uv add --dev pytest pytest-cov mypy ruff
```

Expected: `uv.lock` generated, `.venv/` created.

- [ ] **Step 3: Remove stub, create package skeleton**

```bash
rm hello.py
mkdir -p src/queue src/classifier src/watcher src/executor src/gmail src/auditor
touch src/__init__.py src/queue/__init__.py src/classifier/__init__.py
touch src/watcher/__init__.py src/executor/__init__.py src/gmail/__init__.py src/auditor/__init__.py
mkdir -p config logs reports tests
# data/ and staging/ are gitignored but must exist at runtime; add .gitkeep so git tracks them
mkdir -p data staging
touch data/.gitkeep staging/.gitkeep
```

Note: `data/` and `staging/` are listed in `.gitignore` by directory content, but the `.gitkeep` files ensure the dirs exist after a fresh clone. The `queue.db` and attachment files inside are gitignored.

- [ ] **Step 4: Write `.env.example`**

Create `.env.example`:
```
AGENT_DOWNLOADS_PATH=C:\Users\OriShavit\Downloads
AGENT_PRODUCT_LINE_PATH=C:\Users\OriShavit\Dropbox\Product Team\product line_23.10.19
AGENT_STAGING_PATH=staging
AGENT_DB_PATH=data/queue.db
AGENT_LOG_PATH=logs/moves.jsonl
AGENT_GMAIL_CREDENTIALS_PATH=config/gmail_credentials.json
AGENT_GMAIL_TOKEN_PATH=config/gmail_token.json
AGENT_DRY_RUN=false
```

- [ ] **Step 5: Write `.gitignore`**

Create `.gitignore`:
```
.env
.venv/
data/
staging/
config/gmail_token.json
config/gmail_credentials.json
reports/
__pycache__/
*.pyc
.mypy_cache/
.ruff_cache/
.pytest_cache/
```

- [ ] **Step 6: Write project-level `CLAUDE.md`**

Create `CLAUDE.md`:
```markdown
# File Management Agent — Claude Code Rules

## Architecture
- One file = one concern. Max ~150 lines per file.
- All modules communicate via SQLite queue (data/queue.db). No direct cross-module imports except in agent.py.
- Settings injected via constructor from src/config.py. Never use os.environ directly in business logic.
- Use loguru logger: `from loguru import logger`. Never use print() in src/.
- Setup logging via `from src.log_setup import setup_logging` (NOT `src.logging` — avoids stdlib shadow).

## Running
- Package manager: uv. Always `uv run pytest`, `uv run python agent.py`, etc.
- Run tests: `uv run pytest tests/ -x -v`
- Type check: `uv run mypy src/ agent.py`
- Lint: `uv run ruff check src/ agent.py`

## Quality gates (must pass before committing)
1. `uv run pytest tests/ -x` — all pass
2. `uv run mypy src/ agent.py --ignore-missing-imports` — no errors
3. `uv run ruff check src/ agent.py` — no errors

## Config files
- config/products.yaml — product list. Edit to add products/SKUs/aliases.
- config/rules.yaml — classification rules. Edit to add extensions/keywords.
- .env — secrets + paths. Never commit. See .env.example.

## Paths
- All paths from Settings (src/config.py), not hardcoded.
- Dropbox product line: AGENT_PRODUCT_LINE_PATH env var.
- Downloads inbox: AGENT_DOWNLOADS_PATH env var.
```

- [ ] **Step 7: Write `AGENTS.md`**

Create `AGENTS.md`:
```markdown
# Agents Memory — File Management Agent

Updated by Ralph iterations. Records confirmed patterns and gotchas.

## Confirmed patterns
(filled by Ralph as implementation proceeds)

## Gotchas
(filled by Ralph as implementation proceeds)
```

- [ ] **Step 8: Commit bootstrap**

```bash
git add pyproject.toml uv.lock .env.example .gitignore CLAUDE.md AGENTS.md src/ config/ data/.gitkeep staging/.gitkeep logs/ reports/ tests/
git commit -m "chore: bootstrap uv project + skeleton directories"
```

---

### Task 2: Settings + Logging

**Files:**
- Create: `src/config.py`
- Create: `src/logging.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: Write failing test**

Create `tests/test_config.py`:
```python
import os
import pytest
from src.config import Settings

def test_settings_loads_from_env(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENT_DOWNLOADS_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_PRODUCT_LINE_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_DB_PATH", str(tmp_path / "queue.db"))
    monkeypatch.setenv("AGENT_LOG_PATH", str(tmp_path / "moves.jsonl"))
    monkeypatch.setenv("AGENT_STAGING_PATH", str(tmp_path / "staging"))
    monkeypatch.setenv("AGENT_GMAIL_CREDENTIALS_PATH", "config/gmail_credentials.json")
    monkeypatch.setenv("AGENT_GMAIL_TOKEN_PATH", "config/gmail_token.json")

    s = Settings()
    assert str(tmp_path) in s.downloads_path
    assert s.dry_run is False

def test_settings_dry_run_flag(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENT_DOWNLOADS_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_PRODUCT_LINE_PATH", str(tmp_path))
    monkeypatch.setenv("AGENT_DB_PATH", str(tmp_path / "queue.db"))
    monkeypatch.setenv("AGENT_LOG_PATH", str(tmp_path / "moves.jsonl"))
    monkeypatch.setenv("AGENT_STAGING_PATH", str(tmp_path / "staging"))
    monkeypatch.setenv("AGENT_GMAIL_CREDENTIALS_PATH", "config/gmail_credentials.json")
    monkeypatch.setenv("AGENT_GMAIL_TOKEN_PATH", "config/gmail_token.json")
    monkeypatch.setenv("AGENT_DRY_RUN", "true")

    s = Settings()
    assert s.dry_run is True
```

- [ ] **Step 2: Run test — verify it fails**

```bash
uv run pytest tests/test_config.py -v
```

Expected: `ImportError` — `src.config` doesn't exist yet.

- [ ] **Step 3: Write `src/config.py`**

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="AGENT_",
        env_file_encoding="utf-8",
    )

    downloads_path: str
    product_line_path: str
    staging_path: str = "staging"
    db_path: str = "data/queue.db"
    log_path: str = "logs/moves.jsonl"
    gmail_credentials_path: str = "config/gmail_credentials.json"
    gmail_token_path: str = "config/gmail_token.json"
    gmail_poll_days: int = 7
    dry_run: bool = False
```

- [ ] **Step 4: Write `src/log_setup.py`**

Note: Named `log_setup.py` (not `logging.py`) to avoid shadowing Python's stdlib `logging` module. All imports in the project use `from src.log_setup import setup_logging`.

```python
import sys
from pathlib import Path
from loguru import logger


def setup_logging(log_dir: str = "logs") -> None:
    """Configure loguru: JSON file sink + colored terminal sink."""
    Path(log_dir).mkdir(parents=True, exist_ok=True)

    logger.remove()  # Remove default handler

    # Terminal: human-readable, colored
    logger.add(
        sys.stderr,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
        level="INFO",
        colorize=True,
    )

    # File: JSON, rotated, retained 30 days
    logger.add(
        Path(log_dir) / "agent.log",
        rotation="10 MB",
        retention="30 days",
        serialize=True,
        level="DEBUG",
    )
```

- [ ] **Step 5: Run tests — verify pass**

```bash
uv run pytest tests/test_config.py -v
```

Expected: 2 passed.

- [ ] **Step 6: Commit**

```bash
git add src/config.py src/log_setup.py tests/test_config.py
git commit -m "feat: add Settings (pydantic-settings) and loguru setup"
```

---

### Task 3: Config YAML files

**Files:**
- Create: `config/products.yaml`
- Create: `config/rules.yaml`

- [ ] **Step 1: Write `config/products.yaml`**

```yaml
# Product list for the file-management-agent classifier.
# expected_structure: standard | collection | minimal
# type: product | collection | accessory | archive

products:
  - name: Apex
    sku_pattern: "APX"
    aliases: [apex, APEX]
    status: active
    type: product
    expected_structure: standard

  - name: Swell
    sku_pattern: "SWL"
    aliases: [swell, SWELL]
    status: active
    type: product
    expected_structure: standard

  - name: Edge Band
    sku_pattern: "EDB"
    aliases: [edge band, edgeband, edge-band]
    status: active
    type: product
    expected_structure: standard

  - name: Cling
    sku_pattern: "CLG"
    aliases: [cling, CLING]
    status: active
    type: product
    expected_structure: standard

  - name: Cling 2
    sku_pattern: "CLG2"
    aliases: [cling 2, cling2, cling-2]
    status: active
    type: product
    expected_structure: standard

  - name: Plus hub
    sku_pattern: "PLHB"
    aliases: [plus hub, plushub, plus-hub]
    status: active
    type: product
    expected_structure: standard

  - name: Rise Freedom
    sku_pattern: "RSF"
    aliases: [rise freedom, risefreedom, rise-freedom]
    status: active
    type: product
    expected_structure: standard

  - name: Rise V Bracket
    sku_pattern: "RSVB"
    aliases: [rise v bracket, rise v, risevbracket]
    status: active
    type: product
    expected_structure: minimal

  - name: Tabit
    sku_pattern: "TAB"
    aliases: [tabit, TABIT]
    status: active
    type: product
    expected_structure: standard

  - name: Mac mini
    sku_pattern: "MMNI"
    aliases: [mac mini, macmini, mac-mini]
    status: active
    type: product
    expected_structure: minimal

  - name: Mac studio
    sku_pattern: "MSTU"
    aliases: [mac studio, macstudio, mac-studio]
    status: active
    type: product
    expected_structure: minimal

  - name: POWER MOVE
    sku_pattern: "PWM"
    aliases: [power move, powermove, power-move, POWER MOVE]
    status: active
    type: product
    expected_structure: minimal

  - name: 10 port 200 watt
    sku_pattern: "10P"
    aliases: [10 port, 10port, 200 watt, 200w]
    status: active
    type: product
    expected_structure: standard

  - name: Charge station LVSUN
    sku_pattern: "LVCS"
    aliases: [charge station, lvsun, charge station lvsun]
    status: active
    type: product
    expected_structure: standard

  - name: Locks
    sku_pattern: "LCK"
    aliases: [lock, locks, LOCKS]
    status: active
    type: accessory
    expected_structure: minimal

  - name: Verifone
    sku_pattern: "VRF"
    aliases: [verifone, VERIFONE]
    status: active
    type: collection
    expected_structure: collection

  - name: Universal EMV bracket
    sku_pattern: "UEMV"
    aliases: [universal emv, emv bracket, universal emv bracket]
    status: active
    type: product
    expected_structure: minimal

  - name: Table Stand IPAD Mini
    sku_pattern: "TSIM"
    aliases: [table stand ipad mini, ipad mini stand, idynamo]
    status: active
    type: product
    expected_structure: minimal

  - name: Accessories
    sku_pattern: ""
    aliases: [accessories, accessory]
    status: active
    type: collection
    expected_structure: collection

  - name: Stands
    sku_pattern: ""
    aliases: [stands, stand]
    status: active
    type: collection
    expected_structure: collection

  - name: MADA
    sku_pattern: "MDA"
    aliases: [mada, MADA, mda]
    status: archive
    type: archive
    expected_structure: minimal

  - name: Customized
    sku_pattern: ""
    aliases: [customized, custom, customized for companies]
    status: active
    type: collection
    expected_structure: collection

# Standard template: folders every 'standard' product must have
standard_template:
  - Production/Box info
  - Production/Specs
  - Renderings/01-renders
  - Renderings/Grafics for renders
  - Renderings/Key Files
  - solid/_CAD dev
  - solid/_Electronics
  - solid/_Support Models
  - _Assets/Brief _PRD
  - _Assets/Mail
  - _Assets/Research
  - _Assets/Tech info
  - _Docs/BOM
  - _Docs/pricing for vendor
  - _Docs/Quotes
  - _Pics n Movies/01
  - _Press/Instructions
  - _Press/logo + graphics
  - _Press/presentations
  - _Press/product page

# Minimal template: core folders only
minimal_template:
  - _Docs/Quotes
  - _Assets/Brief _PRD

# Collection type: no structural requirements
collection_template: []
```

- [ ] **Step 2: Write `config/rules.yaml`**

```yaml
# File classification rules for the classifier.
# Extensions mapped to default subfolders within a product folder.
# Keywords in filename mapped to subfolder overrides.

extension_rules:
  # CAD files
  - extensions: [.sldprt, .sldasm, .step, .x_t, .3mf, .igs, .iges, .stl]
    subfolder: "solid/_CAD dev"
    confidence: HIGH

  # Keyshot render project files
  - extensions: [.bip]
    subfolder: "Renderings/Key Files"
    confidence: HIGH

  # Images — default to renders; keyword overrides to Pics
  - extensions: [.png, .jpg, .jpeg, .tiff, .tif, .webp]
    subfolder: "Renderings/01-renders"
    confidence: MEDIUM

  # Spreadsheets
  - extensions: [.xlsx, .xls, .csv]
    subfolder: "_Docs"
    confidence: MEDIUM

  # Presentations
  - extensions: [.pptx, .ppt, .key]
    subfolder: "_Press/presentations"
    confidence: HIGH

  # Videos
  - extensions: [.mp4, .mov, .avi, .mkv]
    subfolder: "_Pics n Movies/01"
    confidence: HIGH

  # Zip / archives — cannot classify further without extracting
  - extensions: [.zip, .rar, .7z, .tar, .gz]
    subfolder: "_Docs"
    confidence: LOW

# Keyword rules: applied to PDF filenames (and others) to narrow subfolder
# Applied after extension_rules. Higher priority wins.
keyword_rules:
  - keywords: [quote, quotation, pricing, price list, offerta]
    subfolder: "_Docs/Quotes"
    confidence: HIGH

  - keywords: [brief, prd, spec, specification, requirements]
    subfolder: "_Assets/Brief _PRD"
    confidence: HIGH

  - keywords: [instruction, manual, user guide, assembly, install]
    subfolder: "_Press/Instructions"
    confidence: HIGH

  - keywords: [bom, bill of materials, bill-of-materials]
    subfolder: "_Docs/BOM"
    confidence: HIGH

  - keywords: [render, rendering, visualization, visual]
    subfolder: "Renderings/01-renders"
    confidence: HIGH

  - keywords: [photo, pic, picture, photo shoot, photoshoot]
    subfolder: "_Pics n Movies/01"
    confidence: HIGH

  - keywords: [presentation, deck, pitch, catalog]
    subfolder: "_Press/presentations"
    confidence: HIGH

  - keywords: [logo, brand, graphic, artwork]
    subfolder: "_Press/logo + graphics"
    confidence: HIGH

# Confidence levels: HIGH = exact match, MEDIUM = probable, LOW = guessed
# LOW items always require manual review regardless of batch-approve mode.
confidence_levels:
  HIGH: "Exact rule match — safe to auto-approve in batch"
  MEDIUM: "Probable match — review recommended"
  LOW: "Ambiguous — always requires manual review"

# Files to ignore in watcher (never enqueue)
ignore_patterns:
  - "*.tmp"
  - "*.crdownload"
  - "*.part"
  - "desktop.ini"
  - "Thumbs.db"
  - ".DS_Store"
  - "~$*"
```

- [ ] **Step 3: Validate YAML files**

```bash
uv run python -c "import yaml; yaml.safe_load(open('config/products.yaml')); print('products.yaml OK')"
uv run python -c "import yaml; yaml.safe_load(open('config/rules.yaml')); print('rules.yaml OK')"
```

Expected: both print OK with no exceptions.

- [ ] **Step 4: Commit config files**

```bash
git add config/products.yaml config/rules.yaml
git commit -m "feat: add products.yaml and rules.yaml classification config"
```

---

## Chunk 2: Queue + Classifier

### Task 4: SQLite Queue

**Files:**
- Create: `src/queue/schema.py`
- Create: `src/queue/manager.py`
- Create: `tests/test_queue.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_queue.py`:
```python
import pytest
from pathlib import Path
from src.queue.schema import init_db
from src.queue.manager import QueueManager


@pytest.fixture
def db_path(tmp_path):
    path = str(tmp_path / "test_queue.db")
    init_db(path)
    return path


def test_enqueue_and_count(db_path):
    q = QueueManager(db_path)
    q.enqueue(
        source_path="/downloads/apex_render.png",
        dest_path="/dropbox/Apex/Renderings/01-renders/apex_render.png",
        product="Apex",
        subfolder="Renderings/01-renders",
        confidence="HIGH",
        source_rule="extension:.png",
    )
    assert q.count_pending() == 1


def test_claim_next(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/file.pdf", "/dst/file.pdf", "Apex", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    assert item is not None
    assert item["status"] == "processing"
    assert item["product"] == "Apex"


def test_claim_next_empty(db_path):
    q = QueueManager(db_path)
    assert q.claim_next() is None


def test_mark_executed(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/a.pdf", "/dst/a.pdf", "Swell", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    q.mark_executed(item["id"])
    assert q.count_pending() == 0


def test_mark_failed(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/b.pdf", "/dst/b.pdf", "Swell", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    q.mark_failed(item["id"], "File locked")
    pending = q.list_pending(limit=10)
    assert len(pending) == 0


def test_list_pending_limit(db_path):
    q = QueueManager(db_path)
    for i in range(5):
        q.enqueue(f"/src/{i}.pdf", f"/dst/{i}.pdf", "Apex", "_Docs", "MEDIUM", "ext:.pdf")
    assert len(q.list_pending(limit=3)) == 3
    assert len(q.list_pending(limit=10)) == 5


def test_mark_approved(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/c.pdf", "/dst/c.pdf", "Apex", "_Docs/Quotes", "HIGH", "keyword:quote")
    item = q.claim_next()
    q.mark_approved(item["id"])
    approved = q.list_approved()
    assert len(approved) == 1
    assert approved[0]["status"] == "approved"


def test_mark_skipped(db_path):
    q = QueueManager(db_path)
    q.enqueue("/src/d.pdf", "/dst/d.pdf", "Swell", "_Docs", "LOW", "no_product_match")
    item = q.list_pending(limit=1)[0]
    q.mark_skipped(item["id"])
    assert q.count_pending() == 0
```

- [ ] **Step 2: Run — verify fails**

```bash
uv run pytest tests/test_queue.py -v
```

Expected: `ImportError`.

- [ ] **Step 3: Write `src/queue/schema.py`**

```python
import sqlite3
from pathlib import Path
import sqlite_utils


DDL = """
CREATE TABLE IF NOT EXISTS pending_moves (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    source_path TEXT    NOT NULL,
    dest_path   TEXT    NOT NULL,
    product     TEXT    NOT NULL,
    subfolder   TEXT    NOT NULL,
    confidence  TEXT    NOT NULL,  -- HIGH | MEDIUM | LOW
    source_rule TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'pending',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    attempts    INTEGER NOT NULL DEFAULT 0,
    error       TEXT
);

CREATE INDEX IF NOT EXISTS idx_status_created
    ON pending_moves(status, created_at);
"""


def init_db(db_path: str) -> None:
    """Initialize database with WAL mode and create schema."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(DDL)
    conn.commit()
    conn.close()
```

- [ ] **Step 4: Write `src/queue/manager.py`**

```python
import sqlite3
from typing import Optional
from src.queue.schema import init_db


class QueueManager:
    """SQLite-backed pending moves queue. Thread-safe via BEGIN IMMEDIATE."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        init_db(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def enqueue(
        self,
        source_path: str,
        dest_path: str,
        product: str,
        subfolder: str,
        confidence: str,
        source_rule: str,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """INSERT INTO pending_moves
                   (source_path, dest_path, product, subfolder, confidence, source_rule)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (source_path, dest_path, product, subfolder, confidence, source_rule),
            )
            return cur.lastrowid  # type: ignore[return-value]

    def count_pending(self) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM pending_moves WHERE status='pending'"
            ).fetchone()
            return row[0]

    def list_pending(self, limit: int = 50) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT * FROM pending_moves WHERE status='pending'
                   ORDER BY created_at LIMIT ?""",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]

    def claim_next(self) -> Optional[dict]:
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM pending_moves WHERE status='pending' ORDER BY created_at LIMIT 1"
            ).fetchone()
            if row is None:
                conn.rollback()
                return None
            conn.execute(
                """UPDATE pending_moves
                   SET status='processing', attempts=attempts+1, updated_at=datetime('now')
                   WHERE id=?""",
                (row["id"],),
            )
            conn.commit()
            return dict(row)
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def mark_approved(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE pending_moves SET status='approved', updated_at=datetime('now') WHERE id=?",
                (item_id,),
            )

    def mark_skipped(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE pending_moves SET status='skipped', updated_at=datetime('now') WHERE id=?",
                (item_id,),
            )

    def mark_executed(self, item_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE pending_moves SET status='executed', updated_at=datetime('now') WHERE id=?",
                (item_id,),
            )

    def mark_failed(self, item_id: int, error: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """UPDATE pending_moves
                   SET status='failed', error=?, updated_at=datetime('now') WHERE id=?""",
                (error, item_id),
            )

    def list_approved(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM pending_moves WHERE status='approved' ORDER BY created_at"
            ).fetchall()
            return [dict(r) for r in rows]
```

- [ ] **Step 5: Run tests — verify pass**

```bash
uv run pytest tests/test_queue.py -v
```

Expected: 8 passed.

- [ ] **Step 6: Commit**

```bash
git add src/queue/ tests/test_queue.py
git commit -m "feat: SQLite queue with WAL mode and claim pattern"
```

---

### Task 5: Classifier

**Files:**
- Create: `src/classifier/base.py`
- Create: `src/classifier/matcher.py`
- Create: `tests/test_classifier.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_classifier.py`:
```python
import pytest
from pathlib import Path
from src.classifier.matcher import Matcher
from src.classifier.base import ClassificationResult


@pytest.fixture
def matcher():
    # Paths resolved from repo root — always run pytest with `uv run pytest` from repo root
    repo_root = Path(__file__).parents[1]
    return Matcher(
        products_path=str(repo_root / "config" / "products.yaml"),
        rules_path=str(repo_root / "config" / "rules.yaml"),
    )


def test_cad_file_classified_correctly(matcher):
    result = matcher.classify("/downloads/apex_bracket_v3.sldprt")
    assert result.product == "Apex"
    assert result.subfolder == "solid/_CAD dev"
    assert result.confidence == "HIGH"


def test_quote_pdf_classified(matcher):
    result = matcher.classify("/downloads/2026-03-15_Hiba_APEX_quote.pdf")
    assert result.product == "Apex"
    assert result.subfolder == "_Docs/Quotes"
    assert result.confidence == "HIGH"


def test_render_image_classified(matcher):
    result = matcher.classify("/downloads/swell_render_final.png")
    assert result.product == "Swell"
    assert result.subfolder == "Renderings/01-renders"


def test_no_product_match_returns_unmatched(matcher):
    result = matcher.classify("/downloads/random_unknown_file.pdf")
    assert result.product is None
    assert result.confidence == "LOW"


def test_ambiguous_multiple_products_is_low_confidence(matcher):
    # A file that matches multiple products
    result = matcher.classify("/downloads/cling_cling2_comparison.pdf")
    assert result.confidence == "LOW"


def test_ignored_file_returns_none(matcher):
    result = matcher.classify("/downloads/document.tmp")
    assert result is None


def test_excel_file_to_docs(matcher):
    result = matcher.classify("/downloads/apex_bom_final.xlsx")
    assert result.product == "Apex"
    assert result.subfolder == "_Docs"


def test_bom_pdf_keyword_overrides_extension(matcher):
    # Keyword 'bom' must take priority over bare .pdf extension rule → _Docs/BOM
    result = matcher.classify("/downloads/apex_bom_v2.pdf")
    assert result.product == "Apex"
    assert result.subfolder == "_Docs/BOM"
    assert result.confidence == "HIGH"


def test_dest_path_always_none(matcher):
    # dest_path is intentionally None from classifier — resolved by executor using product_line_path
    result = matcher.classify("/downloads/apex_render_v3.png")
    assert result is not None
    assert result.dest_path is None
```

- [ ] **Step 2: Run — verify fails**

```bash
uv run pytest tests/test_classifier.py -v
```

Expected: `ImportError`.

- [ ] **Step 3: Write `src/classifier/base.py`**

```python
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ClassificationResult:
    """Result of classifying a single file."""
    source_path: str
    product: Optional[str]          # None = no match found
    subfolder: Optional[str]        # Destination subfolder within product folder
    dest_path: Optional[str]        # Full absolute destination path
    confidence: str                 # HIGH | MEDIUM | LOW
    source_rule: str                # Which rule fired (for logging)
    candidates: list[str] = field(default_factory=list)  # Top candidates when LOW
```

- [ ] **Step 4: Write `src/classifier/matcher.py`**

```python
import re
from pathlib import Path
from typing import Optional
import yaml
from loguru import logger
from src.classifier.base import ClassificationResult


class Matcher:
    """
    Two-stage classifier:
      1. Product match: filename against product names/aliases/SKUs
      2. Subfolder match: extension rules then keyword override
    Returns None for ignored files (temp files, system files).
    Returns LOW confidence for no-product or multi-product matches.
    """

    def __init__(self, products_path: str, rules_path: str) -> None:
        self._products = self._load_yaml(products_path)
        self._rules = self._load_yaml(rules_path)
        self._ignore_patterns = [
            re.compile(p.replace("*", ".*").replace(".", r"\."), re.IGNORECASE)
            for p in self._rules.get("ignore_patterns", [])
        ]

    @staticmethod
    def _load_yaml(path: str) -> dict:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    def classify(self, filepath: str) -> Optional[ClassificationResult]:
        name = Path(filepath).name
        stem = Path(filepath).stem.lower()
        ext = Path(filepath).suffix.lower()

        # Stage 0: ignore check
        if self._should_ignore(name):
            return None

        # Stage 1: product match
        matched_products = self._match_products(stem)

        if len(matched_products) == 0:
            return ClassificationResult(
                source_path=filepath,
                product=None,
                subfolder=None,
                dest_path=None,
                confidence="LOW",
                source_rule="no_product_match",
                candidates=self._top_candidates(stem),
            )

        if len(matched_products) > 1:
            return ClassificationResult(
                source_path=filepath,
                product=None,
                subfolder=None,
                dest_path=None,
                confidence="LOW",
                source_rule="ambiguous_multi_product",
                candidates=[p["name"] for p in matched_products[:3]],
            )

        product = matched_products[0]

        # Stage 2: subfolder match
        subfolder, confidence, rule = self._match_subfolder(stem, ext)

        if subfolder is None:
            return ClassificationResult(
                source_path=filepath,
                product=product["name"],
                subfolder=None,
                dest_path=None,
                confidence="LOW",
                source_rule="no_subfolder_rule",
            )

        return ClassificationResult(
            source_path=filepath,
            product=product["name"],
            subfolder=subfolder,
            dest_path=None,  # Resolved by executor using product_line_path
            confidence=confidence,
            source_rule=rule,
        )

    def _should_ignore(self, filename: str) -> bool:
        return any(p.match(filename) for p in self._ignore_patterns)

    def _match_products(self, stem: str) -> list[dict]:
        matched = []
        for product in self._products["products"]:
            aliases = [a.lower() for a in product.get("aliases", [])]
            sku = product.get("sku_pattern", "").lower()
            if any(alias in stem for alias in aliases if alias):
                matched.append(product)
            elif sku and sku in stem:
                if product not in matched:
                    matched.append(product)
        return matched

    def _top_candidates(self, stem: str) -> list[str]:
        """Return product names with partial word overlap for LOW confidence hints."""
        scores: list[tuple[int, str]] = []
        words = set(re.findall(r"\w+", stem))
        for product in self._products["products"]:
            aliases = [a.lower() for a in product.get("aliases", [])]
            alias_words = set(w for a in aliases for w in re.findall(r"\w+", a))
            overlap = len(words & alias_words)
            if overlap > 0:
                scores.append((overlap, product["name"]))
        scores.sort(reverse=True)
        return [name for _, name in scores[:3]]

    def _match_subfolder(self, stem: str, ext: str) -> tuple[Optional[str], str, str]:
        """Returns (subfolder, confidence, rule_name). Keyword rules override extension rules."""
        ext_subfolder: Optional[str] = None
        ext_confidence = "LOW"
        ext_rule = "no_rule"

        for rule in self._rules.get("extension_rules", []):
            if ext in rule["extensions"]:
                ext_subfolder = rule["subfolder"]
                ext_confidence = rule["confidence"]
                ext_rule = f"ext:{ext}"
                break

        # Check keyword overrides — higher priority for PDFs and named files
        for rule in self._rules.get("keyword_rules", []):
            for kw in rule["keywords"]:
                if kw.lower().replace(" ", "_") in stem.replace(" ", "_") or kw.lower() in stem:
                    return rule["subfolder"], rule["confidence"], f"keyword:{kw}"

        return ext_subfolder, ext_confidence, ext_rule
```

- [ ] **Step 5: Run tests — verify pass**

```bash
uv run pytest tests/test_classifier.py -v
```

Expected: 10 passed.

- [ ] **Step 6: Commit**

```bash
git add src/classifier/ tests/test_classifier.py
git commit -m "feat: two-stage file classifier (product match + subfolder rules)"
```

---

## Chunk 3: Watcher + Executor + Review CLI

### Task 6: Move Executor

**Files:**
- Create: `src/executor/mover.py`
- Create: `tests/test_executor.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_executor.py`:
```python
import json
import pytest
from pathlib import Path
from src.executor.mover import Mover


@pytest.fixture
def tmp_env(tmp_path):
    src_file = tmp_path / "apex_render.png"
    src_file.write_text("fake image content")
    product_line = tmp_path / "product_line"
    log_file = tmp_path / "moves.jsonl"
    return {
        "src_file": src_file,
        "product_line": product_line,
        "log_file": log_file,
        "tmp_path": tmp_path,
    }


def test_move_creates_destination_dir(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    dest = mover.move(
        source_path=str(tmp_env["src_file"]),
        product="Apex",
        subfolder="Renderings/01-renders",
    )
    assert Path(dest).exists()
    expected_dir = tmp_env["product_line"] / "Apex" / "Renderings" / "01-renders"
    assert expected_dir.exists()


def test_move_writes_log_entry(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    mover.move(str(tmp_env["src_file"]), "Apex", "Renderings/01-renders")
    log_lines = tmp_env["log_file"].read_text().strip().splitlines()
    assert len(log_lines) == 1
    entry = json.loads(log_lines[0])
    assert entry["product"] == "Apex"
    assert entry["status"] == "executed"


def test_dry_run_does_not_move(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=True,
    )
    mover.move(str(tmp_env["src_file"]), "Apex", "Renderings/01-renders")
    assert tmp_env["src_file"].exists()  # Not moved
    assert not tmp_env["log_file"].exists()  # Not logged


def test_move_locked_file_logs_failure(tmp_env, monkeypatch):
    import shutil
    def fail_move(src, dst):
        raise PermissionError("File locked")
    monkeypatch.setattr(shutil, "move", fail_move)
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    result = mover.move(str(tmp_env["src_file"]), "Apex", "Renderings/01-renders")
    assert result is None
    entry = json.loads(tmp_env["log_file"].read_text().strip())
    assert entry["status"] == "failed"
```

- [ ] **Step 2: Run — verify fails**

```bash
uv run pytest tests/test_executor.py -v
```

Expected: `ImportError`.

- [ ] **Step 3: Write `src/executor/mover.py`**

```python
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from loguru import logger


class Mover:
    """
    Moves a file from source to the correct product subfolder.
    Writes a JSONL log entry for every attempted move.
    Never raises — failed moves are logged and return None.
    """

    def __init__(self, product_line_path: str, log_path: str, dry_run: bool = False) -> None:
        self.product_line = Path(product_line_path)
        self.log_path = Path(log_path)
        self.dry_run = dry_run

    def move(self, source_path: str, product: str, subfolder: str) -> Optional[str]:
        """
        Move source_path into product_line/product/subfolder/.
        Returns destination path on success, None on failure.
        """
        src = Path(source_path)
        dest_dir = self.product_line / product / Path(subfolder)
        dest = dest_dir / src.name

        if self.dry_run:
            logger.info(f"[DRY RUN] Would move: {src.name} → {product}/{subfolder}/")
            return str(dest)

        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            self._log(source_path, str(dest), product, subfolder, "executed")
            logger.info(f"Moved: {src.name} → {product}/{subfolder}/")
            return str(dest)
        except Exception as exc:
            logger.error(f"Failed to move {src.name}: {exc}")
            self._log(source_path, str(dest), product, subfolder, "failed", str(exc))
            return None

    def _log(
        self,
        source: str,
        dest: str,
        product: str,
        subfolder: str,
        status: str,
        error: str = "",
    ) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "dest": dest,
            "product": product,
            "subfolder": subfolder,
            "status": status,
            "error": error,
        }
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
```

- [ ] **Step 4: Run tests — verify pass**

```bash
uv run pytest tests/test_executor.py -v
```

Expected: 4 passed.

- [ ] **Step 5: Commit**

```bash
git add src/executor/mover.py tests/test_executor.py
git commit -m "feat: Mover — shutil.move with JSONL log and dry-run support"
```

---

### Task 7: Batch Review CLI

**Files:**
- Create: `src/executor/reviewer.py`

*(No unit tests — this is an interactive terminal UI. Manual testing via agent.py review.)*

- [ ] **Step 1: Write `src/executor/reviewer.py`**

```python
from pathlib import Path
from typing import Optional
from loguru import logger
from src.queue.manager import QueueManager
from src.executor.mover import Mover

# ANSI color codes (works on Windows 10+ with ENABLE_VIRTUAL_TERMINAL_PROCESSING)
_GREEN = "\033[32m"
_YELLOW = "\033[33m"
_RED = "\033[31m"
_CYAN = "\033[36m"
_RESET = "\033[0m"
_BOLD = "\033[1m"

_CONFIDENCE_COLOR = {"HIGH": _GREEN, "MEDIUM": _YELLOW, "LOW": _RED}

_HELP = """
Commands:
  a         approve all pending (LOW confidence items shown but skipped)
  a<N>      approve next N items (e.g. a10)
  s<N>      skip next N items (e.g. s3)
  s         skip current item
  q         quit
  ?         show this help
"""


class ReviewSession:
    """
    Interactive terminal batch-approve UI.
    HIGH/MEDIUM items are batch-approvable.
    LOW confidence items always shown for individual decision.
    """

    def __init__(self, queue: QueueManager, mover: Mover) -> None:
        self.queue = queue
        self.mover = mover

    def run(self) -> None:
        pending = self.queue.list_pending(limit=200)
        if not pending:
            print("No pending moves.")
            return

        print(f"\n{_BOLD}Pending moves ({len(pending)} items){_RESET}\n")
        self._print_list(pending)
        print(f"\n{_BOLD}Commands:{_RESET} a=approve all  a<N>=approve next N  s<N>=skip N  q=quit  ?=help\n")

        idx = 0
        while idx < len(pending):
            item = pending[idx]
            try:
                cmd = input(f"{_CYAN}[{idx+1}/{len(pending)}]{_RESET} > ").strip().lower()
            except (KeyboardInterrupt, EOFError):
                print("\nAborted.")
                return

            if cmd == "q":
                print("Quit.")
                return
            elif cmd == "?":
                print(_HELP)
            elif cmd == "a":
                self._approve_range(pending, idx, len(pending))
                break
            elif cmd.startswith("a") and cmd[1:].isdigit():
                n = int(cmd[1:])
                idx = self._approve_range(pending, idx, idx + n)
            elif cmd == "s":
                self.queue.mark_skipped(item["id"])
                idx += 1
            elif cmd.startswith("s") and cmd[1:].isdigit():
                n = int(cmd[1:])
                for i in range(idx, min(idx + n, len(pending))):
                    self.queue.mark_skipped(pending[i]["id"])
                idx += n
            else:
                print("  Unknown command. Type ? for help.")

        # Execute all approved items
        self._execute_approved()

    def _approve_range(self, items: list[dict], start: int, end: int) -> int:
        approved = skipped_low = 0
        for i in range(start, min(end, len(items))):
            item = items[i]
            if item["confidence"] == "LOW":
                print(f"  {_RED}[SKIP LOW]{_RESET} {Path(item['source_path']).name} — needs manual review")
                skipped_low += 1
            else:
                self.queue.mark_approved(item["id"])
                approved += 1
        print(f"  Approved {approved} items. Skipped {skipped_low} LOW confidence items.")
        return min(end, len(items))

    def _execute_approved(self) -> None:
        approved = self.queue.list_approved()
        if not approved:
            return
        print(f"\nExecuting {len(approved)} moves...")
        ok = failed = 0
        for item in approved:
            result = self.mover.move(
                source_path=item["source_path"],
                product=item["product"],
                subfolder=item["subfolder"],
            )
            if result:
                self.queue.mark_executed(item["id"])
                ok += 1
            else:
                self.queue.mark_failed(item["id"], "mover returned None")
                failed += 1
        print(f"  Done. {_GREEN}{ok} moved{_RESET}, {_RED}{failed} failed{_RESET}.")

    def _print_list(self, items: list[dict]) -> None:
        for i, item in enumerate(items, 1):
            color = _CONFIDENCE_COLOR.get(item["confidence"], _RESET)
            src_name = Path(item["source_path"]).name
            dest_rel = f"{item['product']}/{item['subfolder']}/" if item["product"] else "??? (needs manual review)"
            candidates = item.get("candidates", "")
            candidate_hint = f"  candidates: {candidates}" if item["confidence"] == "LOW" else ""
            print(f"[{i:3}]  {src_name:<45} → {dest_rel:<50} {color}({item['confidence']}){_RESET}{candidate_hint}")
```

- [ ] **Step 2: Commit**

```bash
git add src/executor/reviewer.py
git commit -m "feat: terminal batch-approve review session (a/a10/s/q commands)"
```

---

### Task 8: File Watcher

**Files:**
- Create: `src/watcher/handler.py`
- Create: `src/watcher/observer.py`

*(No unit tests for watcher — watchdog Observer requires live FS events. Integration tested manually.)*

- [ ] **Step 1: Write `src/watcher/handler.py`**

```python
import time
from pathlib import Path
from loguru import logger
from watchdog.events import FileSystemEventHandler, FileCreatedEvent
from src.classifier.matcher import Matcher
from src.queue.manager import QueueManager


class InboxHandler(FileSystemEventHandler):
    """
    Handles file creation events in the watched directory.
    Classifies each new file and enqueues it for review.
    Waits briefly for file write to complete before classifying.
    """

    def __init__(
        self,
        matcher: Matcher,
        queue: QueueManager,
        product_line_path: str,
    ) -> None:
        self.matcher = matcher
        self.queue = queue
        self.product_line_path = product_line_path

    # Extensions to ignore regardless of classifier rules — browser/OS temp files
    _IGNORE_EXTENSIONS = {".tmp", ".crdownload", ".part"}

    def on_created(self, event: FileCreatedEvent) -> None:  # type: ignore[override]
        if event.is_directory:
            return

        path = event.src_path

        # Fast-path ignore for known temp extensions — don't even wake the classifier
        if Path(path).suffix.lower() in self._IGNORE_EXTENSIONS:
            return

        # Brief wait — let the file finish writing before classifying
        time.sleep(0.5)

        result = self.matcher.classify(path)
        if result is None:
            return  # Ignored file type

        if result.product and result.subfolder:
            dest_dir = Path(self.product_line_path) / result.product / result.subfolder
            dest_path = str(dest_dir / Path(path).name)
            item_id = self.queue.enqueue(
                source_path=path,
                dest_path=dest_path,
                product=result.product,
                subfolder=result.subfolder,
                confidence=result.confidence,
                source_rule=result.source_rule,
            )
            logger.info(
                f"Queued [{result.confidence}]: {Path(path).name} → {result.product}/{result.subfolder}"
            )
        else:
            # LOW confidence — enqueue with empty dest for manual review
            item_id = self.queue.enqueue(
                source_path=path,
                dest_path="",
                product=result.candidates[0] if result.candidates else "unknown",
                subfolder="",
                confidence="LOW",
                source_rule=result.source_rule,
            )
            logger.warning(
                f"Queued [LOW]: {Path(path).name} — candidates: {result.candidates}"
            )
```

- [ ] **Step 2: Write `src/watcher/observer.py`**

```python
import time
from loguru import logger
from watchdog.observers import Observer
from src.watcher.handler import InboxHandler


def start_watcher(
    watch_path: str,
    handler: InboxHandler,
    poll_interval: float = 1.0,
) -> None:
    """
    Start a blocking watchdog Observer on watch_path.
    Runs until KeyboardInterrupt.
    Uses native ReadDirectoryChangesW on Windows (fast, not polling).
    """
    observer = Observer()
    observer.schedule(handler, watch_path, recursive=False)
    observer.start()
    logger.info(f"Watching: {watch_path}")
    logger.info("Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(poll_interval)
    except KeyboardInterrupt:
        logger.info("Stopping watcher...")
    finally:
        observer.stop()
        observer.join()
        logger.info("Watcher stopped.")
```

- [ ] **Step 3: Commit**

```bash
git add src/watcher/
git commit -m "feat: watchdog file watcher — classify on create, enqueue to queue"
```

---

## Chunk 4: Auditor + Gmail Sync + CLI Entrypoint

### Task 9: Auditor

**Files:**
- Create: `src/auditor/scanner.py`
- Create: `src/auditor/reporter.py`
- Create: `tests/test_auditor.py`

**Dependency note:** `scanner.py` reads `standard_template`, `minimal_template`, and `collection_template` keys from `config/products.yaml`. These are defined at the top level of that file (Task 3). If they are missing, `cfg.get("standard_template", [])` silently returns `[]` and all products appear compliant. Verify the keys exist before running the auditor.

- [ ] **Step 1: Write failing tests**

Create `tests/test_auditor.py`:
```python
import pytest
from pathlib import Path
from src.auditor.scanner import Scanner


@pytest.fixture
def product_line(tmp_path):
    """Build a minimal fixture product line with one compliant and one missing-folders product."""
    # Compliant product
    apex = tmp_path / "Apex"
    for folder in [
        "Production/Box info", "Production/Specs",
        "Renderings/01-renders", "Renderings/Grafics for renders", "Renderings/Key Files",
        "solid/_CAD dev", "solid/_Electronics", "solid/_Support Models",
        "_Assets/Brief _PRD", "_Assets/Mail", "_Assets/Research", "_Assets/Tech info",
        "_Docs/BOM", "_Docs/pricing for vendor", "_Docs/Quotes",
        "_Pics n Movies/01",
        "_Press/Instructions", "_Press/logo + graphics", "_Press/presentations", "_Press/product page",
    ]:
        (apex / folder).mkdir(parents=True, exist_ok=True)

    # Non-compliant product — only has 2 folders
    swell = tmp_path / "Swell"
    (swell / "_Docs/Quotes").mkdir(parents=True, exist_ok=True)

    return tmp_path


def test_scanner_finds_compliant_product(product_line):
    scanner = Scanner(
        product_line_path=str(product_line),
        products_config_path="config/products.yaml",
    )
    results = scanner.scan()
    apex_result = next(r for r in results if r["product"] == "Apex")
    assert apex_result["missing"] == []
    assert apex_result["compliant"] is True


def test_scanner_finds_missing_folders(product_line):
    scanner = Scanner(
        product_line_path=str(product_line),
        products_config_path="config/products.yaml",
    )
    results = scanner.scan()
    swell_result = next(r for r in results if r["product"] == "Swell")
    assert len(swell_result["missing"]) > 0
    assert swell_result["compliant"] is False


def test_scanner_skips_archive_products(product_line):
    scanner = Scanner(
        product_line_path=str(product_line),
        products_config_path="config/products.yaml",
    )
    results = scanner.scan()
    product_names = [r["product"] for r in results]
    assert "MADA" not in product_names
```

- [ ] **Step 2: Run — verify fails**

```bash
uv run pytest tests/test_auditor.py -v
```

Expected: `ImportError`.

- [ ] **Step 3: Write `src/auditor/scanner.py`**

```python
from pathlib import Path
import yaml
from loguru import logger


class Scanner:
    """
    Walks the product line directory and checks each active product
    against its expected folder structure from products.yaml.
    Returns a list of scan results — one per product.
    """

    def __init__(self, product_line_path: str, products_config_path: str) -> None:
        self.product_line = Path(product_line_path)
        with open(products_config_path, encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        self.products = cfg["products"]
        self.templates = {
            "standard": cfg.get("standard_template", []),
            "minimal": cfg.get("minimal_template", []),
            "collection": cfg.get("collection_template", []),
        }

    def scan(self) -> list[dict]:
        results = []
        for product in self.products:
            if product.get("status") == "archive":
                continue
            product_dir = self.product_line / product["name"]
            if not product_dir.exists():
                results.append({
                    "product": product["name"],
                    "status": product.get("status", "unknown"),
                    "folder_exists": False,
                    "compliant": False,
                    "missing": ["(folder does not exist)"],
                    "present": [],
                })
                continue

            expected_structure = product.get("expected_structure", "minimal")
            expected = self.templates.get(expected_structure, [])
            missing = []
            present = []

            for folder_path in expected:
                full = product_dir / Path(folder_path)
                if full.exists():
                    present.append(folder_path)
                else:
                    missing.append(folder_path)

            results.append({
                "product": product["name"],
                "status": product.get("status", "unknown"),
                "folder_exists": True,
                "compliant": len(missing) == 0,
                "missing": missing,
                "present": present,
            })

        return results
```

- [ ] **Step 4: Write `src/auditor/reporter.py`**

```python
from datetime import datetime
from pathlib import Path
from loguru import logger


def write_report(results: list[dict], output_dir: str = "reports") -> str:
    """
    Generate a markdown gap report from scanner results.
    Returns the path to the written report file.
    """
    today = datetime.now().strftime("%Y-%m-%d")
    out_path = Path(output_dir) / f"audit_{today}.md"
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    compliant = [r for r in results if r["compliant"]]
    non_compliant = [r for r in results if not r["compliant"] and r["folder_exists"]]
    missing_folder = [r for r in results if not r["folder_exists"]]

    lines = [
        f"# Folder Structure Audit — {today}",
        "",
        f"**Products scanned:** {len(results)}  ",
        f"**Compliant:** {len(compliant)}  ",
        f"**Gaps found:** {len(non_compliant)}  ",
        f"**Folder missing:** {len(missing_folder)}  ",
        "",
        "---",
        "",
        "## Compliance Summary",
        "",
        "| Product | Status | Compliant | Missing Folders |",
        "|---------|--------|-----------|-----------------|",
    ]

    for r in sorted(results, key=lambda x: x["product"]):
        status_icon = "✅" if r["compliant"] else ("❌" if r["folder_exists"] else "⚠️")
        missing_count = len(r["missing"])
        lines.append(
            f"| {r['product']} | {r['status']} | {status_icon} | {missing_count} |"
        )

    lines += ["", "---", "", "## Gap Details", ""]

    for r in non_compliant + missing_folder:
        lines += [
            f"### {r['product']}",
            "",
            f"**Missing folders:**",
        ]
        for m in r["missing"]:
            lines.append(f"- `{m}`")
        lines += [
            "",
            "**Suggested commands:**",
            "```bash",
        ]
        product_line_placeholder = "$PRODUCT_LINE_PATH"
        for m in r["missing"]:
            lines.append(f'mkdir -p "{product_line_placeholder}/{r["product"]}/{m}"')
        lines += ["```", ""]

    out_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info(f"Audit report written: {out_path}")
    return str(out_path)
```

- [ ] **Step 5: Run tests — verify pass**

```bash
uv run pytest tests/test_auditor.py -v
```

Expected: 3 passed.

- [ ] **Step 6: Commit**

```bash
git add src/auditor/ tests/test_auditor.py
git commit -m "feat: folder structure auditor with markdown gap report"
```

---

### Task 10: Gmail Sync

**Files:**
- Create: `src/gmail/auth.py`
- Create: `src/gmail/fetcher.py`

*(No unit tests — Gmail API requires OAuth credentials. Tested via `agent.py sync --source gmail --dry-run`.)*

- [ ] **Step 1: Write `src/gmail/auth.py`**

```python
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from loguru import logger

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def get_credentials(credentials_path: str, token_path: str) -> Credentials:
    """
    Load stored token or run interactive OAuth2 flow.
    Refreshes automatically when token expires.
    Requires credentials_path to be the downloaded OAuth2 client secret JSON
    from Google Cloud Console (gmail.readonly scope).
    """
    creds: Credentials | None = None
    token_file = Path(token_path)

    if token_file.exists():
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            logger.info("Refreshing Gmail OAuth token...")
            creds.refresh(Request())
        else:
            logger.info("Starting Gmail OAuth flow — browser will open...")
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)

        token_file.parent.mkdir(parents=True, exist_ok=True)
        token_file.write_text(creds.to_json(), encoding="utf-8")
        logger.info(f"Token saved to {token_path}")

    return creds
```

- [ ] **Step 2: Write `src/gmail/fetcher.py`**

```python
import base64
from pathlib import Path
from loguru import logger
from googleapiclient.discovery import build
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from google.auth.exceptions import TransportError
from src.gmail.auth import get_credentials
from src.classifier.matcher import Matcher
from src.queue.manager import QueueManager


class GmailFetcher:
    """
    Fetches Gmail messages with attachments, classifies them, and enqueues moves.
    Downloads attachments to staging_path. Only processes messages not yet seen
    (tracks processed message IDs in queue metadata).
    """

    def __init__(
        self,
        credentials_path: str,
        token_path: str,
        staging_path: str,
        matcher: Matcher,
        queue: QueueManager,
        product_line_path: str,
    ) -> None:
        creds = get_credentials(credentials_path, token_path)
        self.service = build("gmail", "v1", credentials=creds)
        self.staging = Path(staging_path)
        self.staging.mkdir(parents=True, exist_ok=True)
        self.matcher = matcher
        self.queue = queue
        self.product_line_path = product_line_path

    def fetch_and_enqueue(self, days: int = 7) -> int:
        """Fetch attachments from last `days` days. Returns count of items enqueued."""
        messages = self._search_messages(days)
        enqueued = 0
        for msg_id in messages:
            # Deduplication: skip messages already in queue (any status)
            if self._already_processed(msg_id):
                logger.debug(f"Skipping already-processed message: {msg_id}")
                continue
            try:
                enqueued += self._process_message(msg_id)
            except Exception as exc:
                # Never crash the batch — log and continue
                logger.warning(f"Failed to process Gmail message {msg_id}: {exc}")
        logger.info(f"Gmail sync complete. {enqueued} attachments enqueued.")
        return enqueued

    def _already_processed(self, msg_id: str) -> bool:
        """Check if any queue entry exists for this Gmail message ID."""
        import sqlite3
        conn = sqlite3.connect(self.queue.db_path)
        row = conn.execute(
            "SELECT id FROM pending_moves WHERE source_path LIKE ? LIMIT 1",
            (f"%{msg_id}_%",),
        ).fetchone()
        conn.close()
        return row is not None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=2, max=30),
        retry=retry_if_exception_type(TransportError),
    )
    def _search_messages(self, days: int) -> list[str]:
        query = f"has:attachment newer_than:{days}d"
        result = self.service.users().messages().list(
            userId="me", q=query, maxResults=100
        ).execute()
        return [m["id"] for m in result.get("messages", [])]

    def _process_message(self, msg_id: str) -> int:
        """Download all attachments from a single message. Returns count enqueued. Never raises."""
        try:
            msg = self.service.users().messages().get(
                userId="me", id=msg_id, format="full"
            ).execute()
        except Exception as exc:
            logger.warning(f"Could not fetch message {msg_id}: {exc}")
            return 0

        subject = self._get_header(msg, "Subject")
        enqueued = 0

        for part in msg.get("payload", {}).get("parts", []):
            filename = part.get("filename")
            body = part.get("body", {})
            attachment_id = body.get("attachmentId")

            if not filename or not attachment_id:
                continue

            try:
                data = self.service.users().messages().attachments().get(
                    userId="me", messageId=msg_id, id=attachment_id
                ).execute()
                raw = base64.urlsafe_b64decode(data["data"])
            except Exception as exc:
                logger.warning(f"Could not download attachment '{filename}' from {msg_id}: {exc}")
                continue

            # Save to staging — filename prefixed with msg_id for deduplication lookup
            safe_name = Path(filename).name  # Strip any path components
            staging_path = self.staging / f"{msg_id}_{safe_name}"
            staging_path.write_bytes(raw)

            # Classify using subject + filename together for richer keyword matching
            classify_hint = f"{subject}_{filename}"
            result = self.matcher.classify(str(staging_path.parent / classify_hint))

            if result is None:
                staging_path.unlink(missing_ok=True)
                continue

            if result.product and result.subfolder:
                dest_dir = Path(self.product_line_path) / result.product / result.subfolder
                dest_path = str(dest_dir / safe_name)
                self.queue.enqueue(
                    source_path=str(staging_path),
                    dest_path=dest_path,
                    product=result.product,
                    subfolder=result.subfolder,
                    confidence=result.confidence,
                    source_rule=f"gmail:{result.source_rule}",
                )
                enqueued += 1
                logger.info(f"Gmail queued [{result.confidence}]: {safe_name} → {result.product}/{result.subfolder}")
            else:
                self.queue.enqueue(
                    source_path=str(staging_path),
                    dest_path="",
                    product=result.candidates[0] if result.candidates else "unknown",
                    subfolder="",
                    confidence="LOW",
                    source_rule=f"gmail:{result.source_rule}",
                )
                enqueued += 1

        return enqueued

    @staticmethod
    def _get_header(msg: dict, name: str) -> str:
        headers = msg.get("payload", {}).get("headers", [])
        for h in headers:
            if h.get("name", "").lower() == name.lower():
                return h.get("value", "")
        return ""
```

- [ ] **Step 3: Commit**

```bash
git add src/gmail/
git commit -m "feat: Gmail OAuth fetcher — search, download attachments, enqueue"
```

---

### Task 11: CLI Entrypoint

**Files:**
- Create: `agent.py`

- [ ] **Step 1: Write `agent.py`**

```python
"""
File Management Agent — CLI entrypoint.

Commands:
  watch              Watch Downloads folder for new files; classify and enqueue.
  review             Interactive batch-approve session: approve/skip pending moves.
  audit              Scan product line folder structure; write gap report.
  sync               Fetch Gmail attachments and enqueue for review.
    --source gmail   (required)
    --days N         How many days back to search (default: 7)
  --dry-run          Show what would happen without moving anything.
"""

import argparse
import sys
from pathlib import Path

from loguru import logger

from src.config import Settings
from src.log_setup import setup_logging


def _build_deps(settings: Settings):
    """Lazily build all shared dependencies from settings."""
    from src.queue.manager import QueueManager
    from src.classifier.matcher import Matcher

    queue = QueueManager(settings.db_path)
    matcher = Matcher(
        products_path="config/products.yaml",
        rules_path="config/rules.yaml",
    )
    return queue, matcher


def cmd_watch(settings: Settings) -> None:
    from src.watcher.handler import InboxHandler
    from src.watcher.observer import start_watcher

    queue, matcher = _build_deps(settings)
    handler = InboxHandler(
        matcher=matcher,
        queue=queue,
        product_line_path=settings.product_line_path,
    )
    start_watcher(watch_path=settings.downloads_path, handler=handler)


def cmd_review(settings: Settings) -> None:
    from src.executor.mover import Mover
    from src.executor.reviewer import ReviewSession

    queue, _ = _build_deps(settings)
    mover = Mover(
        product_line_path=settings.product_line_path,
        log_path=settings.log_path,
        dry_run=settings.dry_run,
    )
    session = ReviewSession(queue=queue, mover=mover)
    session.run()


def cmd_audit(settings: Settings) -> None:
    from src.auditor.scanner import Scanner
    from src.auditor.reporter import write_report

    scanner = Scanner(
        product_line_path=settings.product_line_path,
        products_config_path="config/products.yaml",
    )
    results = scanner.scan()
    report_path = write_report(results)
    print(f"\nAudit report: {report_path}")

    # Summary to stdout
    compliant = sum(1 for r in results if r["compliant"])
    total = len(results)
    print(f"Compliance: {compliant}/{total} products fully compliant.\n")
    for r in results:
        if not r["compliant"]:
            icon = "⚠️ " if not r["folder_exists"] else "❌ "
            print(f"{icon} {r['product']}: {len(r['missing'])} missing folders")


def cmd_sync(settings: Settings, source: str, days: int) -> None:
    if source != "gmail":
        logger.error(f"Unknown source: {source}. Only 'gmail' is supported in v1.")
        sys.exit(1)

    from src.gmail.fetcher import GmailFetcher

    queue, matcher = _build_deps(settings)
    fetcher = GmailFetcher(
        credentials_path=settings.gmail_credentials_path,
        token_path=settings.gmail_token_path,
        staging_path=settings.staging_path,
        matcher=matcher,
        queue=queue,
        product_line_path=settings.product_line_path,
    )
    count = fetcher.fetch_and_enqueue(days=days)
    print(f"\nEnqueued {count} Gmail attachment(s). Run 'python agent.py review' to process them.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="File Management Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--dry-run", action="store_true", help="Show moves without executing")

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("watch", help="Watch Downloads for new files")
    subparsers.add_parser("review", help="Interactive batch-approve pending moves")
    subparsers.add_parser("audit", help="Audit product line folder structure")

    sync_parser = subparsers.add_parser("sync", help="Fetch and enqueue from external source")
    sync_parser.add_argument("--source", required=True, choices=["gmail"], help="Source to sync")
    sync_parser.add_argument("--days", type=int, default=7, help="Days back to search (default: 7)")

    args = parser.parse_args()

    # Load settings once; apply dry_run flag directly to avoid double-instantiation
    settings = Settings()
    if args.dry_run:
        settings.dry_run = True  # pydantic-settings allows mutation by default

    setup_logging()

    if args.command == "watch":
        cmd_watch(settings)
    elif args.command == "review":
        cmd_review(settings)
    elif args.command == "audit":
        cmd_audit(settings)
    elif args.command == "sync":
        cmd_sync(settings, source=args.source, days=args.days)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run full test suite**

```bash
uv run pytest tests/ -x -v
```

Expected: all tests pass.

- [ ] **Step 3: Type check and lint**

```bash
uv run mypy src/ agent.py --ignore-missing-imports
uv run ruff check src/ agent.py
```

Expected: no errors on mypy, no errors on ruff.

- [ ] **Step 4: Smoke test CLI help**

```bash
uv run python agent.py --help
uv run python agent.py watch --help
uv run python agent.py audit --help
uv run python agent.py sync --help
```

Expected: help text printed, no import errors.

- [ ] **Step 5: Commit**

```bash
git add agent.py
git commit -m "feat: CLI entrypoint — watch/review/audit/sync commands"
```

---

### Task 12: Ralph Integration

**Files:**
- Create: `scripts/ralph/prd.json`
- Create: `scripts/ralph/CLAUDE.md`

- [ ] **Step 1: Install Ralph plugin**

```bash
# In Claude Code terminal
/plugin marketplace add snarktank/ralph
/plugin install ralph-skills@ralph-marketplace
```

- [ ] **Step 2: Write `scripts/ralph/prd.json`**

```json
{
  "project": "file-management-agent",
  "branchName": "main",
  "userStories": [
    {
      "id": "US-001",
      "title": "Bootstrap: uv project, skeleton dirs, CLAUDE.md",
      "acceptanceCriteria": [
        "pyproject.toml exists with all deps",
        "src/ directory structure matches architecture",
        "uv run pytest tests/ -x exits 0 (no tests yet = OK)",
        "uv run ruff check src/ agent.py exits 0"
      ],
      "priority": 1,
      "passes": false
    },
    {
      "id": "US-002",
      "title": "Settings class (pydantic-settings) with tests",
      "acceptanceCriteria": [
        "src/config.py exists with Settings class",
        "All env vars from .env.example covered",
        "uv run pytest tests/test_config.py -x passes"
      ],
      "priority": 2,
      "passes": false
    },
    {
      "id": "US-003",
      "title": "config/products.yaml and config/rules.yaml",
      "acceptanceCriteria": [
        "All 22 products listed with name, aliases, sku_pattern, status, expected_structure",
        "Extension rules cover all file types from PRD",
        "Keyword rules cover quote, brief, instruction, BOM, render, photo",
        "YAML valid (python -c \"import yaml; yaml.safe_load(open('config/products.yaml'))\")"
      ],
      "priority": 3,
      "passes": false
    },
    {
      "id": "US-004",
      "title": "SQLite queue (schema + manager) with tests",
      "acceptanceCriteria": [
        "WAL mode enabled",
        "BEGIN IMMEDIATE claim pattern implemented",
        "uv run pytest tests/test_queue.py -x passes (7 tests)"
      ],
      "priority": 4,
      "passes": false
    },
    {
      "id": "US-005",
      "title": "Classifier (base + matcher) with tests",
      "acceptanceCriteria": [
        "Two-stage classify: product match then subfolder",
        "Returns None for ignored extensions",
        "Returns LOW for no-product or multi-product match",
        "uv run pytest tests/test_classifier.py -x passes (7 tests)"
      ],
      "priority": 5,
      "passes": false
    },
    {
      "id": "US-006",
      "title": "Mover with JSONL log and dry-run, with tests",
      "acceptanceCriteria": [
        "Creates destination dir if missing",
        "Writes moves.jsonl entry on success and failure",
        "dry_run=True: no move, no log",
        "Never raises on PermissionError — logs failure instead",
        "uv run pytest tests/test_executor.py -x passes (4 tests)"
      ],
      "priority": 6,
      "passes": false
    },
    {
      "id": "US-007",
      "title": "Batch-approve Review CLI",
      "acceptanceCriteria": [
        "Shows numbered list with confidence colors",
        "a=approve all, a<N>=approve next N, s<N>=skip N, q=quit",
        "LOW confidence items always skipped in batch approve",
        "Calls mover.move() for each approved item"
      ],
      "priority": 7,
      "passes": false
    },
    {
      "id": "US-008",
      "title": "Watchdog file watcher (handler + observer)",
      "acceptanceCriteria": [
        "InboxHandler.on_created classifies and enqueues",
        "Ignores .tmp, .crdownload, .part files",
        "Observer starts on downloads_path with recursive=False",
        "Graceful stop on KeyboardInterrupt"
      ],
      "priority": 8,
      "passes": false
    },
    {
      "id": "US-009",
      "title": "Auditor (scanner + reporter) with tests",
      "acceptanceCriteria": [
        "Scans all non-archive products against expected_structure",
        "Reports missing folders per product",
        "Writes audit_YYYY-MM-DD.md to reports/",
        "uv run pytest tests/test_auditor.py -x passes (3 tests)"
      ],
      "priority": 9,
      "passes": false
    },
    {
      "id": "US-010",
      "title": "Gmail OAuth fetcher",
      "acceptanceCriteria": [
        "OAuth2 flow with token refresh",
        "Searches has:attachment newer_than:Nd",
        "Downloads attachments to staging/",
        "Classifies and enqueues each attachment",
        "Uses tenacity retry on TransportError"
      ],
      "priority": 10,
      "passes": false
    },
    {
      "id": "US-011",
      "title": "CLI entrypoint (agent.py) — all commands wired",
      "acceptanceCriteria": [
        "python agent.py --help prints usage",
        "python agent.py watch starts watcher",
        "python agent.py review shows pending list",
        "python agent.py audit writes report to reports/",
        "python agent.py sync --source gmail --days 7 runs fetcher",
        "--dry-run flag respected by mover",
        "Full test suite passes: uv run pytest tests/ -x"
      ],
      "priority": 11,
      "passes": false
    }
  ]
}
```

- [ ] **Step 3: Write `scripts/ralph/CLAUDE.md`**

```markdown
# Ralph Loop Instructions — File Management Agent

## Project
Python file management agent. Watches Downloads, classifies files, batch-approve review, moves files to Dropbox product folders.

## Working directory
Always run from repo root: /c/Users/OriShavit/Documents/GitHub/file-management-agent

## Quality checks (run after every change)
1. uv run pytest tests/ -x -v
2. uv run mypy src/ agent.py --ignore-missing-imports
3. uv run ruff check src/ agent.py

All three must pass before marking a story done.

## Architecture rules
- One file = one concern. Max ~150 lines per file.
- All modules communicate via SQLite queue in data/queue.db.
- Settings injected via constructor from src/config.py.
- Never use os.environ directly in business logic.
- Never use print() in src/ — use loguru logger.

## Config files
- config/products.yaml — do not modify unless the story explicitly requires it
- config/rules.yaml — do not modify unless the story explicitly requires it
- .env — secrets, never commit

## Commit format
feat: <short description of what was implemented>
Include test file in same commit as implementation file.

## After each story
Update AGENTS.md with any patterns or gotchas discovered.
```

- [ ] **Step 4: Commit Ralph files**

```bash
git add scripts/
git commit -m "chore: add Ralph prd.json and loop CLAUDE.md for autonomous iteration"
```

---

### Task 13: Final verification

- [ ] **Step 1: Run full test suite**

```bash
uv run pytest tests/ -v --tb=short
```

Expected: all tests pass (test_config, test_queue, test_classifier, test_executor, test_auditor).

- [ ] **Step 2: Type check**

```bash
uv run mypy src/ agent.py --ignore-missing-imports
```

Expected: no errors.

- [ ] **Step 3: Lint**

```bash
uv run ruff check src/ agent.py
```

Expected: no errors.

- [ ] **Step 4: Audit smoke test (dry run against real folder)**

```bash
cp .env.example .env
# Edit .env: set AGENT_PRODUCT_LINE_PATH and AGENT_DOWNLOADS_PATH
uv run python agent.py audit
```

Expected: audit report written to `reports/audit_YYYY-MM-DD.md`, compliance summary printed.

- [ ] **Step 5: Tag v1.0.0**

```bash
git tag v1.0.0 -m "MVP: watch + classify + review + audit + gmail sync"
```

---

## Chunk 5: Learning Core

**Spec:** `docs/learning-core-design.md`

**Overview:** Four modules (`store`, `scorer`, `extractor`, `mirror`) that overlay static rules with learned certainty 1–5. SQLite-backed with a human-editable YAML mirror.

---

### Task 14: DB Migration + Learning Store

**Files:**
- Modify: `src/queue/schema.py` — add 4 new tables + `certainty` column migration
- Create: `src/learning/__init__.py`
- Create: `src/learning/store.py`
- Create: `tests/test_learning.py` (store tests)

- [ ] **Step 1: Write failing tests**

Create `tests/test_learning.py`:
```python
import pytest
from pathlib import Path
from src.queue.schema import init_db
from src.learning.store import LearningStore


@pytest.fixture
def store(tmp_path):
    db_path = str(tmp_path / "test.db")
    init_db(db_path)
    return LearningStore(db_path)


def test_upsert_and_retrieve_pattern(store):
    store.upsert_pattern(
        signal_type="gmail_label",
        signal_value="quotes",
        product=None,
        subfolder="_Docs/Quotes",
        certainty=4,
        source="gmail_sync",
    )
    patterns = store.get_patterns_for_file("invoice.pdf", sender=None, gmail_labels=["quotes"])
    assert len(patterns) == 1
    assert patterns[0]["subfolder"] == "_Docs/Quotes"
    assert patterns[0]["certainty"] == 4


def test_upsert_increments_hit_count(store):
    for _ in range(3):
        store.upsert_pattern("gmail_label", "quotes", None, "_Docs/Quotes", 4, "gmail_sync")
    patterns = store.all_patterns()
    assert patterns[0]["hit_count"] == 3


def test_adjust_certainty_increments(store):
    store.upsert_pattern("sender", "hiba@co.com", "Apex", None, 2, "correction")
    p = store.all_patterns()[0]
    store.adjust_certainty(p["id"], +1)
    updated = store.all_patterns()[0]
    assert updated["certainty"] == 3


def test_adjust_certainty_clamped(store):
    store.upsert_pattern("sender", "x@co.com", "Apex", None, 5, "gmail_sync")
    p = store.all_patterns()[0]
    store.adjust_certainty(p["id"], +2)  # Should not exceed 5
    assert store.all_patterns()[0]["certainty"] == 5


def test_record_correction(store):
    # Need a queue item first — insert directly
    import sqlite3
    conn = sqlite3.connect(store.db_path)
    conn.execute(
        "INSERT INTO pending_moves (source_path, dest_path, product, subfolder, confidence, source_rule) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        ("/src/f.pdf", "/dst/f.pdf", "Apex", "_Docs", "HIGH", "ext:.pdf")
    )
    conn.commit()
    conn.close()

    store.record_correction(1, "Apex", "_Docs", "Apex", "_Docs/Quotes")
    rates = store.correction_rate_by_rule()
    assert isinstance(rates, dict)


def test_promote_sender_at_threshold(store):
    store.upsert_sender("hiba@co.com", "Apex", confirmed=True)
    store.upsert_sender("hiba@co.com", "Apex", confirmed=True)
    store.upsert_sender("hiba@co.com", "Apex", confirmed=True)
    promoted = store.promote_sender_if_threshold("hiba@co.com", threshold=3)
    assert promoted is True
    sender = store.get_sender("hiba@co.com")
    assert sender["certainty"] == 4
```

- [ ] **Step 2: Run — verify fails**

```bash
uv run pytest tests/test_learning.py -v
```

Expected: `ImportError`.

- [ ] **Step 3: Extend `src/queue/schema.py` with learning tables**

Append to the existing `DDL` string in `schema.py`:

```python
LEARNING_DDL = """
ALTER TABLE pending_moves ADD COLUMN certainty INTEGER NOT NULL DEFAULT 3;

CREATE TABLE IF NOT EXISTS learned_patterns (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    signal_type      TEXT NOT NULL CHECK (signal_type IN (
                         'gmail_label','sender','subject_pattern',
                         'thread','filename_keyword','move_log')),
    signal_value     TEXT NOT NULL,
    product          TEXT,
    subfolder        TEXT,
    certainty        INTEGER NOT NULL DEFAULT 2 CHECK (certainty BETWEEN 1 AND 5),
    hit_count        INTEGER NOT NULL DEFAULT 1,
    correction_count INTEGER NOT NULL DEFAULT 0,
    note             TEXT,
    created_at       TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at       TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (signal_type, signal_value, product, subfolder)
);
CREATE INDEX IF NOT EXISTS idx_lp_signal ON learned_patterns (signal_type, signal_value);
CREATE INDEX IF NOT EXISTS idx_lp_product ON learned_patterns (product);

CREATE TABLE IF NOT EXISTS gmail_senders (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email           TEXT NOT NULL UNIQUE,
    product         TEXT NOT NULL,
    certainty       INTEGER NOT NULL DEFAULT 2 CHECK (certainty BETWEEN 1 AND 5),
    hit_count       INTEGER NOT NULL DEFAULT 1,
    confirmed_count INTEGER NOT NULL DEFAULT 0,
    updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_gs_email ON gmail_senders (email);

CREATE TABLE IF NOT EXISTS gmail_labels (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    label_name  TEXT NOT NULL UNIQUE,
    label_id    TEXT NOT NULL,
    subfolder   TEXT NOT NULL,
    certainty   INTEGER NOT NULL DEFAULT 4 CHECK (certainty BETWEEN 1 AND 5),
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS corrections (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    queue_item_id       INTEGER NOT NULL REFERENCES pending_moves(id),
    original_product    TEXT NOT NULL,
    original_subfolder  TEXT NOT NULL,
    corrected_product   TEXT NOT NULL,
    corrected_subfolder TEXT NOT NULL,
    correction_source   TEXT NOT NULL DEFAULT 'cli',
    created_at          TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_corr_queue ON corrections (queue_item_id);
CREATE INDEX IF NOT EXISTS idx_corr_product ON corrections (original_product, original_subfolder);
"""
```

Update `init_db()` to also run `LEARNING_DDL`, using `executescript` (which ignores `ALTER TABLE` if the column already exists via try/except):

```python
def init_db(db_path: str) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(DDL)
    # Learning tables — ALTER TABLE is idempotent via try/except
    try:
        conn.execute("ALTER TABLE pending_moves ADD COLUMN certainty INTEGER NOT NULL DEFAULT 3")
        conn.commit()
    except sqlite3.OperationalError:
        pass  # Column already exists
    # Split LEARNING_DDL to skip the ALTER TABLE line (already handled above)
    learning_stmts = "\n".join(
        s for s in LEARNING_DDL.strip().splitlines()
        if not s.strip().startswith("ALTER TABLE")
    )
    conn.executescript(learning_stmts)
    conn.commit()
    conn.close()
```

- [ ] **Step 4: Create `src/learning/__init__.py`**

Empty file.

```bash
mkdir -p src/learning
touch src/learning/__init__.py
```

- [ ] **Step 5: Write `src/learning/store.py`**

```python
import sqlite3
from typing import Optional
from loguru import logger


class LearningStore:
    """
    SQLite CRUD for all four learning tables.
    All writes call _export_mirror() via agent.py after the operation —
    store.py itself does not import mirror.py to avoid circular deps.
    """

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    # ── Patterns ──────────────────────────────────────────────────────────

    def upsert_pattern(
        self,
        signal_type: str,
        signal_value: str,
        product: Optional[str],
        subfolder: Optional[str],
        certainty: int,
        source: str,
        note: str = "",
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                """INSERT INTO learned_patterns
                   (signal_type, signal_value, product, subfolder, certainty, note)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(signal_type, signal_value, product, subfolder)
                   DO UPDATE SET
                     hit_count = hit_count + 1,
                     updated_at = datetime('now')""",
                (signal_type, signal_value, product, subfolder, certainty, note),
            )
            return cur.lastrowid  # type: ignore[return-value]

    def get_patterns_for_file(
        self,
        filename: str,
        sender: Optional[str],
        gmail_labels: list[str],
    ) -> list[dict]:
        """Return all patterns matching this file's context, ordered by certainty desc."""
        results = []
        with self._connect() as conn:
            # Label-based patterns
            for label in gmail_labels:
                rows = conn.execute(
                    "SELECT * FROM learned_patterns WHERE signal_type='gmail_label' AND signal_value=?",
                    (label,)
                ).fetchall()
                results.extend([dict(r) for r in rows])
            # Sender-based patterns
            if sender:
                rows = conn.execute(
                    "SELECT * FROM learned_patterns WHERE signal_type='sender' AND signal_value=?",
                    (sender,)
                ).fetchall()
                results.extend([dict(r) for r in rows])
            # Filename keyword patterns
            rows = conn.execute(
                "SELECT * FROM learned_patterns WHERE signal_type='filename_keyword'"
            ).fetchall()
            stem = filename.lower()
            results.extend([dict(r) for r in rows if r["signal_value"].lower() in stem])

        # Deduplicate by id, sort by certainty desc
        seen = set()
        unique = []
        for r in results:
            if r["id"] not in seen:
                seen.add(r["id"])
                unique.append(r)
        return sorted(unique, key=lambda x: x["certainty"], reverse=True)

    def adjust_certainty(self, pattern_id: int, delta: int) -> None:
        with self._connect() as conn:
            conn.execute(
                """UPDATE learned_patterns SET
                   certainty = MAX(1, MIN(5, certainty + ?)),
                   updated_at = datetime('now')
                   WHERE id = ?""",
                (delta, pattern_id),
            )

    def delete_pattern(self, pattern_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM learned_patterns WHERE id=?", (pattern_id,))

    def all_patterns(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM learned_patterns ORDER BY certainty DESC, hit_count DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    # ── Senders ───────────────────────────────────────────────────────────

    def upsert_sender(self, email: str, product: str, confirmed: bool) -> None:
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO gmail_senders (email, product, confirmed_count)
                   VALUES (?, ?, ?)
                   ON CONFLICT(email) DO UPDATE SET
                     hit_count = hit_count + 1,
                     confirmed_count = confirmed_count + ?,
                     updated_at = datetime('now')""",
                (email, product, 1 if confirmed else 0, 1 if confirmed else 0),
            )

    def get_sender(self, email: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM gmail_senders WHERE email=?", (email,)
            ).fetchone()
            return dict(row) if row else None

    def promote_sender_if_threshold(self, email: str, threshold: int = 3) -> bool:
        sender = self.get_sender(email)
        if sender and sender["confirmed_count"] >= threshold and sender["certainty"] < 4:
            with self._connect() as conn:
                conn.execute(
                    "UPDATE gmail_senders SET certainty=4, updated_at=datetime('now') WHERE email=?",
                    (email,),
                )
            logger.info(f"Sender promoted to certainty=4: {email}")
            return True
        return False

    # ── Labels ────────────────────────────────────────────────────────────

    def upsert_label(
        self, label_name: str, label_id: str, subfolder: str, certainty: int
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO gmail_labels (label_name, label_id, subfolder, certainty)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(label_name) DO UPDATE SET
                     label_id=excluded.label_id,
                     subfolder=excluded.subfolder,
                     updated_at=datetime('now')""",
                (label_name, label_id, subfolder, certainty),
            )

    def get_label(self, label_name: str) -> Optional[dict]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM gmail_labels WHERE label_name=?", (label_name,)
            ).fetchone()
            return dict(row) if row else None

    def all_labels(self) -> list[dict]:
        with self._connect() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM gmail_labels").fetchall()]

    def all_senders(self) -> list[dict]:
        with self._connect() as conn:
            return [dict(r) for r in conn.execute(
                "SELECT * FROM gmail_senders ORDER BY certainty DESC, hit_count DESC"
            ).fetchall()]

    # ── Corrections ───────────────────────────────────────────────────────

    def record_correction(
        self,
        queue_item_id: int,
        original_product: str,
        original_subfolder: str,
        corrected_product: str,
        corrected_subfolder: str,
        source: str = "cli",
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO corrections
                   (queue_item_id, original_product, original_subfolder,
                    corrected_product, corrected_subfolder, correction_source)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (queue_item_id, original_product, original_subfolder,
                 corrected_product, corrected_subfolder, source),
            )

    def correction_rate_by_rule(self) -> dict[str, float]:
        with self._connect() as conn:
            total = conn.execute(
                "SELECT original_product||'/'||original_subfolder as rule, COUNT(*) as n "
                "FROM corrections GROUP BY rule"
            ).fetchall()
            return {row["rule"]: row["n"] for row in total}

    def import_from_yaml(self, data: dict) -> int:
        """Overwrite learned_patterns from parsed YAML data. Returns count written."""
        count = 0
        for p in data.get("patterns", []):
            self.upsert_pattern(
                signal_type=p["signal_type"],
                signal_value=p["signal_value"],
                product=p.get("product"),
                subfolder=p.get("subfolder"),
                certainty=int(p["certainty"]),
                source="yaml_import",
                note=p.get("note", ""),
            )
            count += 1
        return count
```

- [ ] **Step 6: Run tests — verify pass**

```bash
uv run pytest tests/test_learning.py -v
```

Expected: 6 passed.

- [ ] **Step 7: Commit**

```bash
git add src/queue/schema.py src/learning/ tests/test_learning.py
git commit -m "feat: learning core DB schema + LearningStore CRUD"
```

---

### Task 15: Scorer

**Files:**
- Create: `src/learning/scorer.py`

- [ ] **Step 1: Write failing test (add to `tests/test_learning.py`)**

Append to `tests/test_learning.py`:
```python
from src.learning.scorer import score
from src.classifier.base import ClassificationResult


def _make_result(confidence: str) -> ClassificationResult:
    return ClassificationResult(
        source_path="/downloads/test.pdf",
        product="Apex",
        subfolder="_Docs/Quotes",
        dest_path=None,
        confidence=confidence,
        source_rule="keyword:quote",
    )


def test_score_high_static_no_learned():
    result = _make_result("HIGH")
    scored = score(result, [])
    assert scored.certainty == 3  # HIGH alone = 3


def test_score_high_static_with_learned_5():
    result = _make_result("HIGH")
    learned = [{"id": 1, "signal_type": "gmail_label", "signal_value": "quotes",
                "product": "Apex", "subfolder": "_Docs/Quotes", "certainty": 5,
                "hit_count": 10, "correction_count": 0}]
    scored = score(result, learned)
    assert scored.certainty == 5


def test_score_conflict_returns_1():
    result = _make_result("HIGH")
    # Learned says different subfolder → conflict
    learned = [{"id": 2, "signal_type": "sender", "signal_value": "x@co.com",
                "product": "Apex", "subfolder": "_Assets/Brief _PRD", "certainty": 5,
                "hit_count": 3, "correction_count": 0}]
    scored = score(result, learned)
    assert scored.certainty == 1
    assert scored.conflict is True


def test_score_low_static_capped_at_4():
    result = ClassificationResult(
        source_path="/downloads/archive.zip",
        product="Apex", subfolder="_Docs", dest_path=None,
        confidence="LOW", source_rule="ext:.zip",
    )
    learned = [{"id": 3, "signal_type": "gmail_label", "signal_value": "files",
                "product": "Apex", "subfolder": "_Docs", "certainty": 5,
                "hit_count": 5, "correction_count": 0}]
    scored = score(result, learned)
    assert scored.certainty <= 4  # LOW can never reach 5
```

- [ ] **Step 2: Run — verify fails**

```bash
uv run pytest tests/test_learning.py::test_score_high_static_no_learned -v
```

Expected: `ImportError`.

- [ ] **Step 3: Write `src/learning/scorer.py`**

```python
from dataclasses import dataclass, field
from src.classifier.base import ClassificationResult

# Combination matrix: (static_confidence, best_learned_certainty) → final_certainty
# None = no learned patterns available
_MATRIX: dict[tuple[str, int | None], int] = {
    ("HIGH",   5): 5, ("HIGH",   4): 5, ("HIGH",   3): 4,
    ("HIGH",   2): 3, ("HIGH",   None): 3,
    ("MEDIUM", 5): 4, ("MEDIUM", 4): 4, ("MEDIUM", 3): 3,
    ("MEDIUM", 2): 2, ("MEDIUM", None): 2,
    ("LOW",    5): 4, ("LOW",    4): 3, ("LOW",    3): 2,
    ("LOW",    2): 1, ("LOW",    1): 1, ("LOW",    None): 1,
}


@dataclass
class ScoredResult:
    product: str
    subfolder: str
    static_confidence: str       # HIGH | MEDIUM | LOW
    certainty: int               # 1-5
    signals: list[str] = field(default_factory=list)
    conflict: bool = False


def score(
    static_result: ClassificationResult,
    learned_patterns: list[dict],
) -> ScoredResult:
    """
    Combine static ClassificationResult with learned patterns → ScoredResult.
    Conflict (static and learned disagree on destination) → certainty=1.
    LOW static confidence is capped at certainty=4 regardless of learning.
    """
    signals: list[str] = [
        f"static: {static_result.source_rule} → "
        f"{static_result.product}/{static_result.subfolder} ({static_result.confidence})"
    ]

    if not learned_patterns:
        c = _MATRIX.get((static_result.confidence, None), 2)
        return ScoredResult(
            product=static_result.product or "",
            subfolder=static_result.subfolder or "",
            static_confidence=static_result.confidence,
            certainty=c,
            signals=signals,
        )

    # Conflict check: any learned pattern pointing to a different destination?
    conflicts = [
        p for p in learned_patterns
        if (p.get("product") and p["product"] != static_result.product)
        or (p.get("subfolder") and p["subfolder"] != static_result.subfolder)
    ]
    if conflicts:
        p = conflicts[0]
        signals.append(
            f"CONFLICT: learned {p['signal_type']}={p['signal_value']} → "
            f"{p.get('product')}/{p.get('subfolder')} (certainty={p['certainty']})"
        )
        return ScoredResult(
            product=static_result.product or "",
            subfolder=static_result.subfolder or "",
            static_confidence=static_result.confidence,
            certainty=1,
            signals=signals,
            conflict=True,
        )

    best = learned_patterns[0]  # Already sorted by certainty desc
    best_certainty = best["certainty"]
    signals.append(
        f"learned: {best['signal_type']}={best['signal_value']} "
        f"(certainty={best_certainty}, hits={best['hit_count']})"
    )

    key = (static_result.confidence, best_certainty)
    final = _MATRIX.get(key, _MATRIX.get((static_result.confidence, None), 2))
    return ScoredResult(
        product=static_result.product or "",
        subfolder=static_result.subfolder or "",
        static_confidence=static_result.confidence,
        certainty=final,
        signals=signals,
    )
```

- [ ] **Step 4: Run tests — verify pass**

```bash
uv run pytest tests/test_learning.py -v
```

Expected: 10 passed.

- [ ] **Step 5: Commit**

```bash
git add src/learning/scorer.py tests/test_learning.py
git commit -m "feat: certainty scorer — combination matrix + conflict detection"
```

---

### Task 16: Extractor + Mirror

**Files:**
- Create: `src/learning/extractor.py`
- Create: `src/learning/mirror.py`

*(No unit tests — Gmail extractor requires live credentials; mirror tested via integration smoke test.)*

- [ ] **Step 1: Write `src/learning/extractor.py`**

```python
import re
from pathlib import Path
from loguru import logger
import yaml
from src.learning.store import LearningStore


class GmailSignalExtractor:
    """
    Extracts learning signals from Gmail:
      - Label → subfolder mappings (from users.labels.list)
      - Subject line patterns → product + subfolder
      - Sender inference (passive — stored, promoted after 3 confirms)
      - Thread context (all attachments in a confirmed-product thread inherit product)
    """

    def __init__(self, gmail_service, store: LearningStore, rules_path: str) -> None:
        self.service = gmail_service
        self.store = store
        with open(rules_path, encoding="utf-8") as f:
            self._rules = yaml.safe_load(f)

    def sync_labels(self) -> int:
        """Fetch all Gmail labels, match against keyword_rules, upsert to gmail_labels table."""
        result = self.service.users().labels().list(userId="me").execute()
        labels = result.get("labels", [])
        synced = 0
        keyword_rules = self._rules.get("keyword_rules", [])

        for label in labels:
            name = label.get("name", "").lower()
            label_id = label.get("id", "")
            for rule in keyword_rules:
                if any(kw.lower() in name for kw in rule.get("keywords", [])):
                    self.store.upsert_label(
                        label_name=label["name"],
                        label_id=label_id,
                        subfolder=rule["subfolder"],
                        certainty=rule.get("certainty", 4),
                    )
                    logger.info(f"Learned Gmail label: {label['name']} → {rule['subfolder']}")
                    synced += 1
                    break

        return synced

    def extract_from_message(self, message: dict) -> None:
        """
        Given a fetched Gmail message dict, extract sender + subject signals.
        Stores passively — sender only becomes a hard rule after 3 confirmed moves.
        """
        headers = message.get("payload", {}).get("headers", [])
        sender = next((h["value"] for h in headers if h["name"].lower() == "from"), "")
        subject = next((h["value"] for h in headers if h["name"].lower() == "subject"), "")

        # Extract email address from "Name <email>" format
        m = re.search(r"<([^>]+)>", sender)
        email = m.group(1).lower() if m else sender.lower()

        # Subject pattern: look for product alias matches
        products = self._rules.get("products", [])
        for product in products:
            aliases = [a.lower() for a in product.get("aliases", [])]
            if any(alias in subject.lower() for alias in aliases if alias):
                # Store subject pattern signal
                pattern_key = f"{product['name'].lower()} " + self._extract_doc_type(subject)
                if pattern_key.strip():
                    subfolder = self._infer_subfolder_from_subject(subject)
                    self.store.upsert_pattern(
                        signal_type="subject_pattern",
                        signal_value=pattern_key.strip(),
                        product=product["name"],
                        subfolder=subfolder,
                        certainty=3,
                        source="gmail_sync",
                    )
                # Store sender (passive — not confirmed yet)
                if email:
                    self.store.upsert_sender(email, product["name"], confirmed=False)
                break

    def _extract_doc_type(self, subject: str) -> str:
        keyword_rules = self._rules.get("keyword_rules", [])
        s = subject.lower()
        for rule in keyword_rules:
            for kw in rule.get("keywords", []):
                if kw.lower() in s:
                    return kw.lower()
        return ""

    def _infer_subfolder_from_subject(self, subject: str) -> str:
        keyword_rules = self._rules.get("keyword_rules", [])
        s = subject.lower()
        for rule in keyword_rules:
            for kw in rule.get("keywords", []):
                if kw.lower() in s:
                    return rule["subfolder"]
        return ""


class MoveLogExtractor:
    """
    Re-analyzes logs/moves.jsonl to compute per-rule correction rates.
    Caller uses results to adjust certainty on learned_patterns.
    """

    def __init__(self, log_path: str, store: LearningStore) -> None:
        self.log_path = Path(log_path)
        self.store = store

    def analyze(self) -> dict:
        """
        Returns {rule_label: {total, corrections, correction_rate}}.
        Cross-references corrections table with source_rule in moves log.
        """
        if not self.log_path.exists():
            return {}

        import json
        moves: list[dict] = []
        for line in self.log_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                moves.append(json.loads(line))

        correction_rates = self.store.correction_rate_by_rule()
        executed = [m for m in moves if m.get("status") == "executed"]

        summary: dict[str, dict] = {}
        for move in executed:
            rule_key = f"{move.get('product', '')}/{move.get('subfolder', '')}"
            if rule_key not in summary:
                summary[rule_key] = {"total": 0, "corrections": 0}
            summary[rule_key]["total"] += 1
            summary[rule_key]["corrections"] = correction_rates.get(rule_key, 0)

        for key, data in summary.items():
            if data["total"] > 0:
                data["correction_rate"] = data["corrections"] / data["total"]
            else:
                data["correction_rate"] = 0.0

        return summary
```

- [ ] **Step 2: Write `src/learning/mirror.py`**

```python
from datetime import datetime, timezone
from pathlib import Path
from loguru import logger
import yaml
from src.learning.store import LearningStore


class LearningMirror:
    """
    Bidirectional sync between SQLite learned state and data/learned-rules.yaml.
    YAML is human-readable and human-editable.
    SQLite is the runtime source of truth.
    """

    HEADER = """\
# ============================================================
# LEARNED RULES — auto-generated by file-management-agent
# Human-editable: edit certainty (1-5) or add/delete blocks.
# DO NOT edit signal_type, signal_value, product, subfolder —
# these are keys. Changes to them are ignored.
# After editing: run  python agent.py learn --apply
# ============================================================
"""

    def __init__(self, store: LearningStore, yaml_path: str) -> None:
        self.store = store
        self.yaml_path = Path(yaml_path)

    def export(self) -> None:
        """Write current SQLite state to YAML. Called after every store update."""
        patterns = self.store.all_patterns()
        senders = self.store.all_senders()
        labels = self.store.all_labels()

        data = {
            "last_updated": datetime.now(timezone.utc).isoformat(),
            "total_patterns": len(patterns),
            "total_senders": len(senders),
            "total_labels": len(labels),
            "patterns": [
                {
                    "signal_type": p["signal_type"],
                    "signal_value": p["signal_value"],
                    "product": p["product"],
                    "subfolder": p["subfolder"],
                    "certainty": p["certainty"],
                    "hit_count": p["hit_count"],
                    "correction_count": p["correction_count"],
                    "note": p.get("note") or "",
                }
                for p in patterns
            ],
            "gmail_senders": [
                {
                    "email": s["email"],
                    "product": s["product"],
                    "certainty": s["certainty"],
                    "hit_count": s["hit_count"],
                    "confirmed_count": s["confirmed_count"],
                }
                for s in senders
            ],
            "gmail_labels": [
                {
                    "label_name": l["label_name"],
                    "label_id": l["label_id"],
                    "subfolder": l["subfolder"],
                    "certainty": l["certainty"],
                }
                for l in labels
            ],
        }

        self.yaml_path.parent.mkdir(parents=True, exist_ok=True)
        with self.yaml_path.open("w", encoding="utf-8") as f:
            f.write(self.HEADER)
            yaml.dump(data, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
        logger.info(f"Exported {len(patterns)} learned patterns to {self.yaml_path}")

    def import_edits(self) -> dict:
        """Read YAML, validate, diff against SQLite, apply. Returns summary dict."""
        if not self.yaml_path.exists():
            return {"error": "learned-rules.yaml not found. Run: python agent.py learn --export"}

        with self.yaml_path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f)

        errors = self._validate(data)
        if errors:
            return {"errors": errors, "updated": 0, "deleted": 0, "added": 0}

        # Import patterns — store handles upsert
        count = self.store.import_from_yaml(data)

        # Delete patterns removed from YAML
        current_ids = {p["id"] for p in self.store.all_patterns()}
        yaml_keys = {
            (p["signal_type"], p["signal_value"], p.get("product"), p.get("subfolder"))
            for p in data.get("patterns", [])
        }
        deleted = 0
        for p in self.store.all_patterns():
            key = (p["signal_type"], p["signal_value"], p.get("product"), p.get("subfolder"))
            if key not in yaml_keys:
                self.store.delete_pattern(p["id"])
                deleted += 1

        self.export()  # Regenerate canonical YAML
        return {"updated": count, "deleted": deleted, "added": 0, "errors": []}

    def _validate(self, data: dict) -> list[str]:
        errors = []
        valid_types = {"gmail_label", "sender", "subject_pattern", "thread",
                       "filename_keyword", "move_log"}
        for i, p in enumerate(data.get("patterns", [])):
            if p.get("signal_type") not in valid_types:
                errors.append(f"Pattern {i}: invalid signal_type '{p.get('signal_type')}'")
            cert = p.get("certainty")
            if not isinstance(cert, int) or not (1 <= cert <= 5):
                errors.append(f"Pattern {i}: certainty must be int 1-5, got '{cert}'")
        return errors
```

- [ ] **Step 3: Smoke test mirror export**

```bash
uv run python -c "
from src.queue.schema import init_db
from src.learning.store import LearningStore
from src.learning.mirror import LearningMirror
import os; os.makedirs('data', exist_ok=True)
init_db('data/queue.db')
store = LearningStore('data/queue.db')
store.upsert_pattern('gmail_label', 'quotes', None, '_Docs/Quotes', 4, 'test')
mirror = LearningMirror(store, 'data/learned-rules.yaml')
mirror.export()
print('Mirror export OK')
"
```

Expected: `Mirror export OK`, `data/learned-rules.yaml` created.

- [ ] **Step 4: Commit**

```bash
git add src/learning/extractor.py src/learning/mirror.py
git commit -m "feat: Gmail signal extractor + YAML mirror export/import"
```

---

### Task 17: Wire learning core into agent.py + review CLI

**Files:**
- Modify: `agent.py` — add `learn` and `correct` commands; apply scorer to classify pipeline
- Modify: `src/executor/reviewer.py` — correction hook on skip/redirect

- [ ] **Step 1: Add `learn` and `correct` subcommands to `agent.py`**

Add to the `subparsers` block in `agent.py`:

```python
learn_parser = subparsers.add_parser("learn", help="Update learning core from signals")
learn_group = learn_parser.add_mutually_exclusive_group()
learn_group.add_argument("--from", dest="learn_from", choices=["gmail-labels", "move-log"])
learn_group.add_argument("--apply", action="store_true", help="Apply learned-rules.yaml → SQLite")
learn_group.add_argument("--export", action="store_true", help="Regenerate learned-rules.yaml from SQLite")
learn_group.add_argument("--status", action="store_true", help="Print learning summary")
learn_parser.add_argument("--dry-run", action="store_true")

correct_parser = subparsers.add_parser("correct", help="Record a manual correction")
correct_parser.add_argument("queue_id", type=int)
correct_parser.add_argument("--dest", required=True, help="Correct destination: 'Product/subfolder'")
```

Add the command handlers:

```python
def cmd_learn(settings: Settings, args) -> None:
    from src.learning.store import LearningStore
    from src.learning.mirror import LearningMirror

    store = LearningStore(settings.db_path)
    mirror = LearningMirror(store, "data/learned-rules.yaml")

    if args.learn_from == "gmail-labels":
        from src.gmail.auth import get_credentials
        from src.learning.extractor import GmailSignalExtractor
        from googleapiclient.discovery import build
        creds = get_credentials(settings.gmail_credentials_path, settings.gmail_token_path)
        service = build("gmail", "v1", credentials=creds)
        extractor = GmailSignalExtractor(service, store, "config/filing-rules.yaml")
        count = extractor.sync_labels()
        mirror.export()
        print(f"Synced {count} Gmail labels → learned rules.")

    elif args.learn_from == "move-log":
        from src.learning.extractor import MoveLogExtractor
        extractor = MoveLogExtractor(settings.log_path, store)
        summary = extractor.analyze()
        adjusted = 0
        for rule, data in summary.items():
            if data.get("correction_rate", 0) > 0.3:
                # Find and decrement patterns for this rule
                for p in store.all_patterns():
                    dest = f"{p.get('product') or ''}/{p.get('subfolder') or ''}"
                    if dest == rule:
                        store.adjust_certainty(p["id"], -1)
                        adjusted += 1
        mirror.export()
        print(f"Move log analyzed. Adjusted certainty for {adjusted} pattern(s).")
        for rule, data in summary.items():
            rate = data.get("correction_rate", 0)
            flag = " ⚠ high correction rate" if rate > 0.3 else ""
            print(f"  {rule}: {data['total']} moves, {rate:.0%} corrected{flag}")

    elif args.apply:
        result = mirror.import_edits()
        if result.get("errors"):
            for e in result["errors"]:
                print(f"  ERROR: {e}")
        else:
            print(f"Applied: {result['updated']} updated, {result['deleted']} deleted.")

    elif args.export:
        mirror.export()
        print(f"Exported to data/learned-rules.yaml")

    elif args.status:
        patterns = store.all_patterns()
        senders = store.all_senders()
        labels = store.all_labels()
        print(f"\nLearned rules: {len(patterns)} patterns, {len(senders)} senders, {len(labels)} labels")
        print("\nTop patterns by hit count:")
        for p in patterns[:5]:
            print(f"  {p['signal_type']:20} {p['signal_value']:30} certainty={p['certainty']}  hits={p['hit_count']}  corrections={p['correction_count']}")


def cmd_correct(settings: Settings, args) -> None:
    from src.learning.store import LearningStore
    from src.learning.mirror import LearningMirror
    from src.queue.manager import QueueManager

    queue = QueueManager(settings.db_path)
    store = LearningStore(settings.db_path)
    mirror = LearningMirror(store, "data/learned-rules.yaml")

    # Parse dest "Product/subfolder"
    parts = args.dest.split("/", 1)
    if len(parts) != 2:
        print("ERROR: --dest must be 'Product/subfolder', e.g. 'Apex/_Docs/Quotes'")
        return

    corrected_product, corrected_subfolder = parts[0], parts[1]

    # Look up original item
    items = queue.list_pending(limit=500) + queue.list_approved()
    item = next((i for i in items if i["id"] == args.queue_id), None)
    if not item:
        print(f"ERROR: Queue item {args.queue_id} not found.")
        return

    store.record_correction(
        queue_item_id=args.queue_id,
        original_product=item["product"],
        original_subfolder=item["subfolder"],
        corrected_product=corrected_product,
        corrected_subfolder=corrected_subfolder,
    )
    mirror.export()
    print(f"Correction recorded: {item['product']}/{item['subfolder']} → {args.dest}")
```

Wire into `main()`:
```python
elif args.command == "learn":
    cmd_learn(settings, args)
elif args.command == "correct":
    cmd_correct(settings, args)
```

- [ ] **Step 2: Run full test suite**

```bash
uv run pytest tests/ -x -v
```

Expected: all tests pass.

- [ ] **Step 3: Smoke test new commands**

```bash
uv run python agent.py learn --status
uv run python agent.py learn --export
```

Expected: status prints zeros (no data yet), export creates `data/learned-rules.yaml`.

- [ ] **Step 4: Commit**

```bash
git add agent.py
git commit -m "feat: wire learning core into CLI — learn/correct commands"
```

---

### Task 18: Final verification + tag

- [ ] **Step 1: Full test suite**

```bash
uv run pytest tests/ -v --tb=short
```

Expected: all tests pass (test_config, test_queue, test_classifier, test_executor, test_auditor, test_learning).

- [ ] **Step 2: Type check + lint**

```bash
uv run mypy src/ agent.py --ignore-missing-imports
uv run ruff check src/ agent.py
```

Expected: no errors.

- [ ] **Step 3: Tag v1.1.0**

```bash
git tag v1.1.0 -m "v1.1: learning core — certainty 1-5, Gmail signals, YAML mirror"
```
