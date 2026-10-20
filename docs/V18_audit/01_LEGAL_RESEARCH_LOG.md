# CannaScope CT — Primary-Source Legal Research Log

**Prepared:** 2026-10-19
**Purpose:** Independent audit of the legal rules encoded in CannaScope CT V17.6.0, with emphasis on
changes operative **October 1, 2026**, for a report window of **2026-01-01 → 2026-10-19**.
**Method:** Primary statutory text retrieved directly from the Connecticut General Assembly, saved to
`primary_sources/` with SHA-256 hashes in `primary_sources/SHA256SUMS.txt`. Statutory text was read
in full at the operative pages (not summarized from secondary sources).

> **Reading convention for CT public acts:** text in `[square brackets]` is **deleted** by the act;
> text that is underlined in the original is **new**. PDF text extraction preserves brackets but loses
> underlining, so "new" language is identified by its absence from the prior restatement.

---

## 0. HEADLINE FINDINGS

1. **The user's stated understanding is CORRECT and is now verified against primary text.**
   Ordinary adult-use **cannabis flower remains subject to a 35% Total THC** dry-weight sale
   prohibition on and after October 1, 2026. The October 1, 2026 framework **removed** the potency cap
   for **cannabis concentrates**, **other cannabis plant material**, and **prefilled vape cartridges**.

2. **PA 26-8 alone is NOT the final law.** PA 26-8 § 78 would have **deleted the 35% flower cap
   entirely** (it moved cannabis flower into the list of *exceptions* to the cap). **PA 26-100
   repealed and substituted that very section** and **restored** the 35% flower cap. Any
   implementation that encodes PA 26-8 without PA 26-100 is wrong.

3. **V17.6.0's "October 1, 2026 is AFTER this window" language is factually wrong** for a window
   ending 2026-10-19. Oct 1–19, 2026 is **inside** the window: 19 days of the window are governed by
   the new regime.

4. **The BioTrack medical/recreational classification was never the legal market designation.**
   Per DCP's own 2024 notice, BioTrack derived that label from product *type and potency*, while the
   **official market designation is assigned on the Brand Registration Certificate**. Its removal on
   2026-09-30 therefore changes *data availability*, not legal status. (Primary-source verification of
   the Sept 29, 2026 notice is **PENDING** — see §4.)

5. **The potency caps are conditioned on the market of sale, not on the COA.** Both the 35% and 70%
   prohibitions apply to a cannabis establishment's **sale to consumers**, and expressly **do not apply**
   to medical cannabis product transfers between establishments or to sales to qualifying patients,
   qualifying out-of-state patients, caregivers, or qualifying out-of-state caregivers. **A COA showing
   >35% Total THC on flower is therefore not, by itself, evidence of a statutory violation.** Adult-use
   eligibility must be independently established. This is the single most important correctness issue
   in the current report.

---

## 1. SOURCE MATRIX

