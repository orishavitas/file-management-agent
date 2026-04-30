# Product Line Structure Analysis & SOP

**Source:** `Dropbox/Product Team/product line_23.10.19`
**Analyst:** File Management Agent
**Date:** 2026-04-30
**Status:** Governing SOP (v1) — implementable rules for autonomous filing

---

## 1. Current Structure Patterns

### 1.1 The canonical 7-folder layout (de facto standard)

Across the entire archive, the dominant per-product / per-SKU folder template is:

```
<Product or SKU>/
├── Production/          # tooling drops, REV folders, supplier files, Specs, Box info
├── Renderings/          # 01-renders, "Grafics for renders", Key Files
├── _Assets/             # Brief _PRD, Mail, Research, Tech info
├── _Docs/               # BOM, Quotes, "pricing for vendor"
├── _Pics n Movies/      # photos, video, "01"
├── _Press/              # Instructions, "logo + graphics", presentations, product page
└── solid/               # _CAD dev, _Electronics, _Support Models
```

This template appears verbatim on roughly 90% of the leaf product/SKU folders in the source. The literal template lives at root: `_Project name_template/`. Where it appears alongside a `_Project Name (example)/` reference (in `Stands/`, `_Products BOM/`), the template is being used as a creation seed. This template is the foundation of the SOP. Any deviation is drift to be corrected, not a new local convention.

### 1.2 Two organizational tiers exist

**Pattern A — Flat single product (no SKUs).** The product folder itself holds the 7-folder template directly. Examples: `10 port - 200 watt`, `Charge station_LVSUN`, `Plus hub`, `Universal EMV bracket`, `Solution overview renders`, `_Project name_template`.

**Pattern B — Per-SKU nested.** The product folder is a *family* container; each child folder is a SKU and *that* SKU folder holds the 7-folder template. Examples: `Apex/`, `Cling/`, `Cling 2/`, `Edge Band/`, `Ledges/`, `Locks/`, `Mac mini/`, `Mac studio/`, `Rise V Bracket/`, `Stands/`, `Swell/`, `Tabit/`, `Verifone/`, `customized for companies/`, `Accessories/`.

Pattern B is correct for any product line that ships in multiple device-fit variants. Pattern A is correct only for products with a single SKU.

### 1.3 Best-in-class examples (use as SOP reference)

These folders are the cleanest exemplars and should be cited as the gold standard:

- **`Apex/Apex iPad pro 11 - M4 2024 (11PAPX4B)/`** — clean Pattern B SKU, name follows `Product device variant year (SKUCODE)`, all 7 template folders present, no clutter at SKU root.
- **`Apex/Apex iPad pro 13 - M4 2024 (13PAPX4B)/`** — same.
- **`Ledges/Macbook Air 13.3 2021 ledge (MBALDG03)/`** — clean SKU with embedded SKU code in parentheses.
- **`Cling 2/Cling Standard (UCLGVWMB_UCLGVWMW)/`** — handles a multi-color SKU pair correctly via `_`-joined codes.
- **`Rise V Bracket/Rise V Bracket iPad Pro (2nd, 12.9'') 2017 (CVPA104B)/`** — clean despite punctuation in the device descriptor.
- **`_Project name_template/`** at root — preserved as the canonical template source.

### 1.4 Worst offenders (highest restructuring debt)

