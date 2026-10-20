# CannaScope CT — Laboratory Reporting Precision Audit
## Analytics Labs vs Northeast Laboratories (and AltaSci), microbial results

**Prepared:** 2026-10-19 · **Software:** CannaScope CT V18.5.1
**Dataset:** the embedded COA measurement cache (33,692 COAs), **58,753** microbial result records
(yeast-&-mold + total aerobic bacteria). Laboratories are **never pooled** for any precision figure.
**Machine-readable:** `lab_reporting_precision.csv`, `lab_nondetect_patterns.csv`,
`lab_precision_by_magnitude.csv` in each run's `Data Exports/`.

---

## 0. THE DIRECT ANSWER

> **Which laboratory reports more precise microbial measurements?**
> **It reverses with concentration, and that reversal is the central finding.**
> * **At low concentrations (<1,000 CFU/g) Northeast Laboratories is finer.** 38.2% of its
>   measurements fall on a 50 CFU/g grid, versus 6.2% for Analytics Labs. Northeast resolves to
>   **50 CFU/g**; Analytics effectively resolves to **100 CFU/g**.
> * **At high concentrations (≥10,000 CFU/g) Analytics Labs is finer.** Analytics retains roughly
>   **3 significant figures** — only 33.5% of its high values are exact multiples of 1,000 — while
>   **99.7%** of Northeast's are, i.e. Northeast rounds to **2 significant figures**.
>
> **Which rounds more frequently?** **Northeast, at high concentrations** (99.7% on an exact 1,000
> grid) — and that is precisely the range CannaScope's near-limit screen operates in.
> **Analytics rounds more coarsely at low concentrations** (93.5% on a 100 grid, and 98.2% for its
> aerobic panel).
>
> **Do these differences affect CannaScope's existing findings?** **Yes — one demonstrated defect,
> now fixed.** See §4.
>
> **Is there any evidence of manipulation by either laboratory?** **No.** Every pattern measured is
> fully explained by reporting resolution and detection-limit convention. Northeast's near-limit
> values are distributed *uniformly* across its own grid (95,000 ×5 · 96,000 ×5 · 97,000 ×5 ·
> 98,000 ×4 · 99,000 ×4) — that is resolution, not threshold-hugging. **No finding in this audit
> supports an allegation of dishonesty against any laboratory.**

---

## 1. POPULATION, AND THE NON-DETECT PROBLEM FIRST

Of 58,753 microbial result records, **46,649 (79.4%) are non-detects** — results printed as
`<100 CFU/g` or similar. They are **upper bounds, not measurements.**

| Laboratory | analyte | records | non-detects | % non-detect |
|---|---|---|---|---|
| Northeast Laboratories | aerobic | 20,222 | 15,350 | 75.9% |
| Northeast Laboratories | yeast & mold | 20,157 | 14,589 | 72.4% |
| Analytics Labs | aerobic | 4,432 | 4,045 | 91.3% |
| Analytics Labs | yeast & mold | 4,509 | 3,378 | 74.9% |
| AltaSci Laboratories | aerobic | 4,729 | 4,654 | **98.4%** |
| AltaSci Laboratories | yeast & mold | 4,698 | 4,630 | **98.6%** |

### The parsing fact that matters most
The parser stores a `<100` result as **`value = 100.0`** with a `_below_detect: True` flag. The flag
preserves the distinction, but the numeric field **is** the detection limit — true for **41,876 of
46,649 non-detects (89.8%)**.

**If any statistic read `value` without honouring that flag, the result would be a catastrophic
artificial spike at exactly 100:**

| Laboratory | "value = 100" if non-detects were included | genuine measurements of 100 |
|---|---|---|
| Analytics Labs | **7,483 (83.7% of all its records)** | 350 |
| Northeast Laboratories | **31,318 (77.6% of all its records)** | 1,529 |

**Audit result: CannaScope already handles this correctly.** `analyze_convenience_groupings()`
excludes non-detects explicitly (`if not e or not v5.is_quantified(e) or e.get("_below_detect"):
continue`), and the engine's finding logic gates on `_is_below_detect()` throughout. **No `<100` is
converted into a measurement of 100 anywhere in the statistics, and no non-detect is treated as an
exact value.** Every precision figure in this audit is computed on **genuine measurements only**.

---

## 2. NON-DETECT PATTERNS ARE THEMSELVES INFORMATIVE

The detection-limit vocabulary separates the three laboratories sharply.

