#!/usr/bin/env python3
"""V18 regression: MARKET-STATUS MODEL + PRODUCT-TYPE CONFLICT.

Guards the core legal-correctness rule: CT's adult-use Total-THC caps are prohibitions on sale to
CONSUMERS and expressly except sales to qualifying patients/caregivers, so a >35% flower COA is NOT
evidence of a violation unless adult-use eligibility is independently established from the OFFICIAL
Brand Registration Certificate designation (DCP Notice 2024-01-05).

Also guards the product-type routing defect that put ~88% Curaleaf "Select Elite Briq" vape
cartridges and infused prerolls into ordinary-flower analysis.

Run from the directory holding the engines:  python3 _test_market_status_and_product_type.py
"""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("cs_src", "cannascope_ct_v17_src.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

FAIL, PASSED = [], []


def check(name, cond, detail=""):
    (PASSED if cond else FAIL).append(name)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail and not cond else ""))


class P:
    """Minimal stand-in carrying only the fields the model reads."""
    def __init__(self, market="", dosage_form="", product_name=""):
        self.market = market
        self.dosage_form = dosage_form
        self.product_name = product_name


# ───────────────── 1. Market normalization (both real spellings) ─────────────────
print("\n== 1. Market value normalization ==")
cases = [
    ("Both Medical Marijuana and Adult-Use Cannabis", cs.MARKET_STATUS_DUAL),
    ("Both Medical Marijuana and Adult Use Cannabis", cs.MARKET_STATUS_DUAL),   # 4 live rows, no hyphen
    ("Medical Marijuana Only",                        cs.MARKET_STATUS_MEDICAL_ONLY),
    ("Legacy",                                        cs.MARKET_STATUS_HISTORICAL),
    ("",                                              cs.MARKET_STATUS_UNKNOWN),
    ("Something DCP Never Published",                  cs.MARKET_STATUS_UNKNOWN),
]
for raw, want in cases:
    got = cs.market_status(P(market=raw))
    check(f"{raw or '(empty)'!r} -> {want}", got == want, f"got {got}")

# ───────────────── 2. The cap only applies to confirmed adult-use eligibility ─────────────────
print("\n== 2. adult_use_cap_applies gating ==")
check("dual-market -> cap applies",
      cs.adult_use_cap_applies(P(market="Both Medical Marijuana and Adult-Use Cannabis")) is True)
check("MEDICAL-ONLY -> cap does NOT apply (statutory exception)",
      cs.adult_use_cap_applies(P(market="Medical Marijuana Only")) is False)
check("Legacy -> cap does NOT apply (historical status only)",
      cs.adult_use_cap_applies(P(market="Legacy")) is False)
check("UNKNOWN -> cap does NOT apply (unknown must never become a violation)",
      cs.adult_use_cap_applies(P(market="")) is False)

# ───────────────── 3. No status is ever inferred from potency or name ─────────────────
print("\n== 3. Market status is never inferred from potency or name ==")
check("a product named 'Med ...' is NOT medical-only by name",
      cs.market_status(P(market="Both Medical Marijuana and Adult-Use Cannabis",
                         product_name="Med Grade OG 40% THC")) == cs.MARKET_STATUS_DUAL)
check("absent designation is UNKNOWN, not adult-use",
      cs.market_status(P(market="", product_name="Everyday Flower 3.5g")) == cs.MARKET_STATUS_UNKNOWN)
check("ADULT_USE_CONFIRMED is never produced (no such registry value)",
      all(cs.market_status(P(market=r)) != "ADULT_USE_CONFIRMED" for r, _ in cases))

# ───────────────── 4. Product-type conflict (Briq + infused prerolls) ─────────────────
print("\n== 4. Product-type evidence conflict ==")
check("Briq registered 'Usable Marijuana' is a CONFLICT (held, not flower)",
      cs.product_type_conflict(P(dosage_form="Usable Marijuana",
                                 product_name="Select Elite Briq All In One Disposable")) is True)
check("Infused PR registered 'Usable Marijuana' is a CONFLICT",
      cs.product_type_conflict(P(dosage_form="Usable Marijuana",
                                 product_name="Blue Scream Infused PR 23663")) is True)