- **`Apex/`** — most chaotic top-level. Contains: temp/duplicate folders (`01Apex ipad pro 11 TEMP-not to use`, `Apex - ipad pro 13 TEMP-not to use`), per-SKU folders, a dated bundle folder (`2025-01-19 APEX-SWELL 5 projects...`), a parallel `production files for HIBA/` tree (16 SKU sub-folders), nested QA, lowercase one-off folders (`foam bumper`, `making sense`, `pres`, `pics and movies`), and `_01 - common files/`. Multiple sources of truth for the same SKUs.
- **`Verifone/`** — clean Pattern B SKUs mixed with date-stamped working folders (`Verifone 02.04.19`, `verifone stand 10.05.18`), free-floating concept folders, and a `Devices/` reference folder (probably belongs in `Tablets/` shared resources).
- **`Tabit/`** — mix of Pattern B SKUs with WeTransfer dumps (`wetransfer_tabit-eu-us-mini-5-tpu-covers_2025-04-02_0923`), Google Takeout dumps (`TABIT files for Veronica/TABIT-20250127T073436Z-001`), legacy non-template subfolders (`Tabit (from Tomer)` with its own `KeyShot/`, `LOGO/`, `Power Point/`, etc.), and loose root files.
- **`Tablets/`** — reference assets directory. Many entries are just tablet name folders with no content; some have the 7-folder template incorrectly applied (a tablet model is not a Compulocks product). Naming is wildly inconsistent: `Ipad Air 11`, `iPad air 5th gen`, `ipad air 4th gen`, `ipad pro 11 inch 5th gen`, `ipad pro 11 not official`. Casing/spacing/parenthetical conventions all collide.
- **`Stands/`** — broadly Pattern B but with sub-family containers (`3-Dots`, `Reach arm`, `Rise (TCDP0) Updated 13.11.19`, `Rise 2.0`, `Rise Freedom`, `Rugged Tablet Holder`, `Swivel plate`) that introduce a third nesting tier inconsistently. Some have the 7-folder template, some are flat groupings.
- **`MADA (temp)/`** — single child `MDA/` with 16 ad-hoc subfolders, none matching the template. The "(temp)" in the name is itself a smell.
- **`POWER MOVE/`** — three children, mostly template-conformant, but `Lift/` adds a non-canonical `kEY FILES` (sic) folder.

---

## 2. Naming Convention Observations

### 2.1 SKU folder naming

The dominant pattern is:

```
<ProductLine> <DeviceFamily> <Size> [<Generation>] [<Year>] (<SKUCODE>)
```

Confirmed instances:
- `Apex iPad pro 11 - M4 2024 (11PAPX4B)`
- `Apex galaxy tab A9 2023 (87GAPX9B)`
- `Macbook Air 13.3 2021 ledge (MBALDG03)`
- `Edge Band Galaxy Tab A 10.1 (2019)` — year in parens *instead of* SKU; lower quality
- `Adhesive Base 6inch (TCDP6AB)`

Variants seen in the wild (drift to fix):
- Underscore separator in family: `Edge Band_Ipad Mini`, `Swell_iPad 12.9 (2023)` — should be space.
- Hyphen-joined family-device: `Edge band -Galaxy Tab A7 (2020)` — extra space and inconsistent dash.
- Multi-color SKU: `Cling Standard (UCLGVWMB_UCLGVWMW)` — `_` join is fine for two-color pairs; document this.
- Production-line per-SKU folders use a hyphen-suffix variant: `109GAPX-B`, `11PAPX4-C`, `87GAPX9-C`. The hyphen distinguishes the *revision letter* from the *color letter*. SKU-folder names use the un-hyphenated form (`87GAPX9B`); production sub-folders use the hyphenated form (`87GAPX9-C`). Both are intentional and serve different purposes — keep both, document the distinction.

### 2.2 Subfolder naming (inside the 7-folder template)

Consistent across the archive:
- `Production`, `Renderings`, `_Assets`, `_Docs`, `_Pics n Movies`, `_Press`, `solid` — leading-underscore convention is real. Preserve it.
- `solid/` is intentionally lowercase (legacy, but uniform). Do not rename to `Solid`.
- `_Pics n Movies` — the literal "n" with spaces, not "and" or "&".