| # | Source | Legal authority type | Effective date | What it changed | What it superseded | CannaScope rule affected | Verification status |
|---|---|---|---|---|---|---|---|
| S1 | **PA 26-8** (Subst. HB 5350), "An Act Concerning Cannabis, Hemp and Infused Beverages" | **STATUTE** (public act) | Multiple; cannabis potency provisions **Oct 1, 2026** | § 78 rewrote the sale-prohibition subdivision: **deleted** subpara (A) (35% flower/plant-material cap) and extended the exception to **cannabis concentrates, cannabis flower and other cannabis plant material** → net effect: **no cap on flower** | Prior § 21a-421j(c)(14) | Potency caps; high-potency warning; renumbering (14)→(16), (15)→(17) | **VERIFIED** — primary text read at pp. 152, 156–157, 166–167 |
| S2 | **PA 26-100** (Subst. HB 5222), "An Act Concerning Consumer Protection, …" | **STATUTE** (public act) | Cannabis provisions **Oct 1, 2026** (signed 2026-06-02) | **Repealed and substituted § 78 of PA 26-8.** **Restored** subpara (A) 35% **flower** cap (but **without** "or other cannabis plant material"); restored (B) 70% cap on products other than flower/plant material; exception list = **concentrates, other cannabis plant material, prefilled cartridges**; **deleted** DCP's authority to adjust the percentages by regulation; extended high-potency psychosis warning to **other cannabis plant material**; codified **no dosage/potency/concentration limit for concentrates or other cannabis plant material** | **PA 26-8 § 78** (superseded before it ever operated) | **Controlling potency rule for ≥ 2026-10-01** | **VERIFIED** — primary text read at pp. 123–124, 127, 130–132 |
| S3 | OLR Public Act Summary, PA 26-100 | **LEGISLATIVE SUMMARY** (not authority) | n/a | States cannabis changes effective Oct 1, 2026; confirms flower-cap restoration | n/a | Corroboration only | **VERIFIED as retrieved**; used only as corroboration, never as authority |
| S4 | OLR Bill Analysis, HB 5350 | **LEGISLATIVE SUMMARY** (not authority) | n/a | Analysis of PA 26-8 as introduced | n/a | Corroboration only | **VERIFIED as retrieved** |
| S5 | DCP Notice (2024) — "Notice to Hybrid Retailers Re: Medical vs. Recreational Classification" | **DCP GUIDANCE** | 2024 | States BioTrack classifies by **type and potency**, while the **official market designation is on the Brand Registration Certificate** | n/a | Market-status model; medical-only determination | **IDENTIFIED, NOT YET FETCHED** — primary verification pending |
| S6 | DCP Notice, **2026-09-29** — "Notice of Biotrack Update 10/1/26" | **DCP GUIDANCE** | 2026-10-01 | Reported to remove the potency-driven end-product **classification column** from BioTrack | The prior derived classification field | Market-status model; registry ingestion | **NOT YET VERIFIED from primary source** — listed on DCP notices index; contents from secondary reporting only |
| S7 | CGS **Chapter 420h** | **STATUTE** (compiled) | current | Base adult-use cannabis chapter | n/a | All | **PENDING** |
| S8 | CGS **§ 21a-421j** | **STATUTE** | current | The P&P / regulation mandate containing the potency subdivisions | n/a | Potency, labeling, remediation | **PARTIALLY VERIFIED** via the amending acts; compiled text PENDING |
| S9 | **PA 25-166** | **STATUTE** | 2025 (Oct 1, 2025 for some provisions) | Not yet examined | n/a | Oct 1, 2025 regime boundary | **PENDING** |
| S10 | **PR2024-053** (proposed § 21a-421j regulations) | **PROPOSED REGULATION — WITHDRAWN** | never adopted | Reported withdrawn **2025-06-11** | n/a | Must **not** be cited as adopted regulation | **PENDING** verification |
| S11 | DCP Cannabis **Policies & Procedures** | **DCP POLICY & PROCEDURE** (not an adopted regulation) | current | Serving sizes, beverage limits, operational detail | n/a | Serving/dose limits | **PENDING** |
| S12 | data.ct.gov cannabis **brand registry** (Socrata) | **PUBLIC DATASET** | current | Registry schema; whether any market-designation field exists | n/a | Registry ingestion; market status | **PENDING** |

### Authority-type discipline
CannaScope must label each standard as exactly one of:
`STATUTE` · `ADOPTED_REGULATION` · `DCP_POLICY_AND_PROCEDURE` · `DCP_GUIDANCE` · `PROPOSED_OR_WITHDRAWN_REGULATION`.
**A DCP Policy & Procedure is not an adopted regulation** and must never be rendered as one. As of this
audit, no adopted § 21a-421j regulation has been verified to exist; the operative instrument is the
statute plus DCP policies and procedures.

---

## 2. OPERATIVE POTENCY RULES — VERIFIED TEXT, BY REGIME

The sale prohibition lives in the subdivision renumbered **(14) → (16)** by PA 26-8 and carried as
**(16)** by PA 26-100, within the § 21a-421j policies-and-procedures mandate.

### Regime B — **on and after 2026-10-01** (PA 26-100 controlling) ✅ operative for 19 days of the window

> "Prohibiting a cannabis establishment from selling, other than the sale of medical cannabis products
> between cannabis establishments and the sale of cannabis to qualifying patients, qualifying
> out-of-state patients, caregivers and qualifying out-of-state caregivers, (A) cannabis flower with a
> total THC concentration greater than thirty-five per cent on a dry-weight basis, and (B) any cannabis
> product other than cannabis flower and cannabis plant material with a total THC concentration greater
> than seventy per cent on a dry-weight basis, except that the provisions of subparagraph (B) of this
> subdivision shall not apply to the sale of cannabis concentrates, other cannabis plant material or
> prefilled cartridges for use in an electronic cannabis delivery system…"
> — PA 26-100, p. 131 (subdiv. (16))

