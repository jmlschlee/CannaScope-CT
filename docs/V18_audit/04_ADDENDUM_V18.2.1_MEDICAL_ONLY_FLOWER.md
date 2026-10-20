# CannaScope CT — V18.2.1 ADDENDUM
## Medical-only flower above the cap · product-type fix · the bug that hid both

**Date:** 2026-10-19 · **Supersedes the open items in** `03_HANDOFF_V18.md` §6 (market gate) ·
**Report:** V18.2.1, Report #1, 2026-10-19 10:42 PM EDT, 90 pages
**Path:** `/Users/josiahschlee/Downloads/CannaScope CT V17 - Statewide Transparency Reports/1 Statewide Report V18.2.1 10.19.26/`

---

## 1. THE USER'S LEGAL READING — VERIFIED, AND NOW IMPLEMENTED

> "all flower over the cap goes only to 35% for adult use, and flower over that is medical … so any
> flower after that date should fall into a medical cannabis flower only bucket … DCP's policies and
> procedures from 2024 are still valid"

**This is correct.** Four primary DCP sources (retrieved, read in full, hashed in `primary_sources/`):

| Source | Operative language |
|---|---|
| **DCP Notice 2025-10-09** — "Updating Product Registrations for 30-35% Flower and 60-70% Concentrates" | "To update the registration for products that were registered with the Department as **'medical only' prior to October 1st but are now permitted for sale in the Adult Use market**…" — then: return to the originating establishment, **cover the medical symbol with a plain sticker**, notify DCP, redistribute as "dual market". |
| **DCP Notice 2026-09-29** — "Notice of Biotrack Update 10/1/26" | "…remove **all potency driven classification** for end products… the 'classification' column will be removed… Licensees will remain responsible for ensuring compliance with all laws and regulations **restricting certain products and potencies to medical patients**, as well as ensuring all products registered with the Department as **'medical-only' are sold as such.**" |
| **DCP Notice 2024-01-05** — "Medical vs. Recreational Classification" | "the official market designation for a product is assigned on the **Brand Registration Certificate**. Products that technically qualify for sale in the adult-use market **may be registered as Medical Only**…" |
| **DCP Guidance 2026-09-03** — "Medical Cannabis Sales Following PA 26-8" | Cites "**Section 21a-421j-20 of the Department's Policies and Procedures**" as current and binding. |

### What this establishes
1. **The medical-only registration tracks the potency cap.** The 2025-10-09 notice only makes sense if
   30–35% flower *had been* registered medical-only *because* it exceeded the then-30% adult-use cap,
   and had to be re-registered once the cap rose to 35%.
2. **DCP itself frames the caps as "restricting … potencies to medical patients."** That is the
   regulator's own characterization, not an inference.
3. **The 2024 notice is still valid.** It remains published on DCP's current notices index, and the
   September 2026 guidance cites the P&P body it refers to. Nothing supersedes it.
4. **Therefore a >35% flower COA identifies MEDICAL-ONLY PRODUCT — not a violation.** The earlier V18.1
   framing ("market designation does not establish adult-use eligibility") was legally safe but
   analytically wrong: it described lawful medical product as merely *unverifiable*.

### Authority-type discipline (unchanged)
These four are **DCP GUIDANCE** / **DCP POLICY & PROCEDURE** — *not* adopted regulations. No adopted
§ 21a-421j regulation has been verified to exist. The caps themselves are **STATUTE** (PA 26-100,
PA 25-166, PA 21-1).

---

## 2. HOW THE REPORT NOW TREATS FLOWER ABOVE THE CAP

Every non-infused flower record above 35% (and at or below the ~45% implausibility line) lands in
**exactly one** of three buckets, and the arithmetic is printed on the page:

| Bucket | Meaning | This run |
|---|---|---|
| **A-1 · Medical-Only Cannabis Flower Above the Adult-Use Cap** | Registered **Medical Marijuana Only** — restricted to qualifying patients exactly as the potency rule requires. **LAWFUL.** Reported for transparency, never as a violation. | **27** |
| **A · Flower Above the Cap With a Non-Medical Registration** | Registration does **not** restrict it to medical patients (dual-market / "Legacy" / absent). A **registration-consistency review lead** — may equally be a registration-update lag or a reporting artifact. Never a potency violation, never proof of an unlawful sale. | **0** |
| **A-2 · Product-Type Evidence Conflict** | Official dosage form says ordinary flower, product name says infused/concentrate/vape. **Held** for review. | **0** |