Inconsistencies to fix:
- `Renderings/` vs `Renders/` — `Renderings` wins (Solution overview renders is the lone outlier).
- `01-renders` vs `01-Renders` vs `01_renders` vs `Renders` inside `Renderings/` — pick `01-renders` (lowercase).
- `Grafics for renders` (typo of "Graphics") — agent should treat both spellings as the same target. Rename in a sweep, not per-file.
- `Key Files` vs `Key File` vs `kEY FILES` (sic, in `POWER MOVE/Lift/`) — canonical is `Key Files`.
- `Brief _PRD` — odd internal space; consistent across the archive. Keep.
- `pricing for vendor` (lowercase) vs `Quotes` (titlecase) — both consistent in their own spelling. Keep.
- `_CAD dev` — mixed case is uniform. Keep.

### 2.3 Typos / duplicates / red flags found

| Issue | Location | Action |
|---|---|---|
| `Grafics for renders` (typo) | every product `Renderings/` | rename to `Graphics for renders` in a one-shot sweep |
| `kEY FILES` | `POWER MOVE/Lift/` | rename to `Key Files` |
| `01Apex ipad pro 11 TEMP-not to use`, `Apex - ipad pro 13 TEMP-not to use` | `Apex/` | move to `_archive/` (do not delete without human OK) |
| `Apex iPad 10.9 10th gen 2023 (209IAPXB) (OLD) - Replaced with 209APX)` | `Apex/` | rename → drop `(OLD) - Replaced...` and move to `_archive/`; new SKU is `Apex iPad 10.9,11 - 10th, 11th gen (209APXBW)` |
| `MADA (temp)` | root | drop "(temp)"; restructure children into 7-folder template or move to `_archive/` |
| `(EOL)` suffix | `Stands/Fixed 45Deg stand (101B)(EOL)`, `Ledges/One Part MacBook Air's...(EOL)`, `Tabit/Tabit 4.0-EU(NO EMV)(EOL)`, `keyboard tray/surface tray-keyboard tray(EOL)` | EOL is meaningful — keep, document as a recognized status suffix |
| `(custom)` / `(CUSTOM)` casing split | `Swell/Swell_7320SWLW (CUSTOM)`, `Swell/Swell_samsung tab S8 ultra (2023)(custom)` | canonicalize to `(CUSTOM)` |
| `differnce` typo | `Edge Band/the differnce betwen Tab A10.1 VS Ipad 10.2` | rename or delete (notes file masquerading as folder) |
| `Schedule_V4.xlsx`, `LIFT.rar`, `POWER ADD IN.rar` at root | `product line_23.10.19/` root | move to `_archive/` |
| `desktop.ini` | root | ignore (Windows artifact) |
| `New folder`, `New folder (2)` | `Plus hub/Renderings/`, `Tablets/`, `_Docs & Tamplates/screens/`, `_Instruction Manuals/` | red-flag, require human triage |
| `_Docs & Tamplates` (typo of "Templates") | root shared | rename to `_Docs & Templates` |
| `_Competetores_reserch` (double typo) | root shared | rename to `_Competitors_research` |
| Hebrew folder names (`חפיפה`, `תיקי עבודות 10.01.22`) | `_Docs & Tamplates/` | preserve; flag for owner review |
| Invisible left-to-right marks | `‏‏Swell_surface pro 8+9(2023)` (U+200F prefix) | strip in a rename pass |
| Trailing spaces | `Macbook pro 16 2021 ledge (MBPR16LDG02 )`, `Edge band_Ipad mini 6(BNDIPMN6 )(2021)` | strip |
| Spelling: `Spotligth_Rukko_in wall`, `Wallmart`, `selfs servie kiosk`, `Consept` | `customized for companies/` | flag, do not auto-rename (these may be customer-facing project names) |

---

## 3. Structural Gaps

### 3.1 Products with incomplete templates

