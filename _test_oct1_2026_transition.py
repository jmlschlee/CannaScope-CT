#!/usr/bin/env python3
"""V18 regression: the OCTOBER 1, 2026 POTENCY TRANSITION (and the 2025-10-01 boundary).

Primary-source basis (see _V18_LEGAL_AUDIT/01_LEGAL_RESEARCH_LOG.md, hashes in primary_sources/):

  CT PA 26-100 (Subst. HB 5222) p.131 subdiv.(16), effective 2026-10-01, which REPEALED AND
  SUBSTITUTED PA 26-8 section 78:
    (A) cannabis FLOWER  > 35% Total THC dry weight -> prohibited for sale to consumers
    (B) any cannabis product OTHER than flower and plant material > 70% -> prohibited,
        EXCEPT the 70% cap "shall not apply to the sale of cannabis concentrates, other cannabis
        plant material or prefilled cartridges for use in an electronic cannabis delivery system"
  PA 26-100 p.124 additionally forbids DCP from setting ANY dosage/potency/concentration limit for
  cannabis concentrates or other cannabis plant material.

  Prior law (PA 26-8 p.156 restating subdiv.(14)) capped flower OR OTHER PLANT MATERIAL at 35% and
  other products at 70%, excepting only prefilled cartridges.

  PA 26-8 standing ALONE would have DELETED the 35% flower cap (it moved flower into the exception
  list). It never operated in that form -- PA 26-100 superseded it. Encoding PA 26-8 without
  PA 26-100 is the specific error this test guards against.

Both prohibitions bind the SALE OF CANNABIS TO CONSUMERS and expressly except medical transfers
between establishments and sales to qualifying patients / out-of-state patients / caregivers, so
market eligibility gates every adult-use potency conclusion.

Run from the directory holding the engines:  python3 _test_oct1_2026_transition.py
"""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("cs_src", "cannascope_ct_v17_src.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

FAIL, OK = [], []


def check(name, cond, detail=""):
    (OK if cond else FAIL).append(name)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail and not cond else ""))


def limit_on(date, product_type):
    """(limit, no_cap) for the THC standard in force on `date` for `product_type`."""
    e = cs.standard_for("thc_potency", date, "", product_type)
    if not e:
        return (None, None)
    return (e.get("limit"), bool(e.get("no_cap")))


# ───────────────────────────── 1. THE ERA MATRIX ─────────────────────────────
print("\n== 1. Applicable Total-THC cap by test date and product type ==")
D = {
    "2025-09-30": (2025, 9, 30),
    "2025-10-01": (2025, 10, 1),
    "2026-09-30": (2026, 9, 30),
    "2026-10-01": (2026, 10, 1),
    "2026-10-19": (2026, 10, 19),
}
# (date, product_type) -> (expected_limit, expected_no_cap)
EXPECT = {
    # FLOWER: 30% -> 35% on 2025-10-01; STILL 35% on/after 2026-10-01 (PA 26-100 restored it)
    ("2025-09-30", "flower"):      (30, False),
    ("2025-10-01", "flower"):      (35, False),
    ("2026-09-30", "flower"):      (35, False),
    ("2026-10-01", "flower"):      (35, False),
    ("2026-10-19", "flower"):      (35, False),
    # CONCENTRATE: 60% -> 70% on 2025-10-01; cap ELIMINATED on 2026-10-01 (PA 26-100)
    ("2025-09-30", "concentrate"): (60, False),
    ("2025-10-01", "concentrate"): (70, False),
    ("2026-09-30", "concentrate"): (70, False),
    ("2026-10-01", "concentrate"): (None, True),
    ("2026-10-19", "concentrate"): (None, True),
    # VAPE: express statutory exception throughout -- never capped by percentage
    ("2025-09-30", "vape"):        (None, True),
    ("2026-09-30", "vape"):        (None, True),
    ("2026-10-01", "vape"):        (None, True),
    ("2026-10-19", "vape"):        (None, True),
}
for (dk, pt), (want_lim, want_nc) in sorted(EXPECT.items()):
    got_lim, got_nc = limit_on(D[dk], pt)
    desc = "no cap" if want_nc else f"{want_lim}%"
    check(f"{dk}  {pt:<12} -> {desc}",
          got_lim == want_lim and bool(got_nc) == want_nc,
          f"got limit={got_lim} no_cap={got_nc}")

# ───────────────── 2. THE TRANSITION ITSELF (the regression that mattered) ─────────────────
print("\n== 2. The 2026-10-01 transition ==")
c_before = limit_on(D["2026-09-30"], "concentrate")
c_after = limit_on(D["2026-10-01"], "concentrate")
check("concentrate cap EXISTS on 2026-09-30", c_before[0] == 70 and not c_before[1],
      f"got {c_before}")
check("concentrate cap is GONE on 2026-10-01", c_after[0] is None and c_after[1] is True,
      f"got {c_after}")
f_before, f_after = limit_on(D["2026-09-30"], "flower"), limit_on(D["2026-10-01"], "flower")
check("flower cap SURVIVES the transition at 35% (PA 26-100 restored it)",
      f_before[0] == 35 and f_after[0] == 35, f"before={f_before} after={f_after}")
