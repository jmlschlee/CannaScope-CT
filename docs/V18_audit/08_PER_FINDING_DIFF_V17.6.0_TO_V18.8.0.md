# 08 — Per-finding diff, V17.6.0 → V18.8.0

Closes open-work item #1 ("Per-finding diff V17.6.0 → V18.8.0. Never produced."). Until this
document existed, no claim could be made about *which* findings changed. It now can be, with the
caveat in §1 attached to it.

- Tool: `/Users/josiahschlee/Downloads/_diff_runs.py` (reusable for any two run folders)
- Evidence: `_V18_LEGAL_AUDIT/evidence/diff_V17.6.0_to_V18.8.0/` — `SUMMARY.md`, `SUMMARY.csv`,
  `SUMMARY.json`, and `<table>__{added,removed,changed}.csv` per export
- OLD: `_BASELINE_V17.6.0_20261019/1 Statewide Report V17.6.0 10.19.26`
- NEW: `CannaScope CT V17 - Statewide Transparency Reports/2 Statewide Report V18.8.0 10.20.26`

Regenerate with:

```bash
python3 -I /Users/josiahschlee/Downloads/_diff_runs.py \
  "<OLD_RUN_DIR>" "<NEW_RUN_DIR>" "<OUT_DIR>" \
  --label-old V17.6.0 --label-new V18.8.0 \
  --window-start 2026-01-01 --window-end 2026-10-19
```

---

## 1. THE CAVEAT THAT GOVERNS EVERY NUMBER BELOW

**The two runs did not scan the same window.**

| | V17.6.0 | V18.8.0 |
|---|---|---|
| Window | 2026-01-01 → 2026-10-19 | **2025-01-01** → 2026-10-19 |
| Reviewed | 5,842 | 11,365 |
| Published findings | 623 | 1,057 |

A naive join reports "+435 findings, +69.7%." That number is almost entirely the window moving
back twelve months, **not** changed judgment: of the 435 added rows in
`CannaScope_CT_V15_Validated_Flagged.csv`, **434 are dated 2025** and exactly **1** falls inside the
window V17.6.0 actually scanned.

The diff is therefore stratified on each row's test date into:

- **in-window** — dated 2026-01-01 … 2026-10-19. Both runs looked at it, so a difference here is
  attributable to the V18 engine and rule changes.
- **out-of-window** — dated 2025. V17.6.0 never looked at it. Pure coverage.
- **unattributable** — the export carries no test-date column, so the row cannot be stratified at
  all. Reported as its own bucket and **never** credited to an engine/rule change.

A row with a missing or unparseable date is counted **in-window**, deliberately: an undated finding
must never be excused as "coverage," which would hide a real withdrawal.

Published-finding tables are separated from run diagnostics. A diagnostic table recomputed over a
different window turns over wholesale by design (`cache_provenance_audit.csv` +434,
`COA_Provenance_Audit.csv` +250), and counting that as "a finding changed" is the exact
overstatement this document exists to prevent. Diagnostics are itemized in `SUMMARY.md` but carry
no headline.

## 2. HEADLINE — PUBLISHED FINDINGS ONLY

| Bucket | Count |
|---|---:|
| **Attributable to V18 engine/rule change** | **35** |
| Attributable to the scan window moving | 711 |
| Unattributable (finding table with no date column) | 37 |

32 exports exist in both runs; **0 were dropped**, 12 are new in V18.8.0; 6 are byte-identical.

## 3. THE 35 IN-WINDOW CHANGES, ITEMIZED

**34 of the 35 are cosmetic.** They are `producer_dba` display-string changes in which the brand
list was reordered inside the *same* legal entity — not a re-identification:

| × | V17.6.0 | V18.8.0 |
|---:|---|---|
| 22 | `Rodeo Cannabis Co. / Tyson 2.0 / Coast Cannabis Co. (Connecticut Social Equity, LLC)` | `Rodeo Cannabis Co. / Coast Cannabis Co. / Tyson 2.0 (Connecticut Social Equity, LLC)` |
| 10 | `Early Birds / Earl Baker (Dutch LLC)` | `Earl Baker / Early Birds (Dutch LLC)` |
| 2 | `Lucky Break / Astro / Lucky Chews (56 Benton LLC)` | `Lucky Break / Lucky Chews / Astro (56 Benton LLC)` |

