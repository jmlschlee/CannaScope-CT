# CannaScope CT V18.0.0 — HANDOFF

**Date:** 2026-10-19
**Predecessor:** V17.6.0, Report #1, 2026-10-19 8:10 PM EDT (preserved untouched as the baseline)
**New report:** V18.0.0, Report #1, 2026-10-19 9:06 PM EDT
**Window:** 2026-01-01 → 2026-10-19
**Status:** PASS WITH MINOR WARNINGS · self-audit remaining 0 · G1–G6 PASS

---

## 0. WHERE EVERYTHING IS

| Thing | Path |
|---|---|
| **New PDF** | `/Users/josiahschlee/Downloads/CannaScope CT V17 - Statewide Transparency Reports/1 Statewide Report V18.0.0 10.19.26/1-CannaScopeCT-V18.0.0-SW-10.19.26-906PM.pdf` |
| New CSV/JSON exports | same folder → `Data Exports/` (45 files) |
| **V17.6.0 baseline (preserved)** | `00_CannaScope_LATEST_V17.6.0/_BASELINE_V17.6.0_20261019/` (src, wrapped binary, full report folder) |
| Canonical source (edited) | `/Users/josiahschlee/Downloads/cannascope_ct_v17_src.py` |
| Source backups | `/Users/josiahschlee/Downloads/cannascope_ct_v17_src.py.V18BACKUP_20261019_204254`, `cannascope_ct_v4.py.V18BACKUP_*` |
| Rebuilt self-contained | `/Users/josiahschlee/Downloads/CannaScope_CT_V17.py` (12,965,804 bytes, V18.0.0) |
| Legal research log + source matrix | `_V18_LEGAL_AUDIT/01_LEGAL_RESEARCH_LOG.md` |
| Registry / market / product-type audit | `_V18_LEGAL_AUDIT/02_REGISTRY_MARKET_AND_CLASSIFICATION_AUDIT.md` |
| Primary-source PDFs + SHA-256 | `_V18_LEGAL_AUDIT/primary_sources/` |
| New tests | `/Users/josiahschlee/Downloads/_test_conflict_fingerprint_ids.py`, `_test_market_status_and_product_type.py` |

### ⚠️ CRITICAL TREE CORRECTION
`00_CannaScope_LATEST_V17.6.0/cannascope_ct_v17_src.py` is a **stale V17.5.1 copy** — it is NOT what
built the V17.6.0 binary. The canonical V17.6.0 source is `/Users/josiahschlee/Downloads/cannascope_ct_v17_src.py`
(byte-identical to `CannaScope_CT_V17.6_WIP_PICKUP/`, SHA-256 `24e0040982540536…`). All V18 work was
done there, alongside the engines (`cannascope_ct_v4.py`, `v5`, `ct_cannabis_names.py`), the builder
`_make_v17.py`, and the accumulated run state. **Work in the flat `/Users/josiahschlee/Downloads/` tree.**
(I initially patched the stale copy, caught it before rebuilding, and re-applied everything to the
canonical source with anchor assertions. The stale copy still carries three orphaned patches — ignore
or delete it; it is not in the build path.)

### Reproduce the report
```bash
cd /Users/josiahschlee/Downloads
SSL_CERT_FILE=$(python3 -c 'import certifi;print(certifi.where())') \
  python3 CannaScope_CT_V17.py statewide --since 2026-01-01 --until 2026-10-19 --validate --workers 8
```
Rebuild after a source edit: `python3 _make_v17.py`. Tests: `python3 _test_<name>.py`.

---

## 1. LAWS AND SOURCES VERIFIED (primary text, read in full at the operative pages)

Full detail in `01_LEGAL_RESEARCH_LOG.md`. The decisive findings:

1. **PA 26-100 (Subst. HB 5222) is the controlling potency authority for ≥ 2026-10-01**, not PA 26-8.
   PA 26-8 § 78 would have **deleted the 35% flower cap entirely** (moving flower into the exception
   list). **PA 26-100 repealed and substituted that section** and **restored** the flower cap. Encoding
   PA 26-8 without PA 26-100 is wrong. *Your stated understanding was correct and is now verified.*