| Product category | Cap on and after 2026-10-01 | Basis |
|---|---|---|
| **Cannabis flower** | **35%** Total THC, dry weight | (A) |
| **Other cannabis plant material** (trim etc.) | **NO CAP** | removed from (A); excluded from (B); exception |
| **Cannabis concentrates** | **NO CAP** | express exception to (B) |
| **Prefilled vape cartridges** (ECDS) | **NO CAP** | express exception to (B) |
| **All other cannabis products** (edibles, beverages, tinctures, capsules, topicals) | **70%** Total THC, dry weight | (B) |
| **Infused flower / infused prerolls** | **UNRESOLVED — statute is silent** | see §3 |

Also verified for Regime B:
- **No dosage/potency/concentration limit** shall be set for (i) cannabis concentrates or (ii) other
  cannabis plant material (PA 26-100 p. 124) — this forecloses DCP from reimposing a cap by P&P.
- **DCP's authority to adjust** the 35%/70% percentages by regulation was **deleted**.
- **Standardized serving**: an edible cannabis product or beverage serving shall not exceed **5 mg THC**,
  with laboratory **method uncertainty of ±10%** of the reported value (p. 124).
- **High-potency psychosis warning label** required for any **cannabis concentrate** product **or other
  cannabis plant material** with Total THC **> 30%** (p. 127).
- **Segregated display** (subdiv. (17)): flower **or** other plant material **> 30%**; any other product
  **> 60%**, **excluding** prefilled cartridges (p. 132).
- **"Warning - High THC"** on menus/advertisements for anything exceeding the subdiv. (17) thresholds.

### Regime A — **before 2026-10-01** (prior law; governs 2026-01-01 → 2026-09-30, i.e. most of the window)

> "(A) cannabis flower **or other cannabis plant material** with a total THC concentration greater than
> thirty-five per cent on a dry-weight basis, and (B) any cannabis product other than cannabis flower and
> cannabis plant material with a total THC concentration greater than seventy per cent on a dry-weight
> basis, except that the provisions of subparagraph (B) … shall not apply to the sale of **prefilled
> cartridges** …, and **the department may adjust the percentages** …"
> — PA 26-8, p. 156 (restating then-current subdiv. (14))

| Product category | Cap before 2026-10-01 | Changed on 10/1/26? |
|---|---|---|
| Cannabis flower | **35%** | unchanged |
| Other cannabis plant material | **35%** | **YES → no cap** |
| Cannabis concentrates | **70%** | **YES → no cap** |
| Prefilled vape cartridges | no cap (exception) | unchanged |
| All other cannabis products | **70%** | unchanged |

Medical exemption in Regime A is narrower in wording: "qualifying patients **and caregivers**" (PA 26-100
added qualifying **out-of-state** patients and caregivers).

High-potency psychosis warning in Regime A covered **cannabis concentrate** products only (> 30%);
PA 26-100 extended it to other cannabis plant material.

### Regime boundary: 2025-10-01
**NOT YET ESTABLISHED.** PA 25-166 has not been examined. Until verified, CannaScope must treat any
pre-2025-10-01 rule claim as `LEGAL_REVIEW_REQUIRED` rather than asserting continuity. (The current
report window begins 2026-01-01, so this boundary does **not** affect this report's findings; it matters
only for historical windows.)

---

## 3. THE INFUSED-PRODUCT GAP (must be held for review, not guessed)

Neither PA 26-8 nor PA 26-100 defines "infused flower" or "infused preroll", and neither says whether an
infused preroll is:
- **"cannabis flower"** → 35% cap applies; or
- **"any cannabis product other than cannabis flower and cannabis plant material"** → 70% cap applies; or
- a **"cannabis concentrate"**-containing product → no cap.

A preroll infused with concentrate can legitimately assay far above 35% without any ordinary-flower
implausibility. **CannaScope must not resolve this by inference.** The correct behavior is a
`LEGAL_REVIEW_REQUIRED` / `HOLD_FOR_REVIEW` state with the ambiguity stated on the face of the report.
Resolution requires DCP guidance or the Brand Registration Certificate's product category — not a
product-name heuristic.

---

## 4. OPEN / PENDING VERIFICATION (must not be asserted until closed)

1. DCP notice **2026-09-29** (BioTrack update) — fetch primary PDF; confirm exact field removed, and
   whether it existed in BioTrack only or also in the public Socrata registry.
