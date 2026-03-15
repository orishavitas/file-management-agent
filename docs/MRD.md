# MRD — File Management Agent

**Date:** 2026-03-15
**Status:** Draft
**Owner:** Ori Shavit

---

## Problem

Product Team files accumulate in an unsorted inbox (Downloads folder + Gmail attachments) with no systematic process to route them into the correct Dropbox product folder. The `product line_23.10.19` folder structure is partially standardized but 60% of products deviate from the template, making it hard to find files, track production status, or audit completeness. There is no bridge between Gmail (supplier communications + attachments), Google Drive, Monday.com task state, and the local Dropbox library.

---

## Opportunity

A lightweight automation agent can:
1. Watch the inbox, classify files by product/type, and propose sorted moves in batch
2. Enforce and audit folder structure against the standard template
3. Sync Gmail attachments and Drive files into the local library
4. Surface missing files and flag structural gaps automatically

---

## Users

| User | Context |
|------|---------|
| **Ori (primary)** | Product Team lead — reviews proposals, bulk-approves moves |
| **Future: team members** | Anyone dropping files into Downloads or sending attachments |

---

## Market Context

No off-the-shelf tool handles the specific combination of:
- CAD files + PDFs + images → product-named Dropbox folders
- Gmail attachment extraction → local library sync
- Monday.com item attachment mirroring
- Batch-approve UX (collect → list → approve N at a time)

Custom agent is the right approach.

---

## Goals (prioritized)

1. **G1 — Sort inbox** — Route unsorted Downloads + Gmail attachments into correct product folders with human review
2. **G2 — Audit structure** — Detect products missing standard template folders; report gaps
3. **G3 — Maintenance process** — Define and enforce rules for production files, quotes, briefs/specs
4. **G4 — Sync agent** — Gmail → local + Drive → local + Monday attachment mirror

---

## Success Metrics

- Time to process inbox drops from ~manual hours to <5 min review session
- Zero files older than 7 days in Downloads that belong in a product folder
- All active products have at least `Production/`, `_Docs/Quotes/`, `_Assets/Brief _PRD/` populated
- Monday items for active products have matching local file links

---

## Constraints

- Files must **never move without human approval** (batch approve is fine, auto-move is not)
- Must work on Windows 11 with Dropbox local sync enabled
- No new SaaS subscriptions — use tools already in stack (Gmail, Drive, Monday, Dropbox)
- Secrets (API tokens) stored locally, never committed to repo