| Product | Missing | Note |
|---|---|---|
| `keyboard tray/surface tray-keyboard tray(EOL)` | `Renderings/`, `_Assets/`, `solid/` | EOL — leave as-is |
| `Tabit/Tabit (from Tomer)` | does not use template at all | legacy import; flatten or archive |
| `Tabit/OTC` | uses `CAD/`, `presentations/`, `renderings/`, `solid/` (4-folder ad hoc) | normalize to template |
| `Apex/2025-01-19 APEX-SWELL 5 projects...` | dated bundle, no template | this is a *delivery snapshot*, not a product. Move to `_deliveries/` or `_archive/` |
| `Verifone/Verifone 02.04.19` | partial template (missing `Production`, `solid`) plus extra device sub-folders | dated working folder; archive |
| `MADA (temp)/MDA` | no template | full restructure required |
| `POWER MOVE/Accessories` | no template | wrap PMVK01 into a SKU folder with template |
| `Stands/3-Dots` | sub-family with 5 device variants, none templated | promote each to a templated SKU |
| `Stands/Reach arm` | sub-family with 4 children, no templates | promote each to templated SKU |
| `Stands/Free standing Base`, `Stands/Tabit counter stand` | empty/single-folder | flag |
| `Locks/general info` | bare folder under product line | move to `Locks/_common/` |

### 3.2 Files at wrong levels

- Loose files at product roots (counts from source): `Apex` (3), `Edge Band` (3), `Ledges` (5), `MADA (temp)` (1), `Stands` (4), `Swell` (2), `Tabit` (5), `Universal EMV bracket` (1), `Verifone` (3), `Tablets` (6), `_Docs & Tamplates` (2), `_Instruction Manuals` (2), `_Keyshot Master Files` (10), `_Products BOM` (2). All loose files should sit inside a SKU's `_Docs/` (or product-level `_common/`), never at the family root.
- `Apex/file naming system`, `Apex/foam bumper`, `Apex/making sense`, `Apex/pres` — appear to be notes/working folders. Either belong in `Apex/_common/` or `_archive/`.

### 3.3 Filing-rules vs Dropbox naming mismatches (likely)

The repository's `config/filing-rules.yaml` uses canonical product names (Apex, Swell, Cling, etc.). The Dropbox tree has these gotchas the matcher must handle:

- `Cling` and `Cling 2` are siblings — the matcher must not collapse them. `Cling 2/` is the current generation; `Cling/` holds older SKUs.
- `Swell` exists as a top-level *and* as Apex SKU children inside `Apex/2025-01-19 APEX-SWELL.../` and `Apex/production files for HIBA/11GSWL9-B/`. SKU code `GSWL`/`SWL` indicates Swell — the matcher must route these to `Swell/`, not `Apex/`, even though the path contains "Apex".
- `Edge Band/` and `Edge band -...` (lowercase b) coexist as sibling SKUs in the same product folder — case-insensitive matching required.
- `MADA (temp)` likely corresponds to a "MADA" product line entry; the parens-suffix should be stripped in matching.
- `keyboard tray/` (lowercase k) — case-insensitive product-name match.
- `POWER MOVE` is uppercase; rules likely have `Power Move`.
- `Mac mini`, `Mac studio` — title-style; match case-insensitively.

---

## 4. Proposed SOP — Standard Folder Structure

This is the canonical structure the agent enforces and migrates toward.

### 4.1 Top-level layout

```
product line/
├── <ProductLine>/                  # one folder per product line in filing-rules.yaml
├── _shared/                        # consolidates today's scattered shared dirs
│   ├── Accessories/
│   ├── Tablets/                    # device reference assets (CAD, textures)
│   ├── _Drawings/
│   ├── _Instruction Manuals/
│   ├── _Products BOM/
│   ├── _Keyshot Master Files/
│   ├── _Docs & Templates/          # renamed from "_Docs & Tamplates"
│   ├── _Competitors_research/      # renamed from "_Competetores_reserch"
│   └── Solution overview renders/
├── _Project name_template/         # untouched canonical template
├── _archive/                       # EOL, "TEMP", dated snapshots, .rar bundles
└── _deliveries/                    # dated client/factory drops (e.g. "2025-01-19 APEX-SWELL...")
```

