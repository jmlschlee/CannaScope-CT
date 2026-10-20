# CannaScope CT — BioTrack / Registry Market-Classification Audit
# + Product-Type Classification Audit

**Prepared:** 2026-10-19
**Data audited:** the live CT Brand Registry snapshot CannaScope refreshed during the V17.6.0 run on
2026-10-19 (`CannaScope CT V17 - Statewide Transparency Reports/Registry Cache.csv`, 36,568 rows),
compared against the June 2026 snapshot (33,886 rows).

---

## PART A — MARKET CLASSIFICATION: WHAT ACTUALLY HAPPENED

### A.1 The headline correction

> **The premise in the work order is partly incorrect, in CannaScope's favour.**
> The September 30, 2026 BioTrack change removed a **derived, non-authoritative** classification from
> DCP's internal seed-to-sale system. It did **not** remove market designation from the **public Brand
> Registry**. The public registry still carries a populated `Market` column, and that column reflects
> the **Brand Registration Certificate** designation — which DCP's own notice identifies as the
> **authoritative** designation.

**Primary-source basis** (DCP Notice to Hybrid Retailers, January 5, 2024 — retrieved and read in full):

> "while BioTrack classifies products as 'recreational' or 'medical' based on the type and potency, the
> official market designation for a product is assigned on the Brand Registration Certificate. Products
> that technically qualify for sale in the adult-use market may be registered as Medical Only in
> compliance with an approved Medical Preservation Plan."

Two conclusions follow directly:
1. The retired BioTrack label was **never** the legal designation — it was potency-derived. Its removal
   corrects a source of error rather than creating one.
2. **"Technically qualifies for adult-use" ≠ "is adult-use."** A product under 35% may still be
   **Medical Only**. This independently confirms the work order's prohibition on inferring market status
   from potency or registry presence.

### A.2 Measured state of the public `Market` field

Field 60 of 64 in the registry CSV is `Market`. It is **100% populated — zero missing values** in all
36,568 rows, including after the September 30 change.

| `Market` value | All rows | Interpretation |
|---|---|---|
| `Both Medical Marijuana and Adult-Use Cannabis` | 19,205 | DUAL_MARKET_CONFIRMED |
| `Legacy` | 12,268 | HISTORICAL_STATUS_ONLY — **not** a current designation |
| `Medical Marijuana Only` | 5,091 | MEDICAL_ONLY_CONFIRMED |
| `Both Medical Marijuana and Adult Use Cannabis` | 4 | **same as row 1** — hyphen variant, must be normalized |

**There is no `Adult-Use Only` value in the data.** Adult-use eligibility is therefore only ever
expressed as "Both …". A standalone `ADULT_USE_CONFIRMED` state would be unreachable from this source
and must not be fabricated.

### A.3 The September 30, 2026 change did NOT blank the public field

Distribution by `APPROVAL-DATE`:

| Approval-date period | n | `Market` populated | Breakdown |
|---|---|---|---|
| ≤ 2025-09-30 | 29,151 | 100% | 12,268 Legacy · 12,057 Both · 4,826 Medical Only |
| 2025-10-01 → 2026-09-30 | 7,018 | 100% | 6,758 Both · 260 Medical Only |
| **2026-10-01 → 2026-10-19** | **395** | **100%** | **390 Both · 5 Medical Only** |

395 products were registered **after** the BioTrack change and **every one carries a market
designation**. The public, certificate-based designation survived intact.

### A.4 The report window (2026-01-01 → 2026-10-19)

| `Market` | n | Effect on potency caps |
|---|---|---|
| `Both Medical Marijuana and Adult-Use Cannabis` | **5,616** | adult-use caps **apply** |
| `Medical Marijuana Only` | **226** | adult-use caps **DO NOT apply** (statutory medical exemption) |
| missing / Legacy / unknown | **0** | — |

**This is the single most consequential number in the audit: 226 products in the window are
`MEDICAL_ONLY_CONFIRMED` and are statutorily exempt from the 35% and 70% caps.** Any potency finding
V17.6.0 published against those 226 products as a compliance/violation matter is wrong and must be
reclassified to `MEDICAL_ONLY_EXEMPTION`.

### A.5 Market-status model (as implementable against verified data)