| Laboratory | analyte | distinct LOD strings | dominant limit | dominance | regime |
|---|---|---|---|---|---|
| Northeast | aerobic | 4 | `<100` | **99.5%** | fixed reporting limit |
| Northeast | yeast & mold | 5 | `<100` | **99.5%** | fixed reporting limit |
| Analytics | aerobic | 3 | `<100` | 97.3% | fixed reporting limit |
| Analytics | yeast & mold | 2 | `<100` | 94.7% | fixed reporting limit |
| AltaSci | aerobic | **15** | `<106` | 50.5% | **variable / calculated** |
| AltaSci | yeast & mold | **10** | `<104` | 42.6% | **variable / calculated** |

AltaSci's limits include `<104`, `<105`, `<106`, `<20`, `<200`, `<2,000`, `<21,000`, `<21,900` —
**non-round values that move per sample**, the signature of a dilution-dependent *calculated* limit
rather than a fixed instrument floor. Northeast and Analytics both publish an essentially **fixed
`<100 CFU/g`** floor.

**Interpretation caveat:** AltaSci's COAs are predominantly **scanned images**, so its figures carry
**low extraction confidence**; some of its limit variety may be OCR noise rather than true method
variation. This is stated in the report rather than smoothed over.

---

## 3. REPORTING PRECISION ON GENUINE MEASUREMENTS

Genuine (non-detect-excluded) measurements: Northeast **10,440** · Analytics **1,516** · AltaSci **142**.

### Overall grid

| Laboratory | analyte | n | % mult. 100 | % mult. 50 | % not mult. 10 |
|---|---|---|---|---|---|
| Analytics | aerobic | 387 | **98.2%** | 1.3% | 0.3% |
| Analytics | yeast & mold | 1,129 | 77.9% | 16.1% | 1.8% |
| Northeast | aerobic | 4,872 | 75.9% | **21.3%** | 1.9% |
| Northeast | yeast & mold | 5,568 | 74.5% | **24.9%** | 0.2% |
| AltaSci | aerobic | 74 | 90.5% | 8.1% | 1.4% |
| AltaSci | yeast & mold | 68 | 88.2% | 5.9% | 5.9% |

### Grid by magnitude — where the reversal appears

| Laboratory | band | n | % exact ×1,000 | % ×100 | % ×50 | median sig. figs |
|---|---|---|---|---|---|---|
| Analytics | <1,000 | 883 | 0.0% | 93.5% | 6.2% | 1 |
| Analytics | 1,000–10,000 | 424 | 10.1% | 56.1% | 30.7% | 2 |
| Analytics | 10,000–50,000 | 156 | 25.0% | 91.7% | 1.3% | **3** |
| Analytics | 50,000–95,000 | 52 | 57.7% | 100.0% | 0.0% | 2 |
| Northeast | <1,000 | 6,351 | 0.0% | 59.3% | **38.2%** | 1 |
| Northeast | 1,000–10,000 | 2,998 | 12.7% | 99.8% | 0.0% | 2 |
| Northeast | 10,000–50,000 | 801 | **99.6%** | 100.0% | 0.0% | 2 |
| Northeast | 50,000–95,000 | 266 | **100.0%** | 100.0% | 0.0% | 2 |
| Northeast | ≥95,000 | 24 | **100.0%** | 100.0% | 0.0% | 2 |

**All measurements ≥10,000 CFU/g: Northeast 99.7% exact multiples of 1,000 (n=1,091) vs Analytics
33.5% (n=209).**

### Most frequent exact measured values (genuine only)

* **Analytics Labs** (n=1,516): 100 ×350 (23.1%) · 200 ×157 · 300 ×83 · 400 ×66 · 600 ×48 · 500 ×41
  · 700 ×37 · 900 ×26 — **no value ending in 50 in the top ten.** 332 distinct values.
* **Northeast Laboratories** (n=10,440): 100 ×1,529 (14.6%) · **150 ×868** · 200 ×718 · **250 ×464**
  · 300 ×385 · 400 ×314 · 500 ×280 · **350 ×273** · **450 ×236** · **550 ×201** — **five of the top
  ten end in 50.** 234 distinct values.
* **AltaSci** (n=142): 400 ×17 · 300 ×14 · 100 ×12 · 600 ×12 · 800 ×11 — 37 distinct values, low
  confidence (image-only COAs).

---

## 4. THE DEMONSTRATED DEFECT IN CANNASCOPE'S STATISTICS — AND THE FIX

`_cg_round_cluster()` measured the fraction of near-limit (95–100%-of-limit) values sitting within
±1.5% of a round 1,000 CFU/g mark, and fed up to **+10 points** into the Convenience Score.

**In the near-limit band, measured:**

| Laboratory | near-band values | within ±1.5% of a round 1,000 |
|---|---|---|
| Northeast Laboratories | 23 | **23 / 23 = 100%** |
| Analytics Labs | **1** | 1 / 1 = 100% |
| AltaSci Laboratories | 0 | — |