Loose files at the absolute root (`desktop.ini`, `*.rar`, schedule spreadsheets) → `_archive/`.

### 4.2 Product line folder (Pattern B — multi-SKU, default)

```
<ProductLine>/                      # e.g. Apex/, Cling 2/, Edge Band/, Stands/
├── _common/                        # files shared across all SKUs in the line
│   ├── Brief _PRD/
│   ├── Quotes/                     # line-level quotes (e.g. "Protua quotes 2026")
│   ├── Research/
│   ├── _inbox/                     # agent landing zone (see 6.3)
│   └── Misc/                       # working notes, drafts (replaces "making sense", "pres", etc.)
├── _production-batches/            # supplier drop folders organized by batch
│   └── <YYYY-MM-DD>_<vendor>/      # e.g. "2025-01-19_Hiba"; replaces "production files for HIBA/"
├── <SKU folder 1>/                 # 7-folder template (see 4.4)
├── <SKU folder 2>/
└── ...
```

Use Pattern B if the line has 2+ SKUs *or* is expected to grow to 2+ SKUs. Default is Pattern B.

### 4.3 Product line folder (Pattern A — single SKU)

Only when the line has exactly one SKU and is unlikely to gain more (e.g. `10 port - 200 watt`, `Plus hub`, `Universal EMV bracket`). The 7-folder template lives directly at the product-line folder root.

### 4.4 SKU folder (the 7-folder template)

```
<ProductName Device Year (SKUCODE)>/
├── Production/
│   ├── Specs/
│   ├── Box info/
│   ├── REV_<letter>/               # one per revision
│   └── <vendor drop folders>/      # e.g. "2024-08-15_Glenn"
├── Renderings/
│   ├── 01-renders/
│   ├── Graphics for renders/       # canonicalized (was "Grafics")
│   └── Key Files/
├── _Assets/
│   ├── Brief _PRD/
│   ├── Mail/
│   ├── Research/
│   └── Tech info/
├── _Docs/
│   ├── BOM/
│   ├── Quotes/
│   └── pricing for vendor/
├── _Pics n Movies/
│   └── 01/                         # batch numbering: 01, 02, 03...
├── _Press/
│   ├── Instructions/
│   ├── logo + graphics/
│   ├── presentations/
│   └── product page/
└── solid/                          # lowercase preserved
    ├── _CAD dev/
    ├── _Electronics/
    └── _Support Models/
```

### 4.5 Naming rules (machine-checkable)

**SKU folder name regex (target form):**
```
^[A-Z][A-Za-z0-9 .,'/+\-]+ \([A-Z0-9_\-]+\)$
```

Components:
- **Casing:** Title Case for the human-readable portion. Lowercase device descriptors (`ipad`, `galaxy tab`) are tolerated for now (too pervasive to fix in one pass) but the agent should warn.
- **Separator:** single space. Not `_`, not multiple spaces.
- **Year (when used):** four digits, in the human-readable portion (`... 2024 ...`), not in parens.
- **SKU code:** in trailing parens, `(<CODE>)`. Uppercase. Multi-color/multi-variant pairs join with `_`: `(UCLGVWMB_UCLGVWMW)`.
- **Status suffixes (allowed, in their own parens after SKU code):** `(EOL)`, `(CUSTOM)`, `(OLD)`. Nothing else without owner approval.
- **Disallowed in folder names:** trailing spaces, bidi/LTR marks (U+200E, U+200F), `TEMP`, `temp`, `(not to use)`, `New folder`, `New folder (2)`.

**Subfolder names (literal, case-sensitive):**
```
Production
Renderings
_Assets
_Docs
_Pics n Movies
_Press
solid
```

The agent rejects any leaf SKU folder whose immediate children are not exactly this set (extras allowed only if listed in 4.4 sub-children; missing folders auto-created on demand).

### 4.6 What lives at product root vs SKU level

