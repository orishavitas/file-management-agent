# Architecture — File Management Agent

**Date:** 2026-03-15
**Stack:** Python 3.11+, watchdog, googleapis (Python), mondaydotcomorg/api (Node.js or REST)
**Ref:** PRD.md

---

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      INBOX SOURCES                          │
│  Downloads/      Gmail attachments      (v2) Drive folder   │
└────────┬─────────────────┬──────────────────────────────────┘
         │                 │
         ▼                 ▼
┌─────────────────────────────────────────────────────────────┐
│                    AGENT CORE (Python)                      │
│                                                             │
│  Watcher          Gmail Fetcher         (v2) Drive Fetcher  │
│  (watchdog)       (googleapis)          (@googleworkspace)  │
│       │                 │                                   │
│       └────────┬────────┘                                   │
│                ▼                                            │
│           Classifier                                        │
│     (products.yaml + rules)                                 │
│                │                                            │
│                ▼                                            │
│        Pending Queue (SQLite)                               │
│                │                                            │
│                ▼                                            │
│        Review CLI (batch approve)                           │
│                │                                            │
│                ▼                                            │
│        Move Executor → logs/moves.jsonl                     │
└─────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────┐
│               DROPBOX (local sync)                          │
│  product line_23.10.19/                                     │
│    Apex/  Swell/  Edge Band/  ...                           │
└─────────────────────────────────────────────────────────────┘
```

---

## Module Breakdown

### `agent.py` — CLI entrypoint

Commands:
- `watch` — start file system watcher (blocking)
- `review` — interactive batch-approve session
- `audit` — scan folder structure, output gap report
- `sync --source gmail [--days N]` — fetch Gmail attachments → pending queue

### `src/watcher.py`

- Uses Python `watchdog` `Observer` + `FileSystemEventHandler`
- Watches `C:\Users\OriShavit\Downloads\`
- On `created` event: calls `classifier.classify(filepath)` → inserts to pending queue
- Ignores: temp files (`.tmp`, `.crdownload`), system files

### `src/classifier.py`

Inputs: filepath
Outputs: `ClassificationResult(product, subfolder, confidence, source_rule)`

Logic:
1. Load `config/products.yaml` (product names, SKUs, aliases)
2. Match filename against product list (fuzzy match, case-insensitive)
3. Match file extension against type rules table (see PRD)
4. Match filename keywords (quote, spec, brief, instruction, BOM, render)
5. If multiple product matches: `confidence = LOW`, flag for manual review
6. If no product match: route to `unsorted/` queue with top-3 candidates

### `src/gmail_fetcher.py`

- Auth: OAuth2 via `google-auth-oauthlib`, token stored in `config/gmail_token.json` (gitignored)
- Search query: `has:attachment newer_than:{days}d` + product keyword filter
- For each matched message: download attachment to `staging/` temp dir
- Calls `classifier.classify()` on each → inserts to pending queue

### `src/queue.py`

- SQLite DB: `data/queue.db`
- Table: `pending_moves(id, source_path, dest_path, product, subfolder, confidence, source_rule, created_at, status)`
- Status values: `pending`, `approved`, `skipped`, `executed`, `failed`

### `src/review_cli.py`

Terminal UI (no framework — plain `input()` loop):

```
Pending moves (47 items):
[1]  APEX_render_v3.png          → Apex/Renderings/01-renders/          (HIGH)
[2]  2026-03-14_Hiba_quote.pdf   → Apex/_Docs/Quotes/                   (HIGH)
[3]  swell_ipad_cad_v4.sldprt    → Swell/solid/_CAD dev/                (HIGH)
[4]  unknown_bracket_specs.pdf   → ??? (LOW — candidates: Rise V Bracket, Universal EMV)