check("flower is NOT left uncapped on/after 2026-10-01 (the PA 26-8-only error)",
      not f_after[1], "flower came back no_cap -- PA 26-8 encoded without PA 26-100")

# ───────────────── 3. NO SUPERSEDED RULE APPLIES AFTER ITS END DATE ─────────────────
print("\n== 3. No superseded rule leaks past its end date ==")
for cat_entries in [cs.HISTORICAL_STANDARDS.get("thc_potency", [])]:
    bad = []
    for e in cat_entries:
        if e.get("end") is None:
            continue
        # a date one day past the end must NOT resolve back to this entry
        end = e["end"]
        got = cs.standard_for("thc_potency", end, "", e.get("product_type") or "")
        if got is e:
            bad.append((e.get("product_type"), e.get("limit"), end))
    check("every dated era stops applying at its end date", not bad, f"leaked: {bad}")

check("exactly one open-ended (end=None) concentrate era exists",
      sum(1 for e in cs.HISTORICAL_STANDARDS["thc_potency"]
          if e.get("product_type") == "concentrate" and e.get("end") is None) == 1)
check("the open-ended concentrate era is the NO-CAP one",
      all(e.get("no_cap") for e in cs.HISTORICAL_STANDARDS["thc_potency"]
          if e.get("product_type") == "concentrate" and e.get("end") is None))

# ───────────────── 4. THE 35% BOUNDARY IS "GREATER THAN" ─────────────────
print("\n== 4. The 35% boundary ('greater than thirty-five per cent') ==")
check("THC_REVIEW_PCT is 35", cs.THC_REVIEW_PCT == 35, f"got {cs.THC_REVIEW_PCT}")
check("34.9% is NOT over the line", not (34.9 > cs.THC_REVIEW_PCT))
check("35.0% is NOT over the line (statute says 'greater than')", not (35.0 > cs.THC_REVIEW_PCT))
check("35.1% IS over the line", 35.1 > cs.THC_REVIEW_PCT)


# ───────────────── 5. MARKET ELIGIBILITY GATES THE CONCLUSION ─────────────────
class P:
    def __init__(self, market="", dosage_form="Usable Marijuana", product_name="Test Flower 3.5g"):
        self.market = market
        self.dosage_form = dosage_form
        self.product_name = product_name


print("\n== 5. Market eligibility gates the adult-use potency conclusion ==")
DUAL = "Both Medical Marijuana and Adult-Use Cannabis"
check("dual-market flower >35% IS eligible for adult-use review",
      cs.high_thc_flower_review_eligible(P(market=DUAL)) is True)
check("MEDICAL-ONLY flower >35% is NOT eligible (statutory exception)",
      cs.high_thc_flower_review_eligible(P(market="Medical Marijuana Only")) is False)
# V18.2: "eligible" now means "stays a REGISTRATION-CONSISTENCY review lead", NOT "is a violation".
# Flower above the cap that IS registered Medical Marijuana Only is lawful and leaves the lead set.
# Legacy / absent designations do NOT establish that the product is restricted to medical patients,
# so they remain review leads -- but the report never calls them violations.
check("LEGACY flower >35% stays a registration-consistency lead (not confirmed medical-only)",
      cs.high_thc_flower_review_eligible(P(market="Legacy")) is True)
check("UNKNOWN-market flower >35% stays a registration-consistency lead",
      cs.high_thc_flower_review_eligible(P(market="")) is True)
check("adult_use_cap_applies still refuses to treat UNKNOWN as adult-use eligible",
      cs.adult_use_cap_applies(P(market="")) is False)
check("adult_use_cap_applies still refuses to treat LEGACY as adult-use eligible",
      cs.adult_use_cap_applies(P(market="Legacy")) is False)
check("a misleading 'Med' NAME does not make a dual-market product medical-only",
      cs.high_thc_flower_review_eligible(P(market=DUAL, product_name="Med Grade OG")) is True)

print("\n== 6. Product-type conflict is held even when market is confirmed ==")
check("infused preroll registered as flower is HELD, not reviewed as flower",
      cs.high_thc_flower_review_eligible(
          P(market=DUAL, product_name="Blue Scream Infused PR 23663")) is False)
check("Briq registered as flower is HELD, not reviewed as flower",
      cs.high_thc_flower_review_eligible(
          P(market=DUAL, product_name="Select Elite Briq All In One Disposable")) is False)
check("Briq correctly registered as Vape Cartridge is not a flower row at all",
      cs.product_type_conflict(
          P(market=DUAL, dosage_form="Vape Cartridge",
            product_name="Select Elite Briq All In One Disposable")) is False)
check("ordinary dual-market flower is unaffected",
      cs.high_thc_flower_review_eligible(
          P(market=DUAL, product_name="Sunshine Daydream 3.5g")) is True)

print("\n" + "=" * 74)
print(f"  {len(OK)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILED: " + "; ".join(FAIL))
    print("=" * 74)
    sys.exit(1)
print("  OCT-1 2026 TRANSITION REGRESSION: ALL PASS")
print("=" * 74)