**Product root (`_common/` only — never directly at root):**
- Cross-SKU brief, PRD, line-wide research.
- Line-wide vendor quotes (e.g. "Protua quotes 2026").
- Logo and graphic assets shared across all SKUs in the line (when not already in `_shared/`).
- Working notes, drafts, "making sense" files (in `_common/Misc/`).

**SKU folder:**
- Anything tied to a specific device-fit SKU.
- Per-SKU production files, renders, BOMs, quotes, spec sheets.
- Per-SKU instructions, product-page assets, photos.

**Hard rule:** no loose files at any product-line folder root or at any SKU folder root. Files at root are an automatic red flag.

---

## 5. Migration Priorities

Ranked highest-pain → lowest-pain.

### Tier 1 — restructure now (high traffic, high disorder)

1. **`Apex/`** — flatten temp/duplicate folders into `_archive/`, fold `production files for HIBA/` children into each matching SKU's `Production/` (or relocate to `_production-batches/2025-01_Hiba/`), move `2025-01-19 APEX-SWELL.../` to `_deliveries/`, move `_01 - common files/` → `_common/`, kill loose files, fix `(OLD)` suffix.
2. **`Verifone/`** — archive dated working folders (`Verifone 02.04.19`, `verifone stand 10.05.18`), move `Devices/` → `_shared/Tablets/Verifone/`, normalize concept folders to template or archive.
3. **`Tabit/`** — archive WeTransfer/Takeout dumps and `Tabit (from Tomer)/`, normalize `OTC/` to template, kill loose files.
4. **`Stands/`** — promote sub-families (`3-Dots`, `Reach arm`, `Rise (TCDP0)`, `Rise 2.0`, `Rise Freedom`, `Rugged Tablet Holder`, `Swivel plate`) to either templated SKUs or formally documented sub-product-lines with their own `_common/`. Largest single-folder cleanup.

### Tier 2 — scheduled cleanup (well-formed but cluttered)

5. **`Tablets/`** (shared) — dedupe, normalize device names to a single canonical form, strip the inappropriate 7-folder template from device-reference entries (a tablet model is not a product).
6. **`Edge Band/`** — fix underscore/hyphen drift in SKU names, normalize `Edge band -...` → `Edge Band ...`.
7. **`MADA (temp)/`** — restructure or archive entirely.
8. **`Swell/`** — small folder, mostly clean; just normalize `(CUSTOM)` casing and absorb `01 - common files/` → `_common/`.
9. **`customized for companies/`** — already mostly templated; just fix typos in customer names where confirmed safe.

### Tier 3 — leave as-is for now

`10 port - 200 watt`, `Charge station_LVSUN`, `Plus hub`, `Universal EMV bracket`, `Solution overview renders`, `Mac mini`, `Mac studio`, `Rise V Bracket`, `Cling`, `Cling 2`, `Locks`, `POWER MOVE`, `Ledges`, `keyboard tray`, `Accessories` — already template-conformant or near-conformant. Apply the agent's machine-checks to flag drift; do not bulk-restructure.

### Suggested order of operations

1. **Read-only audit pass** — agent walks the tree, emits a violations report (no moves). Owner reviews.
2. **Typo sweep** — single PR-style operation: `Grafics → Graphics`, `Tamplates → Templates`, `Competetores_reserch → Competitors_research`, `kEY FILES → Key Files`, strip bidi marks and trailing spaces.
3. **Archive sweep** — move all `*TEMP*`, `(OLD)`, dated working folders, .rar bundles, and root-level loose files to `_archive/` and `_deliveries/`.
4. **Apex / Verifone / Tabit / Stands** Tier 1 restructure, one product line per session, owner-confirmed.
5. **Tier 2** restructures on a slower cadence.
6. **Steady state** — agent enforces SOP on every new file, never bulk-restructures again.

---

## 6. Automated Enforcement Recommendations

### 6.1 What the agent can machine-check (red-flag automatically)