Commands: a=approve all  a10=approve next 10  s=skip  s3=skip 3  q=quit  ?=help
>
```

### `src/executor.py`

- Reads `approved` items from queue
- Creates destination folder if missing (with confirmation prompt)
- Moves file using `shutil.move()`
- Updates queue status → `executed` or `failed`
- Appends to `logs/moves.jsonl`: `{ts, source, dest, product, rule, status}`

### `src/auditor.py`

- Reads `config/products.yaml` for expected structure per product
- Walks `product line_23.10.19/`
- Compares actual subfolders against expected template
- Outputs `reports/audit_YYYY-MM-DD.md` with:
  - Per-product compliance table
  - Missing folder list
  - Files found at wrong level (e.g., PDFs at root)
  - Suggested `mkdir` commands for gaps

---

## Configuration

### `config/products.yaml`

```yaml
products:
  - name: Apex
    sku_pattern: "APX"
    aliases: ["apex", "APEX"]
    status: active
    type: product          # product | collection | accessory | archive
    variants:
      - name: "Apex iPad Pro 11 M4"
        sku: "11PAPX4B"
    expected_structure: standard  # standard | collection | minimal

  - name: Swell
    sku_pattern: "SWL"
    aliases: ["swell", "SWELL"]
    status: active
    type: product
    expected_structure: standard

  # ... 20 more products
```

### `config/rules.yaml`

File classification rules (extension → subfolder, keyword → subfolder).
Loaded by `classifier.py`.

### `.env` (gitignored)

```
GMAIL_CLIENT_ID=...
GMAIL_CLIENT_SECRET=...
MONDAY_API_TOKEN=...
DROPBOX_PRODUCT_LINE_PATH=C:\Users\OriShavit\Dropbox\Product Team\product line_23.10.19
DOWNLOADS_PATH=C:\Users\OriShavit\Downloads
```

---

## Integrations

### Gmail API
- **Auth:** OAuth2 with `gmail.readonly` scope (read + download attachments only)
- **Library:** `google-api-python-client` + `google-auth-oauthlib`
- **Rate limits:** 250 quota units/second — well within usage for daily sync
- **Token storage:** `config/gmail_token.json` (gitignored, refreshed automatically)

### Google Workspace CLI (optional, v2)
- `@googleworkspace/cli` npm package (released March 2026)
- MCP-native — can be used as an MCP server for Claude Code integration
- Use for Drive folder sync and broader Workspace automation in v2

### Monday.com (v2)
- **Library:** `@mondaydotcomorg/api` (npm) or direct GraphQL REST calls from Python
- **Use cases:** Create items for new products, attach file links to board items, update status columns
- **Auth:** Personal API token in `.env`

---

## Folder Structure (repo)

```
file-management-agent/
  agent.py                  # CLI entrypoint
  src/
    watcher.py
    classifier.py
    gmail_fetcher.py
    queue.py
    review_cli.py
    executor.py
    auditor.py
  config/
    products.yaml           # product list, SKUs, expected structure
    rules.yaml              # classification rules
    .gitignore              # secrets excluded
  data/
    queue.db                # SQLite pending queue (gitignored)
  staging/                  # temp download area for Gmail attachments (gitignored)
  logs/
    moves.jsonl             # append-only move log
  reports/                  # audit output (gitignored or committed)
  docs/
    MRD.md
    PRD.md
    Architecture.md
    Roadmap.md
  tests/
```

---

## Security & Privacy

- **Auth approach:** OAuth2 for Gmail (no password storage); Monday personal token in `.env`
- **Data handling:** Files never leave local machine except via approved moves; Gmail attachments downloaded to `staging/` and deleted after move
- **Secrets:** `.env` + `config/gmail_token.json` in `.gitignore` — never committed
- **Logs:** `moves.jsonl` contains only paths and metadata — no file content

---

## Observability

- **Logs:** `logs/moves.jsonl` (structured, append-only) — one entry per file moved
- **Audit reports:** `reports/audit_YYYY-MM-DD.md` — snapshot of folder compliance
- **Queue DB:** SQLite allows querying pending/executed/failed counts at any time
- **CLI output:** Color-coded confidence levels (HIGH/MEDIUM/LOW) in review session

---

## ADRs

- **ADR-001:** Python over Node.js for core agent — better `watchdog` + `googleapis` ecosystem; simpler for file operations
- **ADR-002:** SQLite for pending queue — zero-dependency, local, queryable, survives crashes
- **ADR-003:** Batch-approve terminal UI over GUI — faster for power user; avoids browser dependency
- **ADR-004:** `@googleworkspace/cli` deferred to v2 — OAuth setup for Gmail API sufficient for MVP; CLI adds Drive sync capability

---

## Roadmap Summary

| Phase | Scope |
|-------|-------|
| **v1 MVP** | Watch Downloads, classify, batch review, move executor, audit mode |
| **v1.1** | Gmail attachment sync |
| **v2** | Google Drive folder sync, Monday.com item linking |
| **v3** | Auto-move high-confidence files (opt-in), notification hooks |