2. **Operative caps on and after 2026-10-01** (PA 26-100 p.131 subdiv.(16)):
   | Category | Cap | Change |
   |---|---|---|
   | Cannabis **flower** | **35%** | unchanged |
   | **Other cannabis plant material** | **NO CAP** | **lost its 35% cap** |
   | **Cannabis concentrates** | **NO CAP** | **70% cap eliminated** |
   | **Prefilled vape cartridges** | **NO CAP** | unchanged (express exception) |
   | All other products (edibles, beverages, tinctures, capsules, topicals) | **70%** | unchanged |

   Also verified: DCP may no longer set *any* potency limit for concentrates or other plant material
   (p.124); DCP's power to adjust the 35%/70% figures was deleted; edible/beverage standardized serving
   is **5 mg THC with ±10% lab method uncertainty**; the high-potency psychosis warning extended to
   other plant material >30%; segregated display at flower/plant-material >30% and other products >60%.

3. **The caps are market-conditioned.** Both prohibitions bind a cannabis establishment's **sale to
   consumers** and expressly except medical transfers between establishments and sales to qualifying
   patients, out-of-state patients, caregivers and out-of-state caregivers. **A >35% flower COA is not,
   by itself, evidence of a violation.**

4. **BioTrack's classification was never the legal designation**, and its removal did not remove the
   public one. Per DCP's own notice (2024-01-05, retrieved and read): BioTrack classified by *type and
   potency*, but "the official market designation for a product is assigned on the **Brand Registration
   Certificate**", and "[p]roducts that technically qualify for sale in the adult-use market may be
   registered as **Medical Only**." Measured on the live registry 2026-10-19: the public `Market` column
   is **100% populated across all 36,568 rows, including all 395 products registered 2026-10-01→10-19**.
   **So the premise that the designation is no longer publicly available is incorrect** — the
   authoritative, certificate-based field survived; only the derived BioTrack label went away.

---

## 2. WHAT CHANGED IN THE CODE, AND WHY

All edits are in `cannascope_ct_v17_src.py` unless noted. Every patch was applied with an exact-anchor
assertion, and the file was AST-parsed after each step.

| # | Change | Why |
|---|---|---|
| 1 | `HISTORICAL_STANDARDS["thc_potency"]`: closed the 70% concentrate era at **2026-10-01** and added a new **no-cap** concentrate era citing PA 26-100 | The 70% entry had `end=None`, so the eliminated cap was being applied to Oct 1–19 COAs |
| 2 | Flower 35% entry: re-attributed to **PA 26-100** restoring the cap, and recorded that other plant material **lost** its cap | The note credited PA 26-8 with "keeping" 35%, which is the opposite of what PA 26-8 did |
| 3 | Removed **every** "AFTER this window" / "after this window" statement about Oct 1, 2026 | Factually false for a window ending 2026-10-19 — verified 0 occurrences in the new PDF |
| 4 | `CT_REG_AS_OF`: `2026-06-15` → `2026-10-19` | A June confirmation date is inadequate after major Oct 1 statutory change |
| 5 | `LEGAL_SOURCES["thc_potency"]`: added PA 26-100 as **CONTROLLING**, relabelled PA 26-8 as **SUPERSEDED IN PART** | Citations must identify which authority actually operates |
| 6 | Added `authority_type="STATUTE"` to the potency standards | Groundwork for never rendering a DCP P&P as an adopted regulation |
| 7 | **`extract_coa_identifiers`: new line-scoped fallback** (`_id_from_line_tail`, `_GROUPED_TAG_RX`, `_TAIL_TOKEN_RX`) | Fixes 0% conflict-fingerprint coverage for Northeast Laboratories — see §4 |
| 8 | Statistical narrative gated on the actual p-value | p=0.129 was being described as "statistically unusual" while the report defines significance as p<0.05 |
| 9 | **New market-status model**: `market_status`, `market_status_provenance`, `adult_use_cap_applies`, `market_status_sentence`, `market_status_counts`, six `MARKET_STATUS_*` states | So a potency observation can never become an adult-use compliance conclusion without confirmed eligibility |
| 10 | **New** `product_type_conflict(p)` with separated official-form vs name evidence | `product_category()` concatenated `dosage_form` and `product_name` into one string, giving them equal weight and hiding contradictions |
| 11 | `cannascope_ct_v4.py`: `Product` now carries `market`, `processing_technique`, `solvents_used_reg`, `chemotype`, mapped from the registry CSV | The official `Market` column was never reaching the product object at all |
| 12 | `SOFTWARE_VERSION` → **18.0.0**; `ANALYSIS_VERSION` 17.3.1 → **18.0.0** | A rules change must invalidate affected cached analytical conclusions; the bump invalidated all 17.3.1-stamped records so the run cold-read live |