These are pure structural checks. Implement in the classifier/validator layer.

| Check | Severity | Action |
|---|---|---|
| File at product-line folder root (not inside `_common/` or a SKU) | error | quarantine to `_common/_inbox/` |
| File at SKU folder root (not inside one of the 7 template folders) | error | quarantine to SKU's `_Docs/_inbox/` |
| SKU folder missing one of the 7 template subfolders | warning | auto-create empty subfolder |
| SKU folder with an extra subfolder not in the allowed set | warning | flag for human review |
| Folder name contains `TEMP`, `temp`, `not to use`, `New folder` | error | block; require rename before filing |
| Folder name has trailing whitespace or bidi marks | error | auto-strip |
| Folder name contains `(OLD)` | warning | flag for archive move |
| `Grafics` in any path | error | rewrite to `Graphics` (typo sweep) |
| `Tamplates`, `Competetores`, `reserch` | error | rewrite to corrected spelling |
| `Renders/` (vs `Renderings/`) at SKU level | error | rename to `Renderings` |
| `kEY FILES` | error | rename to `Key Files` |
| Loose `.rar`, `.zip` named like a Takeout/WeTransfer dump (`*-001`, `wetransfer_*`, `*-YYYYMMDDTHHMMSSZ-*`) | warning | route to `_archive/` |
| `desktop.ini`, `Thumbs.db`, `.DS_Store` | info | always ignore |
| SKU code in folder name does not match SKU code embedded in any contained CAD/BOM filename | warning | flag for human |
| Same SKU code appears in two different product-line folders | error | duplicate-routing alert |

### 6.2 What requires human judgment (do not auto-act)

- Whether a "TEMP" folder is genuinely abandonable or contains in-flight work.
- Whether a customer-named folder typo (`Wallmart`, `Spotligth`) is the customer's actual brand or our mistake.
- Whether a device-reference folder (in `Tablets/`) should keep an erroneously-applied 7-folder template (might contain real CAD work).
- Promotion of a sub-family (e.g. `Stands/Rise Freedom/`) to a sub-product-line vs collapsing into individual SKUs.
- Distinguishing `Cling/` from `Cling 2/` for new files — agent must ask.
- Hebrew or non-Latin folder names — preserve; never auto-rename.
- Dated working folders (`Verifone 02.04.19`) — could be historically meaningful; archive instead of delete.

### 6.3 Routing strategy given SKU-layer complexity

**Recommended landing zone: `<ProductLine>/_common/_inbox/`** — *not* per-SKU.

Rationale:
- Most incoming files identify the product line confidently (from email subject, sender, attached BOM filename, etc.) but identify the *exact SKU* only weakly. Filing to the wrong SKU is far worse than filing to a known landing zone.
- A landing zone gives a human (or the learning loop) a single place to triage and confirm SKU before final placement.
- `_common/_inbox/` is invisible to product-folder navigation if named with the leading underscore; it does not pollute the SKU view.

**Routing decision tree (agent logic):**

```
1. Match product line from filing-rules.yaml (case-insensitive, alias-aware,
   handle "Cling" vs "Cling 2" disambiguation, MADA/(temp) stripping).
   - confidence ≥ 0.90 → continue
   - confidence < 0.90 → route to global "_unsorted/" with a reason

2. Try to match a specific SKU within that product line:
   a. Exact SKU code match in filename or email body → high confidence
   b. Device-fit phrase match (e.g. "iPad Pro 11 M4 2024") → medium confidence
   c. No SKU signal → low confidence

   - SKU confidence ≥ 0.85 AND file is clearly a production/CAD/BOM artifact
     → route to <SKU>/<inferred subfolder>/
   - SKU confidence ≥ 0.85 BUT subfolder ambiguous
     → route to <SKU>/_Docs/_inbox/
   - SKU confidence < 0.85
     → route to <ProductLine>/_common/_inbox/

3. Subfolder inference within a SKU (when SKU is confident):
   - .step, .stp, .sldprt, .sldasm, .x_t, .igs → solid/_CAD dev/
   - .png, .jpg, .tiff in render context, .ksp → Renderings/
   - .mp4, .mov, .heic, photo-named files → _Pics n Movies/01/
   - BOM, "BOM" in filename → _Docs/BOM/
   - "quote" / "quotation" / "qoute" (sic) → _Docs/Quotes/
   - "spec" / spec sheet → Production/Specs/
   - "instruction" / "manual" → _Press/Instructions/
   - "PRD" / "brief" → _Assets/Brief _PRD/
   - everything else with a SKU match → SKU/_Docs/_inbox/
```

