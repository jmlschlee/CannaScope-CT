#!/usr/bin/env python3
"""V18 regression: conflict-fingerprint IDENTIFIER COVERAGE.

Guards the demonstrated V17.6.0 defect in which Northeast Laboratories COAs produced ZERO
conflict fingerprints (0.0% coverage of 1,025 window COAs), because labeled-identifier
extraction captured only the first token after the label and the value class excluded spaces:

    "Biotrack ID: Flower, 3.5g - Sunshine Daydream 7737 7353 4560 1008"
     ^^^^^^^^^^^  ^^^^^^ captured, no digit -> rejected      ^^^^^^^^^^^^^^^^^^^ real tag, unreachable

build_conflict_fingerprint() returns None without a strong identifier, so every such COA was
silently excluded from duplicate / amended-certificate / cross-lab-retest / fail-to-pass
detection -- across ~60% of the historical dataset.

Run:  python3 _test_conflict_fingerprint_ids.py
"""
import importlib.util
import re
import sys

spec = importlib.util.spec_from_file_location("cs_src", "cannascope_ct_v17_src.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

extract = cs.extract_coa_identifiers
norm = cs._norm_id
STRONG_FIELDS = cs._STRONG_ID_FIELDS


def strong_ids(text):
    """Mirror of _strong_ids(p) but driven from raw COA text (>=6 alnum, digit-bearing)."""
    ids = extract(text)
    out = set()
    for f in STRONG_FIELDS:
        v = ids.get(f)
        if v:
            n = norm(v)
            if len(n) >= 6:
                out.add(n)
    return out


FAILURES = []
PASSES = []


def check(name, cond, detail=""):
    (PASSES if cond else FAILURES).append(name)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail and not cond else ""))


# ───────────────────────── 1. THE REGRESSION CASE (Northeast) ─────────────────────────
NE = """Northeast Laboratories Inc.
Certificate of Analysis
Biotrack ID: Flower, 3.5g - Sunshine Daydream 7737 7353 4560 1008
Per Sample >= 0.5 g Below Action Limits Below Action Limits LC & GC - MS/MS
NOTE: Results are for sample(s) submitted to Northeast Laboratories Inc. on 5/28/2026
"""
ne_ids = extract(NE)
ne_strong = strong_ids(NE)
print("\n== 1. Northeast space-grouped BioTrack tag (the demonstrated defect) ==")
print(f"   extracted ids : {ne_ids}")
print(f"   strong ids    : {ne_strong}")
check("Northeast COA yields at least one strong identifier", bool(ne_strong),
      "still zero -> conflict detection remains structurally impossible for Northeast")
check("Northeast tag normalizes to the full 16-digit BioTrack UID",
      "7737735345601008" in ne_strong, f"got {ne_strong}")
check("the description word 'Flower' is NOT captured as an identifier",
      not any("FLOWER" in i for i in ne_strong), f"got {ne_strong}")

# ───────────────────────── 2. NO REGRESSION (Analytics inline style) ─────────────────────────
# NOTE: the `sample` label pattern deliberately requires "Sample ID/No/#" (or "Lab Sample" /
# "Order No"), NOT a bare "Sample". That is intentional: real COAs contain prose such as
# "Per Sample >= 0.5 g Below Action Limits", and a bare-"Sample" label would capture a limit value
# out of that sentence. Real Analytics COAs print a labeled sample id, which is why 3,838 Analytics
# fingerprints in the 2026 window all carry strong_ids.
AN = """Analytics Labs
Sample ID: 2610ANSCT1301-8326
Lot 4688
Client: ADVANCED GROW LABS LLC
"""
an_ids = extract(AN)
an_strong = strong_ids(AN)
print("\n== 2. Analytics Labs inline style (must not regress) ==")
print(f"   extracted ids : {an_ids}")
print(f"   strong ids    : {an_strong}")
check("Analytics sample id still extracted", "2610ANSCT13018326" in an_strong, f"got {an_strong}")
check("Analytics lot id still extracted", any(i == "4688" or "4688" in i for i in an_strong) or "lot" in an_ids,
      f"ids={an_ids}")

# ───────────────────────── 3. NO FALSE POSITIVES ─────────────────────────
NONE_TXT = """Certificate of Analysis
Batch: n/a
Sample ID:
Notes: sample was received in good condition.
"""
np_strong = strong_ids(NONE_TXT)
print("\n== 3. No identifier present -> must stay empty ==")
print(f"   strong ids    : {np_strong}")
check("no strong identifier invented when none exists", not np_strong, f"got {np_strong}")

PROSE = """Certificate of Analysis
The batch of material described herein was analyzed for microbial contaminants.
This lot complies with all applicable action limits.
"""
pr_strong = strong_ids(PROSE)
print("\n== 4. Prose using 'batch'/'lot' as ordinary words -> must stay empty ==")
print(f"   strong ids    : {pr_strong}")
check("prose mentioning batch/lot yields no identifier", not pr_strong, f"got {pr_strong}")

# ───────────────────────── 5. HYPHEN-GROUPED AND OTHER TAG SHAPES ─────────────────────────
HY = "Package Tag: Premium Flower 1A40 1030 0001 2345 6789\n"
hy_strong = strong_ids(HY)
print("\n== 5. Tag preceded by description, 4+ digit groups ==")
print(f"   strong ids    : {hy_strong}")
check("grouped tag after a description is captured", bool(hy_strong), f"got {hy_strong}")

# ───────────────────────── SUMMARY ─────────────────────────
print("\n" + "=" * 70)
print(f"  {len(PASSES)} passed, {len(FAILURES)} failed")
if FAILURES:
    print("  FAILED: " + ", ".join(FAILURES))
    print("=" * 70)
    sys.exit(1)
print("  ALL PASS")
print("=" * 70)