Same registrant, same brands, same COA, same measured value, different ordering. No finding changed
substance.

**1 of the 35 is a genuinely new in-window finding:**

| Field | Value |
|---|---|
| COA | `MMBR.0036141` |
| Product | Hella Jelly Lil' Budz 7g (s) 00716 |
| Test date | 2026-09-04 |
| Severity | AQUA |

**0 contaminant findings were withdrawn in-window.** Across all seven `severity_*.csv` exports,
in-window removals = 0. V18 did not weaken, drop, or downgrade a single contaminant finding that
V17.6.0 had published.

## 4. THE 37 UNATTRIBUTABLE ROWS — ALL ACCOUNTED FOR

Both affected exports lack a test-date column, so the tool refuses to attribute them. Traced by
hand:

### 4a. `high_thc_flower_noninfused.csv`: 31 → 0 (all 31 withdrawn)

This is the largest single movement in the diff and it is fully explained:

- **27 of 31** now appear in `medical_only_flower_above_cap.csv` (new in V18.8.0) — the V18.2.1
  medical-only carve-out. The finding was not withdrawn; it was **reclassified** to the table that
  states the correct legal basis. Verified by COA join: 27/31 matched.
- **4 of 31** were withdrawn as **correctly excluded**: all four are infused pre-rolls —
  `MMBR.0034782`, `MMBR.0034787`, `MMBR.0034843`, `MMBR.0034840`, each typed
  `Marijuana Mix Infused … 'fused Pre Roll`. A *flower* THC cap does not apply to infused product.
  This is the V18.3 classification fix working, and it is corroborated by the V18.8.0 self-audit
  line `Infused/extract products in High-THC Flower Review: 0`.

The report-level consequence is the `High-THC 31 → 0` drop visible on the cover counters. It is a
rule correction, not a coverage loss.

### 4b. `thc_conflict_rootcause.csv`: 1 → 7 (+6)

Six added rows, no date column. These are the Total-THC-vs-total-cannabinoids consistency cases
routed to review (self-audit: 1 → 7), consistent with the window roughly doubling.

## 5. NOTABLE MOVEMENTS ATTRIBUTABLE TO THE WINDOW, NOT TO JUDGMENT

Listed so they are not mistaken for new severity:

| Export | V17.6.0 | V18.8.0 | in-window added |
|---|---:|---:|---:|
| `severity_yeast_mold.csv` | 211 | 397 | **0** |
| `severity_total_aerobic_bacteria.csv` | 9 | 47 | **0** |
| `severity_chromium.csv` | 32 | 56 | **0** |
| `ombudsman_closeness.csv` | 30 | 52 | **0** |
| `severity_cadmium.csv` | 4 | 6 | **0** |
| `compliance_flags.csv` | 1 | 3 | **0** |
| `conflicting_coa_results.csv` | 0 | 1 | **0** |

Every one of these grew **entirely** from 2025-dated records. `severity_arsenic.csv` (38),
`severity_lead.csv` (6) and `severity_mercury.csv` (1) did not move at all.

> `conflicting_coa_results.csv` 0 → 1 is the Earl Baker Super Buff Cherry candidate. Per the
> V18.8.x lightweight-fix brief §6 this case was ultimately determined to involve **different
> lot/BioTrack identifiers despite a shared sample/order identifier** — a rejected identity match,
> not a true same-lot conflict. It should not be counted as a conflicting-COA case. That
> reclassification is tracked as V18.8.x work, not as a V17.6.0→V18.8.0 difference.

## 6. WHAT THIS DOCUMENT DOES AND DOES NOT LICENSE

**Supported:** inside the window both runs scanned, V18.8.0 added 1 published finding, withdrew 0
contaminant findings, withdrew 31 High-THC findings for a stated legal reason with all 31
individually traced, and otherwise changed only producer display strings.

**Not supported:** any statement that V18 "found 435 more violations." It scanned twelve more
months. The correct statement is that 434 of the additional findings come from 2025 records that
V17.6.0 never examined.

**Still open:** the 2025 stratum has no V17.6.0 counterpart and so has never been diffed against
anything. To compare judgment on 2025 data, V17.6.0 would have to be re-run over the 2025 window —
not done, and not planned, since V17.6.0 predates the V18 legal-rule corrections and would apply
the superseded 30% flower cap to 2025-10-01-and-later records.