**Never route to:**
- Product-line root directly (always go through `_common/_inbox/` or a SKU).
- A SKU's `Production/REV_*` folder automatically (revisions are a human decision).
- Anything inside `_archive/` or `_deliveries/` (those are owner-managed).

### 6.4 Confidence calibration

Wire the existing learning core to this SOP:
- Every successful manual correction from `_inbox/` → final location is a training signal.
- Per-product-line confidence thresholds, not global — `Apex` will train fast (high volume), `Mac studio` will stay conservative (low volume).
- The learning store (`data/learning.db`) should record (sender, subject-pattern, filename-pattern) → (product line, SKU) mappings observed in human corrections, then promote to high-confidence routing once seen N≥3 times with no contradicting correction.

---

## Appendix — Concrete rule set the agent can load

Implementers can lift these directly into `config/filing-rules.yaml` extensions or a new `config/structure-sop.yaml`:

```yaml
sop_version: 1
template:
  required_subfolders: [Production, Renderings, _Assets, _Docs, _Pics n Movies, _Press, solid]
  template_seed_path: "_Project name_template/"

naming:
  sku_folder_regex: '^[A-Z][A-Za-z0-9 .,''/+\-]+ \([A-Z0-9_\-]+\)$'
  forbidden_substrings: [TEMP, "not to use", "New folder", "New folder (2)"]
  allowed_status_suffixes: ["(EOL)", "(CUSTOM)", "(OLD)"]
  strip_chars: ["‎", "‏"]
  trim_trailing_whitespace: true

typo_rewrites:
  Grafics: Graphics
  Tamplates: Templates
  Competetores: Competitors
  reserch: research
  "kEY FILES": "Key Files"

case_insensitive_matches:
  - keyboard tray
  - POWER MOVE
  - Mac mini
  - Mac studio

product_line_aliases:
  "MADA (temp)": MADA
  "Cling": Cling-legacy
  "Cling 2": Cling

routing:
  landing_zone: "<ProductLine>/_common/_inbox/"
  global_unsorted: "_unsorted/"
  sku_confidence_threshold: 0.85
  product_line_confidence_threshold: 0.90

ignored_files: [desktop.ini, Thumbs.db, .DS_Store]

archive_targets:
  status_suffixes: ["(OLD)"]
  patterns:
    - "*TEMP*"
    - "wetransfer_*"
    - "*-[0-9]{8}T[0-9]{6}Z-*"
  archive_root: "_archive/"
  deliveries_root: "_deliveries/"

extension_routing:
  "solid/_CAD dev/": [.step, .stp, .sldprt, .sldasm, .x_t, .igs, .iges]
  "Renderings/": [.ksp, .bip]
  "_Pics n Movies/01/": [.mp4, .mov, .heic]

filename_keyword_routing:
  "_Docs/BOM/": [BOM, "bill of materials"]
  "_Docs/Quotes/": [quote, quotation, qoute]   # qoute typo handled
  "Production/Specs/": [spec, "spec sheet", datasheet]
  "_Press/Instructions/": [instruction, manual, "user guide"]
  "_Assets/Brief _PRD/": [PRD, brief]
```

This file is the governing SOP. Future drift should be amended here, not via per-product local conventions.