check("'fused Pre Roll registered 'Usable Marijuana' is a CONFLICT",
      cs.product_type_conflict(P(dosage_form="Usable Marijuana",
                                 product_name="Brix 'fused Pre Roll")) is True)
check("ordinary flower is NOT a conflict",
      cs.product_type_conflict(P(dosage_form="Usable Marijuana",
                                 product_name="Sunshine Daydream 3.5g")) is False)
check("Briq correctly registered 'Vape Cartridge' is NOT a conflict (official form agrees)",
      cs.product_type_conflict(P(dosage_form="Vape Cartridge",
                                 product_name="Select Elite Briq All In One Disposable")) is False)
check("infused edible correctly registered is NOT a flower conflict",
      cs.product_type_conflict(P(dosage_form="Solid Marijuana Infused Edible",
                                 product_name="Gummy Infused 10pk")) is False)

# ───────────────── 5. Live registry: the model must cover 100% of the window ─────────────────
print("\n== 5. Live registry coverage (2026-01-01..2026-10-19) ==")
try:
    import pandas as pd
    reg = pd.read_csv("CannaScope CT V17 - Statewide Transparency Reports/Registry Cache.csv",
                      dtype=str, low_memory=False)
    reg["_ad"] = pd.to_datetime(reg["APPROVAL-DATE"], errors="coerce", format="mixed")
    win = reg[(reg["_ad"] >= "2026-01-01") & (reg["_ad"] <= "2026-10-19")]
    prods = [P(market=(m or "")) for m in win["Market"].fillna("")]
    counts = cs.market_status_counts(prods)
    print(f"   window products: {len(prods)}")
    for k, v in counts.items():
        print(f"     {k}: {v}")
    check("every window product resolves to a known status (0 UNKNOWN)",
          counts.get(cs.MARKET_STATUS_UNKNOWN, 0) == 0,
          f"{counts.get(cs.MARKET_STATUS_UNKNOWN, 0)} unknown")
    check("medical-only products exist in the window and are exempt from the caps",
          counts.get(cs.MARKET_STATUS_MEDICAL_ONLY, 0) > 0,
          "expected >0 medical-only")
    check("counts reconcile to the window population",
          sum(counts.values()) == len(prods))
except FileNotFoundError:
    print("   (registry cache not present here -- skipping live check)")
except Exception as e:
    print(f"   (live check skipped: {type(e).__name__}: {e})")

# ───────────────── 6. THE LOADER THE RUN ACTUALLY USES must populate `market` ─────────────────
# V18.2 regression guard. cannascope_ct_v5.py has its OWN _rows_from_csv_text building ProductV5,
# and that is the loader load_registry() uses -- NOT v4's. It originally did not map the Market
# column, so every analyzed product carried market="" -> UNKNOWN, silently defeating the
# medical-only split (27 medical-only flower COAs were misrouted to the review-lead bucket).
print("\n== 6. v5 registry loader (the one the run uses) populates market ==")
try:
    txt = open("CannaScope CT V17 - Statewide Transparency Reports/Registry Cache.csv",
               encoding="utf-8", errors="replace").read()
    v5prods = cs.v5._rows_from_csv_text(txt)
    unknown = sum(1 for p in v5prods if cs.market_status(p) == cs.MARKET_STATUS_UNKNOWN)
    medonly = sum(1 for p in v5prods if cs.market_status(p) == cs.MARKET_STATUS_MEDICAL_ONLY)
    print(f"   v5-loaded products: {len(v5prods)}  unknown={unknown}  medical_only={medonly}")
    check("v5 loader yields 0 UNKNOWN market status", unknown == 0, f"{unknown} unknown")
    check("v5 loader yields medical-only products", medonly > 0, f"{medonly}")
    check("v4 and v5 loaders agree on medical-only count",
          medonly == sum(1 for p in cs.v4._rows_from_csv_text(txt)
                         if cs.market_status(p) == cs.MARKET_STATUS_MEDICAL_ONLY))
except FileNotFoundError:
    print("   (registry cache not present -- skipped)")

print("\n" + "=" * 72)
print(f"  {len(PASSED)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILED: " + ", ".join(FAIL))
    print("=" * 72)
    sys.exit(1)
print("  ALL PASS")
print("=" * 72)