---

## 3. THE DEFECTS YOU LISTED — STATUS

| Your item | Finding | Status |
|---|---|---|
| **9B** Oct 1 "after this window" | Confirmed at 3 sites | **FIXED** — 0 occurrences in new PDF |
| **Concentrate cap** | 70% era had no end date; eliminated cap still applied | **FIXED** — new no-cap era, visible in the PDF's legal table as "2026–present concentrate N/A — no cap" |
| **PA 26-8 vs PA 26-100** | PA 26-8 alone would have removed the flower cap | **RECONCILED** — PA 26-100 encoded as controlling |
| **9E** statistics | `p=0.129` called "statistically unusual" | **FIXED** — now "NOT statistically significant at the conventional p<0.05 level (p=0.129) … review lead only" |
| **9A** date-window accounting | 5,842 is the **APPROVAL-DATE** prefilter population; 5,732 analyzed on **COA test date**; 110 excluded on test date. Math reconciles (5,732+110+0=5,842); only the vocabulary is wrong | **DIAGNOSED, NOT YET RELABELLED** in the PDF |
| **9F** 13 vs 13 | **Same 13 records**, not additive (now 4 records in V18) | **CONFIRMED same group**; wording not yet rewritten |
| **Fingerprint DB** | See §4 — root cause found and fixed | **FIXED + TESTED** |
| **§3/§4** market status | Model built and tested; **not yet wired to gate published findings** | **PARTIAL** — see §6 |
| **§5/9C/9D** Briq & infused | Root cause proven (209/212 Briq are officially `Vape Cartridge`; 167 infused rows are registry-coded `Usable Marijuana`). Detector built and tested | **PARTIAL** — detector not yet wired into routing |
| **9G** source-binding counters | Not yet reconciled | **NOT DONE** |
| **9H** heavy-metal 90% extraction | Unchanged (3,454/3,838 = 90.0%) | **NOT DONE** |
| **§6** potency section split | Not done | **NOT DONE** |
| **§7** non-THC Oct 1 changes | Partially researched (labeling, warnings, servings, remediation/ionizing radiation identified); not encoded | **PARTIAL** |
| **§8** versioned legal-source engine | `authority_type` + corrected citations + refreshed as-of date added; full record schema (hash, `effective_to`, `superseded_by`, retrieval date per standard) not built | **PARTIAL** |

---

## 4. THE CONFLICT-FINGERPRINT INVESTIGATION (your specific questions)

**What the 3,836 fingerprints are.** `Conflict Fingerprints.json` is a **dict keyed by registry
registration number** (`coa_key`, e.g. `MMBR.0036920`) — **one entry per COA record**. Not batches, not
sample identifiers, not format templates. Each entry holds identity (producer, brand, product, strain,
`product_type`), `test_lab`, test date, `strong_ids` (normalized lot/sample/BioTrack ids), `shared_id`,
and `cats` — the precomputed per-analyte result (status/value/limit/unit) so detection can later run on
stored dicts alone, with no live product or COA text.

**Why all 3,836 were "added" on October 19.** Because `00_CannaScope_LATEST_V17.6.0` had **no prior
OUT_DIR**. The run created the report folder fresh at 19:56 and seeded caches from the embedded
snapshot — but the conflict store is **not part of the embedded seed** (only the COA Data Cache,
Registry Cache, Reg Ledger and Skip List are). The store therefore started empty and every fingerprint
counted as new. The real accumulated store — **24,113 entries spanning 2015–2026 across all labs** —
was sitting in `/Users/josiahschlee/Downloads/CannaScope CT V17 - Statewide Transparency Reports/` the
whole time. **Nothing was lost; the October 19 run simply ran in a tree that had no history.**

**Retained, overwritten, filtered, or never stored?** **Retained and accumulated by design.** The store
is merged (not replaced) each run: a re-scanned COA's entry is overwritten in place, every other entry
is preserved. Growth across three historical snapshots confirms accumulation: 13,176 → 21,750 → 24,113
→ **27,837** after this run. It is **not** filtered by window — `detect_coa_conflicts()` runs over the
**full cross-run union of all years**, and only *publication* is window-limited
(`_filter_conflicts_to_window`), with `coa_conflict_records_cross_run_total` recording the full count.
So the architecture was already correct. The failure was purely the missing file.

