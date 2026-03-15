# PRD — File Management Agent

**Date:** 2026-03-15
**Status:** Draft
**Ref:** MRD.md

---

## MVP Statement

A local Python agent that watches the Downloads inbox and Gmail attachments, classifies files by product and type, presents a batch-approvable list of proposed moves, and executes approved moves into the correct `product line_23.10.19` subfolder.

---

## In-Scope (MVP)

- [ ] Watch `Downloads/` for new files; classify by product name and file type
- [ ] Fetch unread Gmail attachments matching product/supplier keywords
- [ ] Present pending moves as a numbered list; support approve-1 / approve-10 / approve-all
- [ ] Execute approved moves into correct Dropbox product folder and subfolder
- [ ] Write a move log (`logs/moves.jsonl`)
- [ ] Run a folder audit against the standard template; output gap report
- [ ] CLI entrypoint: `python agent.py [watch|audit|sync|review]`

## Out-of-Scope (explicit)

- Auto-move without human approval (deferred to v2)
- Google Drive → local sync (v2)
- Monday.com file attachment mirroring (v2)
- Renaming or versioning files (v2)
- Multi-user / team mode (future)
- Web UI (future)

---

## Users / Personas

- **Primary:** Ori — reviews proposals once or twice a day, bulk-approves batches of 10-50 moves
- **Secondary:** Any team member who drops files into Downloads

---

## Core User Journeys

1. **Daily inbox clear:**
   - New files land in Downloads or Gmail
   - Agent classifies them → shows list: `[1] APEX_render_v3.png → Apex/Renderings/01-renders/`
   - Ori types `a10` (approve next 10) or `a` (approve all) → files move → log written

2. **Weekly structure audit:**
   - Ori runs `python agent.py audit`
   - Gets report: which products are missing `Production/`, `_Docs/Quotes/`, `_Assets/Brief _PRD/`
   - Can create missing folders automatically (with confirmation)

3. **Gmail attachment sync:**
   - Ori runs `python agent.py sync --source gmail --days 7`
   - Agent searches Gmail for emails with attachments matching known product names
   - Proposes: `[1] "RE: Apex quote from Hiba.pdf" → Apex/_Docs/Quotes/`
   - Batch-approve flow same as inbox clear

---

## Functional Requirements

- **FR-001 — File watcher:** Monitor `C:\Users\OriShavit\Downloads\` for file creation events (Python `watchdog`)
- **FR-002 — Classifier:** Match filename + extension against product name list + file-type rules → suggest destination folder
- **FR-003 — Gmail fetch:** Use Gmail API to list recent messages with attachments; download to temp staging area
- **FR-004 — Batch review UI:** Terminal UI showing pending moves with index numbers; commands: `a` (all), `a<N>` (next N), `s<N>` (skip N), `q` (quit)
- **FR-005 — Move executor:** Move files from source to destination; write `logs/moves.jsonl` entry per move
- **FR-006 — Audit mode:** Walk `product line_23.10.19/`; compare each product folder against expected template subfolders; output gap report
- **FR-007 — Config:** `config/products.yaml` — list of product names, SKUs, aliases, expected folder structure
- **FR-008 — Dry-run flag:** `--dry-run` shows what would happen without moving anything

## Non-Functional Requirements

- **NFR-Performance:** Classify 100 files in <2 seconds
- **NFR-Security:** API tokens in `.env` (gitignored); no tokens in logs or output
- **NFR-Reliability:** If a move fails (locked file, missing destination), skip and log error — never crash the batch
- **NFR-Portability:** Runs on Windows 11 with Python 3.11+; no Docker required for MVP

---

## File Classification Rules

### By File Type → Subfolder

| Extension | Default subfolder |
|-----------|------------------|
| `.sldprt`, `.sldasm`, `.step`, `.x_t`, `.3mf` | `solid/_CAD dev/` |
| `.bip` (Keyshot) | `Renderings/Key Files/` |
| `.png`, `.jpg`, `.jpeg`, `.tiff` | `Renderings/01-renders/` OR `_Pics n Movies/01/` (by keyword) |
| `.pdf` (quote keyword) | `_Docs/Quotes/` |
| `.pdf` (spec/brief keyword) | `_Assets/Brief _PRD/` |
| `.pdf` (instruction keyword) | `_Press/Instructions/` |
| `.pdf` (BOM keyword) | `_Docs/BOM/` |
| `.xlsx`, `.csv` | `_Docs/` |
| `.pptx`, `.key` | `_Press/presentations/` |

### By Filename Keyword → Product Folder

- Filename contains product name or SKU → route to that product folder
- Multiple matches → flag for manual disambiguation
- No match → queue in `unsorted/` with suggested candidates

---

## Standard Template (reference)

```
[Product]/
  Production/
    Box info/
    Specs/
  Renderings/
    01-renders/
    Grafics for renders/
    Key Files/
  solid/
    _CAD dev/
    _Electronics/
    _Support Models/
  _Assets/
    Brief _PRD/
    Mail/
    Research/
    Tech info/
  _Docs/
    BOM/
    pricing for vendor/
    Quotes/
  _Pics n Movies/
    01/
  _Press/
    Instructions/
    logo + graphics/
    presentations/
    product page/
```

---

## Maintenance Process Rules

### Production Files
- Every product must have `Production/Specs/` populated before status = "In Production"
- CAD files: versioned as `productname_V##_DD.MM.YY.sldprt`
- Box info: packaging dimensions PDF required before shipment

### Quotes
- All quotes go in `[Product]/_Docs/Quotes/`
- Naming: `YYYY-MM-DD_[Supplier]_[ProductSKU]_quote.pdf`
- No quotes older than 6 months without a "superseded" flag in filename

### Product Briefs / Specs / Instructions
- Briefs: `[Product]/_Assets/Brief _PRD/` — one active brief per product
- Instructions: also mirrored in `_Instruction Manuals/[Product]/`
- BOMs: `[Product]/_Docs/BOM/` AND `_Products BOM/[Product]/`

---

## Success Criteria (Definition of Done for MVP)

- [ ] `python agent.py watch` detects new files in Downloads and classifies them
- [ ] `python agent.py review` shows pending list with batch-approve commands
- [ ] `python agent.py audit` outputs gap report for all 22 products
- [ ] `python agent.py sync --source gmail` fetches and classifies Gmail attachments
- [ ] Move log written correctly; dry-run mode works
- [ ] No API tokens exposed in any output or log

---

## Open Questions

- Q1: Should the agent also watch a shared Google Drive folder as an additional inbox?
- Q2: For products that are "collections" (Accessories, Stands), should audit rules be different?
- Q3: Monday.com integration priority — link files to board items, or just attachment mirror?