Because **1,000 CFU/g *is* Northeast's reporting resolution above 10,000**, the test returned a
**constant ≈1.0 for every Northeast group** with ≥3 near-band values. It was measuring **method
resolution and scoring it as suspicious rounding.**

**Fix implemented (V18.5.x).** `_cg_lab_grids()` now measures each laboratory's own high-value grid
from the data, and `_cg_round_cluster()` **suppresses the signal to 0.0** when that grid makes the
test uninformative (≥90% of a lab's ≥10,000 CFU/g values on an exact 1,000 grid, n≥20). The
suppression is **printed inline in the report** next to the affected grouping, naming the lab and the
measured percentage. Guarded by regression tests.

**Second finding on the same screen:** the near-limit population is tiny and lab-skewed. The
V17.6.0 narrative flagged **Curaleaf tested at Analytics Labs** on the strength of **1 near-band
result** — Analytics' *only* near-band value in the entire dataset. That is why its p-value was
**0.129**, and why V18.0.0 already corrected the wording from "statistically unusual" to
"**NOT statistically significant** at the conventional p<0.05 level … review lead only."

### Did any *published finding* change?
No contaminant or potency finding was added or removed by this fix. What changed is the **Convenience
Score** and the **narrative** attached to near-limit groupings: a fixed +10 is no longer applied to
Northeast groupings, and the suppression is disclosed. Because the score gates descriptive language
rather than findings, the correction removes a **false signal**, not a finding.

---

## 5. TESTING METHODS, AS PRINTED ON THE COAs

Read from cached COA text (sample sizes stated). These describe what the documents **print**, not
each laboratory's full validated method set.

| Laboratory | COAs sampled | Methods printed | Units |
|---|---|---|---|
| **Northeast Laboratories** | 60 | **AOAC**; **USP ⟨2021⟩**; **USP ⟨2022⟩**; **FDA BAM** | CFU/g |
| **Analytics Labs** | 50 | Accredited methodologies with a quality management system; **COAs print explicit per-analyte LOD *and* LOQ columns** ("LOD = Limit of Detection, LOQ = Limit of Quantitation, ND = Not Detected") | CFU/g |
| **AltaSci Laboratories** | 60 | AOAC / FDA BAM references visible; **COAs are predominantly image-only**, extraction OCR-degraded | CFU/g |

**Analytics Labs is the only laboratory in the dataset that publishes both LOD and LOQ per
analyte** — the most metrologically explicit reporting of the three, notwithstanding its coarser
low-concentration grid.

---

## 6. METHODOLOGICAL LIMITATIONS (stated in the PDF as well)

1. Figures describe what COAs in the dataset **print**, not validated method capability.
2. **No adjustment** for differences between laboratories in product mix, matrix, dilution, sample
   age, or submission volume. Northeast contributes 40,379 of 58,753 records (69%); Analytics 8,941;
   AltaSci 9,427. Volume differences alone change how many distinct values a lab can exhibit, so
   "% unique values" is **not** used as a precision measure here.
3. **AltaSci figures are low-confidence** (image-only COAs, OCR-degraded).
4. Non-detects are analysed separately and never mixed into measurement statistics.
5. Repeated measurements on the same lot are **not** independent; the near-limit screen's binomial
   model assumes independence, which multiple COAs per lot can violate. The screen already labels
   p ≥ 0.05 as not significant and caps low-N scores, but **a formal independence correction is not
   yet implemented** — recorded as remaining work.
6. **No causal or comparative quality claim** is made about any laboratory. Finer reporting
   resolution is not better analysis, and coarser resolution is not negligence.

---

## 7. WHAT CHANGED IN THE PROGRAM

| Change | File |
|---|---|
| `analyze_lab_precision()` — per-lab, per-analyte precision + non-detect profile; labs never pooled | `cannascope_ct_v17_src.py` |
| `_cg_lab_grids()` + grid-aware `_cg_round_cluster()` with inline suppression disclosure | `cannascope_ct_v17_src.py` |
| `LAB_METHOD_NOTES` — measured method observations with sample sizes and caveats | `cannascope_ct_v17_src.py` |
| New PDF section **"Laboratory Reporting Precision Comparison"** — side-by-side table, per-lab exact-value and LOD detail, methods, clickable example source COAs, limitations | `cannascope_ct_v17_src.py` |
| New exports: `lab_reporting_precision.csv`, `lab_nondetect_patterns.csv`, `lab_precision_by_magnitude.csv` | per-run `Data Exports/` |
| `round_cluster_note` carried through the convenience record and printed beside the affected grouping | `cannascope_ct_v17_src.py` |

**Still open:** the independence correction for repeated same-lot measurements (§6.5), and a
multiple-comparisons adjustment across producer×lab groupings.