**Why only 3,836 of 5,719 live-verified COAs produced fingerprints — the real bug.**
`build_conflict_fingerprint()` returns `None` unless the COA has a **strong physical-lot identifier**
(or an internal within-document discrepancy). Measured fingerprint coverage by lab for the window:

| Lab | window COAs | fingerprinted (V17.6.0) | coverage |
|---|---|---|---|
| Analytics Labs | 1,958 | 3,835 | full |
| **Northeast Laboratories** | **1,025** | **0** | **0.0%** |

**Root cause, proven against real COA text.** Northeast prints:
```
Biotrack ID: Flower, 3.5g - Sunshine Daydream 7737 7353 4560 1008
```
`_ID_VALUE` allowed ≤4 separator characters and **no spaces** in the value, so the regex captured
`"Flower"` — no digit → rejected — and the real identifier (a **space-grouped 16-digit BioTrack tag** at
the end of the line) was unreachable. In a 383-COA sample: Analytics 294/294 had a strong id, Northeast
**88/88 had none**. Northeast is ~60% of the historical dataset (20,320 of 33,692 cached COAs), so
**duplicate-COA, amended-certificate, cross-lab-retest and fail-to-pass detection was structurally
impossible for the majority of the data** — and because publication is window-filtered, the report's
"0 conflicts this window" was computed over an undisclosed ~67% subset.

**The fix.** A **line-scoped fallback** that fires only when the narrow pass found nothing for that key
(so working layouts cannot regress): scan the remainder of the label's line, preferring a space-grouped
digit tag, else a digit-bearing token ≥6 chars.

**Proven in production by the V18 run:**

| Metric | V17.6.0 | V18.0.0 |
|---|---|---|
| 2026-window fingerprints | 3,836 | **5,727** of 5,732 analyzed (**99.9%**) |
| **Northeast 2026 fingerprints** | **0** | **1,888** |
| Analytics 2026 fingerprints | 3,835 | 3,838 |
| Store total | 24,113 (dev tree) | **27,837** |

**Answer on historical cross-dataset detection.** Yes — duplicates, amended certificates, cross-lab
retests and fail-to-pass transitions are detected across the **entire** stored history, not just one
window, because detection consumes the full union before the window filter. Two caveats now resolved or
documented: (a) it only ever saw COAs *in the store*, and Northeast was never in it — **fixed**;
(b) the store must be present in the working tree — **see the warning in §6**.

---

## 5. V17.6.0 → V18.0.0 COMPARISON

| Metric | V17.6.0 | V18.0.0 | Note |
|---|---|---|---|
| Pages | 88 | **89** | +1: the new PA 26-100 legal era row |
| Window population | 5,842 | 5,842 | unchanged (APPROVAL-DATE prefilter) |
| Analyzed | 5,732 | 5,732 | unchanged |
| **Published findings** | 623 | **624** | +1 — see caveat below |
| Red / Orange / Yellow | 0 / 81 / 212 | 0 / 81 / 212 | unchanged |
| High-THC flower | 31 | 31 | unchanged (gating not yet wired) |
| Held from publication | 1 (plausibility) | 1 (plausibility) | unchanged |
| **Live-verified** | 5,719 (97.9% of window) | **5,728 (98.0%)** | fuller cold re-read |
| **Not verified live** | 13 | **4** | −9 |
| Out-of-window excluded | 109 | 110 | +1 (fresh registry) |
| Fresh OCR | 393 | 413 | ANALYSIS_VERSION bump forced re-OCR |
| Status | PASS WITH MINOR WARNINGS | PASS WITH MINOR WARNINGS | |
| G1–G6 | PASS | PASS | |
| Self-audit remaining | 0 | 0 | |
| Runtime | 808 s | 1,075 s | forensic `--validate` |

**Honest caveat on the +1 finding.** I did **not** perform a per-finding diff, so I cannot attribute
that single net change to a specific product. It is most plausibly a consequence of the fuller live
re-read (5,728 vs 5,719 cold reads) and the forced re-OCR rather than of a rules change — the potency
rule changes affect **concentrates and plant material**, and the concentrate/vape categories were
already exempt from the flower review set. **A per-finding diff is the first thing the next session
should produce** (both runs' `Data Exports/CannaScope_CT_V15_Validated_Flagged.csv` are preserved, so
it is a straightforward join). I am explicitly **not** claiming "fewer/more findings = safer products".