| State | Source of truth | Reachable from current data? |
|---|---|---|
| `MEDICAL_ONLY_CONFIRMED` | registry `Market` = "Medical Marijuana Only" | **Yes** — 5,091 rows |
| `DUAL_MARKET_CONFIRMED` | registry `Market` = "Both …" (both spellings) | **Yes** — 19,209 rows |
| `ADULT_USE_CONFIRMED` | — no such value exists | **No** — must never be asserted |
| `HISTORICAL_STATUS_ONLY` | registry `Market` = "Legacy" | **Yes** — 12,268 rows |
| `UNKNOWN_MARKET_STATUS` | `Market` absent/unrecognized | **Yes**, but currently **0 rows** |
| `CONFLICTING_STATUS_REQUIRES_REVIEW` | registry vs COA/product-type disagreement | **Yes** — see Part B |

Provenance for every status must record: source = `CT Brand Registry (data.ct.gov egd5-wb6r)`,
authority = `DCP Brand Registration Certificate (per DCP Notice 2024-01-05)`, the snapshot date, and the
raw field value. Where status is `HISTORICAL_STATUS_ONLY` or `UNKNOWN_MARKET_STATUS`, the report must
read **"Market designation not independently confirmed"** and no cap may be enforced.

### A.6 Items still NOT verified from primary source
- DCP notice **2026-09-29** ("Notice of Biotrack Update 10/1/26") — indexed on DCP's notices page but
  full text not retrieved. The *effect* has been measured directly from the data (A.3), which is
  stronger evidence than the notice text, but the notice should still be read before publication.
- Whether any **replacement** field was added to BioTrack. Not determinable from public data.

---

## PART B — PRODUCT-TYPE CLASSIFICATION AUDIT

### B.1 The registry already provides an official dosage form — and V17.6.0 is not honouring it

`DOSAGE-FORM` (field 2) is populated and is the **official** product form. Window distribution:

| `DOSAGE-FORM` | n |
|---|---|
| Usable Marijuana | 2,871 |
| Vape Cartridge | 1,603 |
| Solid Marijuana Infused Edible | 767 |
| Marijuana Extract for Inhalation | 443 |
| Liquid Marijuana Infused Edible | 44 |
| Marijuana Mix Infused | 32 |
| Capsule | 28 |
| Liquid Marijuana RSO | 21 |
| Tincture | 12 |
| Marijuana Infused Topicals | 7 |
| Marijuana Mix Packaged | 7 |
| Non Smokable Infused Extract | 3 |
| Pill | 3 |
| Transdermal Patch | 1 |

Across the full registry there are ~40+ free-text variants needing normalization
("Flower", "Raw Flower", "Raw material (flower)", "3.5g Flower", "Select Grind",
"Cigarettes (pre-rolled cones)", "Concentrate", "Vaporizer Cartridge", "Vape", "Oil", …).

### B.2 Curaleaf "Select Elite Briq" — RESOLVED, and it is a CannaScope defect

| `DOSAGE-FORM` | n |
|---|---|
| **Vape Cartridge** | **209** |
| Usable Marijuana | 3 |

212 Briq rows; THC ~85–92%; all `Both Medical Marijuana and Adult-Use Cannabis`;
`Processing Technique` = Yes, `Solvents Used` = Yes.

**209 of 212 are officially registered as `Vape Cartridge`.** The registry is *correct*. V17.6.0 placed
~88% Briq values into a flower-oriented table anyway, so the defect is in CannaScope's routing, not the
source data. Under the October 1, 2026 statute a prefilled vape cartridge has **no potency cap at all**,
so an 88% Briq is not a potency finding of any kind for COAs tested on/after 2026-10-01 — and before that
date it fell under the express prefilled-cartridge exception too.

The remaining **3 rows registered as "Usable Marijuana"** are a genuine registry-side contradiction
(name and sibling records say vape; dosage form says flower) → `CONFLICTING_STATUS_REQUIRES_REVIEW`,
**held**, never analyzed as ordinary flower.

### B.3 Infused prerolls — the registry is internally inconsistent

910 products have "fused" in the name. Their official dosage forms:

| `DOSAGE-FORM` | n |
|---|---|
| Marijuana Extract for Inhalation | 533 |
| Solid Marijuana Infused Edible | 181 |
| **Usable Marijuana** | **73** |
| Marijuana Mix Infused | 38 |
| Extracts, sprays, tinctures or oils | 37 |
| Baked goods | 26 |
| Cigarettes (pre-rolled cones) | 14 |
| Liquid Marijuana Infused Edible | 5 |
| edible butter | 2 |
| Vape Cartridge | 1 |

Broadening to any non-flower indicator in the name (fused, rosin, resin, hash, kief, diamond, badder,
budder, sauce, crumble, shatter, wax, cart, disposable): **167 of 9,321 "Usable Marijuana" rows** carry a
name that contradicts their official dosage form — predominantly `DXR FINANCE 3, LLC` (Theraplant)
"Infused PR" / "Infused Shorties" products.

So the **same producer registers infused prerolls sometimes as "Marijuana Extract for Inhalation" and
sometimes as "Usable Marijuana."** Those 167 are the population polluting V17.6.0's
"Biologically Implausible High THC Flower Review."

**Required handling** (matches the work order's evidence hierarchy): official dosage form outranks the
name, but a name that contradicts it is a *conflict*, not a tiebreak. These records must become
`PRODUCT_TYPE_CONFLICT` → **held for review**, and must be removed from ordinary-flower
implausibility analysis. They must not be silently reclassified as infused either, because the official
record says otherwise.

### B.4 Classification evidence hierarchy (as implementable)

1. `DOSAGE-FORM` — official registered dosage form (always present)
2. `Processing Technique` / `Solvents Used` — Yes/No flags; strong corroboration for concentrate/extract
   (note: these are **not** technique names; values are Yes / No / missing — 20,504 missing)
3. COA product identity/type, where the COA states one
4. Other official registry metadata (`Chemotype`, `National Drug Code`)
5. Product-name clues — **lowest rank, and may never override 1–4; a contradiction raises a conflict**

Target classes: `ORDINARY_FLOWER`, `ORDINARY_PREROLL`, `INFUSED_FLOWER`, `INFUSED_PREROLL`,
`CONCENTRATE`, `EXTRACT`, `VAPE`, `EDIBLE`, `BEVERAGE`, `CAPSULE_TABLET`, `TOPICAL`, `OTHER`, `UNKNOWN`,
plus the holding state `PRODUCT_TYPE_CONFLICT`.

**Unresolved by statute:** whether an infused preroll is "cannabis flower" (35%), a product "other than
flower" (70%), or concentrate-containing (no cap). See legal research log §3. Until DCP guidance exists,
infused flower/prerolls get `LEGAL_REVIEW_REQUIRED` and **no** potency compliance conclusion.

---

## PART C — DATE-WINDOW ACCOUNTING: THE 5,842 vs 109 RECONCILIATION (defect 9A, resolved)

Measured directly: filtering the refreshed registry to `APPROVAL-DATE` between 2026-01-01 and
2026-10-19 yields **exactly 5,842 rows** — matching the report's headline population.

So V17.6.0 is mixing **two different date fields** under one label:

| Precise concept | Count | Date field used |
|---|---|---|
| Registry records retrieved | 36,568 | — |
| **Prefilter population** (the "5,842 products in window") | **5,842** | **`APPROVAL-DATE`** |
| Records with a confirmed in-window COA test date (analyzed) | 5,732 | **COA test date** |
| Excluded: COA test date outside window | 109 | COA test date |
| Excluded: no confirmable test date | 0 | — |
| Freshly live-verified this run | 5,719 | — |
| Reused from verified-clean ledger | 1 | — |
| Not verified live (broken/unreadable link or cache-served) | 13 | — |

5,732 + 109 + 1 = 5,842 ✓ and 5,719 + 1 + 13 + 109 = 5,842 ✓

The report is arithmetically sound but **terminologically wrong**: it calls an *approval-date* population
"in-window" and then excludes 109 of them on a *test-date* basis, which reads as contradictory. The fix
is vocabulary and labelling, not math.

**Defect 9F, resolved:** the "13 broken/missing links" and "13 unreadable/unparsed COAs" are the
**SAME 13 records**, not additive. The run log states it as one group — "Served from cache (unverified)
13 (incl. 13 unreadable/broken)" and "broken / missing COA link … : 13". The report must present them
once, as a single group of 13.