`0 + 27 + 0 = 27` ✓ — printed verbatim in the PDF.

**Result: every flower COA above the 35% cap in this window is correctly registered medical-only.
There are zero adult-use potency violations and zero registration inconsistencies.**

Market designation across all 5,732 analyzed products: **5,507 dual-market · 225 medical-only ·
0 "Legacy" · 0 unknown** (= 5,732 ✓). Zero unknown means no product's legal treatment rested on an
assumption.

---

## 3. TWO REAL BUGS FOUND AND FIXED ALONG THE WAY

### 3.1 `product_category()` ignored the official dosage form, and missed the "'fused" elision
`product_category()` tested **only the product name** for "infused" and never the registered
`DOSAGE-FORM`. Producers also elide "infused" to **"'fused"**. Combined:

```
Brix "Hella Jelly 1g 'fused Pre Roll"   DOSAGE-FORM: "Marijuana Mix Infused"
    "infused" in name  -> False   ("'fused", not "infused")
    dosage form        -> never consulted
    => preroll -> FLOWER
```

So **4 Brix infused prerolls officially registered "Marijuana Mix Infused" were analyzed as ordinary
non-infused flower at 38.5–40.7% Total THC** — i.e. reported as implausibly potent dry flower when
they are lawfully potent infused prerolls. This is precisely the defect in the work order's §5.

**Fix:** the infused test now reads `"infused" in name or "infused" in form or _FUSED_ELISION_RX`
(which matches `'fused` / `’fused` / bare `fused`, with `\b` so "confused" cannot match). The
official form now outranks the name. Verified: the 4 Brix rows reclassify to `infused`, "Blue Scream
Infused PR" (registered "Usable Marijuana") also reclassifies, ordinary flower is unaffected, and
Briq (Vape Cartridge) classifies as `extract`. **High-THC flower count fell 31 → 27 purely from this
fix.**

### 3.2 The registry `Market` column never reached the analysis — the bug that silently defeated §2
`cannascope_ct_v5.py` has its **own** `_rows_from_csv_text()` that builds `ProductV5` objects, and
**that** is the loader `load_registry()` uses — not `cannascope_ct_v4.py`'s. `ProductV5(v4.Product)`
inherits the new `market` field but v5's loader never populated it, so **every analyzed product
carried `market=""` → `UNKNOWN_MARKET_STATUS`.**

The symptom was quiet and would have been easy to publish: V18.2.0 reported
`medical_only_flower_above_cap = 0` and `high_thc_noninfused_flower = 27` — i.e. all 27 lawful
medical-only products presented as review leads. Only the printed reconciliation exposed it.

**Fix:** v5's loader now maps `Market`, `Processing Technique`, `Solvents Used` and `Chemotype`.
Additionally, `Cache.rehydrate()` constructs a **brand-new** `ProductV5` from a cached measurement row
and cannot carry registry-only fields (they are not cache columns), so `cached_or_v15()` now
transplants them back via `_carry_registry_fields()`.

**Regression guard added:** `_test_market_status_and_product_type.py` now asserts that *the loader the
run actually uses* yields **0 UNKNOWN**, yields medical-only products, and **agrees with v4's loader**
on the medical-only count. Per-run metrics `market_status_{dual_confirmed,medical_only,historical_only,unknown}`
are now in `debug_log.json`, with a glossary note that a non-zero `unknown` on a recent window
indicates a registry-ingestion problem, **not** an adult-use product.

---

## 4. REPORT-TO-REPORT PROGRESSION