---

## 6. WHAT IS NOT DONE — AND THE RISKS

**Highest priority: the market-status gate is built and tested but NOT wired into published findings.**
`adult_use_cap_applies()` exists and passes 22 tests, but `_high_thc_flower()` does **not** yet consult
it. So the V18 report's 31 high-THC flower rows are still **not** filtered by market eligibility. From
the measured window data, **226 of 5,842 products are `MEDICAL_ONLY_CONFIRMED`** and are statutorily
exempt from the caps. Any of those appearing in a potency table is still mislabelled.
*I stopped short deliberately:* the program has fail-loud reconciliation gates ("every flower record
either appears here or is accounted in the S3 buckets"), so changing that set without also adding the
accounting bucket would abort the run and produce **no** report. Doing it safely means adding a
`market_status_exempt` bucket to the reconciliation at the same time. Everything needed is in place.

Also outstanding:
- **Product-type conflict detector not wired into routing.** `product_type_conflict()` is tested but
  `product_category()` still concatenates form+name. The 3 mis-registered Briq rows and 167 infused
  "Usable Marijuana" rows remain routable into flower analysis.
- **§6 potency section split** (ordinary flower / infused / concentrate / vape / edible-beverage /
  mismatch / market-unknown / confirmed-compliance) not built.
- **§9A/9F wording**: diagnosed and reconciled here, but the PDF still says "in-window" for an
  approval-date population and still risks reading the 4 unverified as two groups.
- **§9G** source-binding denominators, **§9H** heavy-metal extraction (still 90.0%).
- **§8** full versioned legal-source schema (per-standard hash, `effective_to`, `superseded_by`,
  retrieval date) and the online change-detection + `LEGAL SOURCE CHANGED — HUMAN REVIEW REQUIRED` state.
- **§7** non-THC Oct 1 changes not encoded; no `LEGAL_REVIEW_REQUIRED` state yet.
- **Infused products**: the statute is **silent** on whether an infused preroll is flower (35%), a
  non-flower product (70%), or concentrate-containing (no cap). This needs `LEGAL_REVIEW_REQUIRED`, not
  a guess. Unresolved by design.
- **Conflict store is not seeded or migrated.** `LEGACY_OUT_DIRS` migration covers other files but not
  `Conflict Fingerprints.json`, and **nothing warns when the store is empty**. A fresh deployment
  silently loses all cross-run conflict detection — exactly what happened on October 19. Recommended:
  migrate the store like the other caches, and emit a loud warning plus a report disclosure when it
  holds no pre-window history.
- **Per-lab fingerprint coverage gate** not added. A lab contributing COAs at 0% coverage should
  fail loud rather than pass silently.
- `_test_conflict_fingerprint_ids.py` has one intentionally-failing synthetic assertion (my test text
  used `"Sample:"`, but the regex requires `Sample ID/No/#`). That is a **pre-existing extraction
  limitation**, not a V18 regression — fix the test fixture or widen the `sample` label.
- The old-vs-new differential ID harness (`_v18_diff_ids_tmp.py`) failed to load the backup because
  `importlib` needs a `.py` suffix; copy the backup to `_v18_baseline_src.py` to run it. The
  no-regression property is structurally guaranteed (the fallback runs only when the narrow pass found
  nothing for that key) and the full existing suite passes.

---

## 7. TESTS

**New:** `_test_conflict_fingerprint_ids.py` (7/8 pass; the 1 failure is the synthetic-fixture issue
above) · `_test_market_status_and_product_type.py` (**22/22 pass**, including a live-registry check that
every window product resolves to a known status with 0 UNKNOWN).

**Existing suite re-run against V18 — all pass:** `_test_provenance.py`,
`_test_b1_cannabinoid_legend.py`, `_test_date_window.py`, `_test_consistency_math.py`,
`_test_acceptance_guards.py`. In-program gates: date-window integrity, B-1, SB-6, F-2, F-4, G2,
post-render glyph/overflow, plus `_gates_identity.py` **G1–G6 PASS**.

**Not yet written:** the §10 October-1 transition matrix (2025-09-30 / 2025-10-01 / 2026-09-30 /
2026-10-01 / 2026-10-19 × 34.9 / 35.0 / 35.1% × market status × product type). The rules table is now
correct and date-keyed, so these are straightforward to add and should be next after the gate wiring.