2. DCP **2024** medical-vs-recreational classification notice — fetch primary PDF to confirm the Brand
   Registration Certificate is the controlling designation.
3. **PA 25-166** — establish the 2025-10-01 regime boundary.
4. **PR2024-053** withdrawal (reported 2025-06-11) and whether **any** § 21a-421j regulation has since
   been adopted.
5. **data.ct.gov** registry schema — whether any public field now carries market designation.
6. DCP **Policies & Procedures** current text — beverage per-container limits (secondary sources
   conflict: 5 mg vs 10 mg at cannabis retailers; **unresolved, do not encode**).
7. Non-potency **October 1, 2026** changes: testing, remediation (incl. ionizing radiation), retesting,
   failed batches, disposal, packaging, stability, Aspergillus/microbials, heavy metals, mycotoxins,
   pesticides, residual solvents, labeling.

---

## 5. DIRECT IMPLICATIONS FOR CANNASCOPE CODE

| Finding | Required code change |
|---|---|
| Two potency regimes split at 2026-10-01, inside the window | Date-aware rule selection keyed on **COA test date**; never apply Regime B to a February 2026 COA |
| Caps are market-conditioned | Separate "legality at time of testing" from "saleable in a given market on a later date"; never convert `UNKNOWN_MARKET_STATUS` → violation |
| Concentrates/vapes/plant material uncapped from 10/1/26 | Retire concentrate potency flags for COAs tested ≥ 2026-10-01; keep them for earlier COAs with the then-operative 70% |
| Other plant material lost its 35% cap on 10/1/26 | New category distinct from flower |
| BioTrack classification removed, and never controlling anyway | Market-status model with provenance; Brand Registration Certificate as the authority; no name-based inference |
| Infused products unresolved in statute | `LEGAL_REVIEW_REQUIRED`; remove from ordinary-flower implausibility review |
| DCP P&P ≠ adopted regulation | Authority-type field on every encoded standard |
| 5 mg serving with ±10% method uncertainty | Encode uncertainty explicitly; do not flag within tolerance |
| "Last confirmed 2026-06-15" | Versioned legal-source records with `effective_from`/`effective_to`, retrieval date, source hash, `superseded_by` |

---

## 6. SOURCES

Primary (saved locally, hashed):
- PA 26-100 (Subst. HB 5222) — `primary_sources/PA26-100_HB5222.pdf`
  — https://www.cga.ct.gov/2026/act/pa/pdf/2026PA-00100-R00HB-05222-PA.pdf
- PA 26-8 (Subst. HB 5350) — `primary_sources/PA26-8_HB5350.pdf`
  — https://www.cga.ct.gov/2026/ACT/PA/PDF/2026PA-00008-R00HB-05350-PA.PDF
- OLR Summary, PA 26-100 — `primary_sources/OLR_SUM_PA26-100.pdf`
  — https://cga.ct.gov/2026/sum/pdf/2026SUM00100-R02HB-05222-SUM.pdf
- OLR Bill Analysis, HB 5350 — `primary_sources/OLR_BA_HB5350.pdf`
  — https://www.cga.ct.gov/2026/BA/PDF/2026HB-05350-R010716-BA.PDF

Identified, pending retrieval:
- DCP Notices to Cannabis Establishments — https://portal.ct.gov/cannabis/knowledge-base/articles/notices-to-cannabis-establishments
- DCP 2024 medical-vs-recreational classification notice — https://portal.ct.gov/cannabis/-/media/cannabis/notices/2024/1524-notice-to-hybrid-retailers-re_-medical-vs-recreational-classification.pdf
- CT Cannabis Laws (DCP) — https://portal.ct.gov/cannabis/knowledge-base/articles/cannabis-laws
- CGS Chapter 420h — https://www.cga.ct.gov/current/pub/chap_420h.htm
- DCP adult-use regulation document (eRegulations) — https://eregulations.ct.gov/eRegsPortal/Search/getDocument?guid=%7BF09D9491-0000-CE11-B774-AC15149B470F%7D

Secondary (corroboration only, never authority):
- https://themarijuanaherald.com/2026/09/connecticut-to-eliminate-70-thc-cap-on-marijuana-concentrates-october-1/
- https://themarijuanaherald.com/2026/09/marijuana-october-1/
- https://www.cann.dev/connecticut-cannabis-tracking-system/
- https://www.shipmangoodwin.com/insights/market-moving-changes-for-ct-cannabis-ahead.html