| | V17.6.0 | V18.0.0 | V18.1.0 | **V18.2.1** |
|---|---|---|---|---|
| Pages | 88 | 89 | 89 | **90** |
| Published findings | 623 | 624 | 624 | **624** |
| High-THC flower (as published) | 31 | 31 | 0 | **0** |
| Medical-only flower above cap | — | — | — | **27** |
| Registration-inconsistency leads | — | — | 31¹ | **0** |
| Product-type conflicts held | — | — | 0 | **0** |
| Live-verified | 5,719 (97.9%) | 5,728 (98.0%) | 5,730 (98.1%) | 5,728 (98.0%) |
| Unverified | 13 | 4 | 2 | 4 |
| Northeast 2026 fingerprints | 0 | 1,888 | — | — |
| Status | PASS w/ minor warnings | same | same | same |
| G1–G6 | PASS | PASS | PASS | **PASS** |

¹ V18.1.0's 31 were withheld under the *legally safe but analytically wrong* "eligibility not
established" framing, and included the 4 misclassified Brix prerolls.

**Honest caveat, unchanged:** no per-finding diff was produced, so the 623 → 624 net change is not
attributed to a specific product. Both runs' `Data Exports/CannaScope_CT_V15_Validated_Flagged.csv`
are preserved; the join is straightforward and remains the recommended next step.

---

## 5. NEW / CHANGED FILES

**Source** (canonical tree `/Users/josiahschlee/Downloads/`):
`cannascope_ct_v17_src.py` (18.2.1) · `cannascope_ct_v5.py` (registry loader) ·
`cannascope_ct_v4.py` (Product fields) · rebuilt `CannaScope_CT_V17.py` (13,395,310 B).
Backups: `*.V18BACKUP_*`, `*.V181BACKUP_*`, `*.V182BACKUP_*`.

**New exports** per run: `medical_only_flower_above_cap.csv` (27 rows, each marked
"LAWFUL — restricted to qualifying patients, consistent with the potency rule (NOT a violation)") ·
`product_type_conflict_held.csv`. This closed a gap my own V18.1 change had opened: the withheld rows
were absent from every CSV.

**Tests** — all green: `_test_oct1_2026_transition.py` (34) ·
`_test_market_status_and_product_type.py` (25, incl. the v5-loader guard) ·
`_test_conflict_fingerprint_ids.py` (8) · plus `_test_provenance`, `_test_b1_cannabinoid_legend`,
`_test_date_window`, `_test_consistency_math`, `_test_acceptance_guards`.

**Primary sources** (`primary_sources/`, SHA-256 in `SHA256SUMS.txt`): PA 26-100, PA 26-8, 2 OLR
summaries, and **5 DCP notices** (2024-01-05, 2025-10-07, 2025-10-09, 2026-09-03, 2026-09-29).

---

## 6. STILL OPEN

- **Per-finding V17.6.0 → V18.2.1 diff** (highest value next step).
- **§6 potency section split** (concentrate / vape / edible-beverage dosing sections).
- **§9A / 9F wording**: the "5,842 in-window" label still describes an *approval-date* population
  while 110 are excluded on *COA test date*; the 4 unverified should read as one group, not two. Both
  diagnosed in `02_…AUDIT.md` §C; math reconciles, only vocabulary is wrong.
- **§9G** source-binding denominators · **§9H** heavy-metal extraction (still 90.0%).
- **§8** full versioned legal-source schema (per-standard hash, `effective_to`, `superseded_by`,
  retrieval date) and online change detection with a `LEGAL SOURCE CHANGED — HUMAN REVIEW REQUIRED` state.
- **§7** non-THC October 1 changes not yet encoded (labeling, high-potency warnings, serving sizes,
  remediation incl. ionizing radiation are researched but not in the rules engine).
- **Infused products remain legally unresolved**: the statute does not say whether an infused preroll
  is flower (35%), a non-flower product (70%), or concentrate-containing (no cap). Still
  `LEGAL_REVIEW_REQUIRED` by design — not guessed.
- **Conflict store is still not seeded/migrated**, and nothing warns when it is empty. A fresh
  deployment silently loses cross-run conflict detection (this is what happened on the first Oct 19
  run). Also no per-lab fingerprint coverage gate.
- **`_test_oct1_2026_transition.py` semantics note:** "eligible" now means *stays a
  registration-consistency lead*, so Legacy/absent are `True` there while `adult_use_cap_applies()`
  remains `False` for them. Both behaviours are asserted explicitly so the distinction cannot rot.
