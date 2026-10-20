#!/usr/bin/env python3
"""V18.3 regression: ADVERSARIAL PRODUCT-TYPE CLASSIFICATION.

Correction-brief §2 requires adversarial cases for names containing "fused", "Briq", "Med", and
inconsistent registry/COA metadata, and requires that vapes, concentrates, infused prerolls and
infused flower be detected BEFORE non-infused-flower plausibility/cap logic is applied.

Demonstrated defects this guards:
  * `product_category()` read VAPE_KEYWORDS / CONCENTRATE_KEYWORDS against the product NAME only and
    never against the official DOSAGE-FORM, so 2,021 registry products whose form literally reads
    "Vape Cartridge" / "Vaporizer Cartridge" / "Vape Pen" / "Liquid Marijuana RSO" / "Oil Syringe"
    fell through to "other", and 1,681 flower products ("Cigarettes (pre-rolled cones)",
    "2.1g Pre-rolls (3pk)", "Select Grind", "Cone 3 Pack") were excluded from flower analysis.
  * Three Curaleaf "Select ... Briq" records registered DOSAGE-FORM "Usable Marijuana" at
    87.17-90.55% Total THC reached non-infused-flower analysis.
  * CONCENTRATE_KEYWORDS matched the bare substring "hash", so the genuine flower strain
    "Hash Plant" (33 registry products) was classified as `extract` and dropped out of flower
    analysis -- a false positive in the opposite direction.
  * "'fused" is a producer elision of "infused" that `"infused" in name` could never match.

Run from the directory holding the engines:  python3 _test_product_classification_adversarial.py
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


class P:
    def __init__(self, form="", name="", solvents="", market="Both Medical Marijuana and Adult-Use Cannabis"):
        self.dosage_form = form
        self.product_name = name
        self.solvents_used_reg = solvents
        self.processing_technique = ""
        self.market = market


def cat(form, name, solvents=""):
    return cs.product_category(P(form=form, name=name, solvents=solvents))


# ───────────────── 1. OFFICIAL FORM IS READ (the 2,021 + 1,681 gap) ─────────────────
print("\n== 1. Official dosage form drives classification ==")
for form, want in [
    ("Vape Cartridge", "extract"), ("Vaporizer Cartridge", "extract"),
    ("Vaporizor Cartridge", "extract"), ("Vape Pen", "extract"), ("Vape", "extract"),
    ("Liquid Marijuana RSO", "extract"), ("Oil Syringe", "extract"),
    ("Concentrate", "extract"), ("Kief", "extract"),
    ("Marijuana Extract for Inhalation", "extract"),
    ("Cigarettes (pre-rolled cones)", "flower"), ("2.1g Pre-rolls (3pk)", "flower"),
    ("Select Grind", "flower"), ("Cone 3 Pack", "flower"),
    ("Usable Marijuana", "flower"), ("Raw material (flower)", "flower"), ("Flower", "flower"),
]:
    got = cat(form, "Generic Strain Name 1234")
    check(f"form {form!r} -> {want}", got == want, f"got {got}")


# ───────────────── 2. THE BRIQ CASES (brief §2, named explicitly) ─────────────────
print("\n== 2. Curaleaf Select Briq registered as Usable Marijuana ==")
for nm in ["Select Legacy Series Briq 2 2g Old School Breath",
           "Select Flavor Series Briq 2 1g Mango Punch",
           "Select Legacy Series Briq 2 1g Casino Fire",
           "Select Elite Briq All In One Disposable"]:
    got = cat("Usable Marijuana", nm)
    check(f"Briq {nm[:38]!r} is NOT flower", got != "flower", f"got {got}")
    check(f"Briq {nm[:38]!r} is not held-unknown either (it is a vape)", got == "extract", f"got {got}")
check("a Briq is never ordinary flower for plausibility/cap logic",
      not cs.is_noninfused_flower(P(form="Usable Marijuana",
                                    name="Select Flavor Series Briq 2 1g Mango Punch")))


# ───────────────── 3. "fused" / "infused" ELISION ─────────────────
print("\n== 3. 'fused' elision and infused detection ==")
for form, nm in [("Marijuana Mix Infused", "Hella Jelly 1g 'fused Pre Roll (S) 00659"),
                 ("Usable Marijuana", "Super Buff 1g 'fused Pre Roll (H) 00660"),
                 ("Usable Marijuana", "Blue Scream Infused PR 23663"),
                 ("Usable Marijuana", "Jokerz THCA Infused Shorties I 27005")]:
    got = cat(form, nm)
    check(f"{nm[:40]!r} is NOT ordinary flower", got != "flower", f"got {got}")
check("an infused preroll keeps the conservative 'infused' label even when the form is a "
      "coarse extract bucket (concentrates are uncapped after 2026-10-01; infused is unresolved)",
      cat("Marijuana Extract for Inhalation", "Black Ch GMO Infused Shorties 4821") == "infused",
      f"got {cat('Marijuana Extract for Inhalation', 'Black Ch GMO Infused Shorties 4821')}")
check("'confused' does not trigger the fused elision",
      cs._FUSED_ELISION_RX.search("Confused Monkey OG") is None)


# ───────────────── 4. "Hash Plant" — the opposite-direction false positive ─────────────────
print("\n== 4. 'Hash Plant' is a genuine flower strain ==")
for form, nm in [("Usable Marijuana", "Hash Plant Flower I 25230"),
                 ("Usable Marijuana", "M Hash Plant 23258"),
                 ("Raw material (flower)", "M Hash Plant GRIND T23.31 21868")]:
    got = cat(form, nm)
    check(f"{nm[:36]!r} IS flower", got == "flower", f"got {got}")
check("a real hash concentrate is still an extract",
      cat("Concentrate", "Bubble Hash 1g") == "extract")
check("'hash hole' preroll is infused, not ordinary flower",
      cat("Usable Marijuana", "GMO Hash Hole Pre Roll") != "flower",
      f"got {cat('Usable Marijuana', 'GMO Hash Hole Pre Roll')}")


# ───────────────── 5. "Med" NAME MUST NOT DRIVE MARKET OR TYPE ─────────────────
print("\n== 5. A 'Med' name drives neither type nor market ==")
p = P(form="Usable Marijuana", name="Alien OG Flower MED T36.42% H 00921",
      market="Both Medical Marijuana and Adult-Use Cannabis")
check("'MED' in the name does not change the product type",
      cs.product_category(p) == "flower", f"got {cs.product_category(p)}")
check("'MED' in the name does not make it medical-only",
      cs.market_status(p) == cs.MARKET_STATUS_DUAL, f"got {cs.market_status(p)}")


# ───────────────── 6. INCONSISTENT METADATA -> HELD REVIEW QUEUE ─────────────────
print("\n== 6. Contradicted flower evidence is HELD, not forced ==")
held = P(form="Usable Marijuana", name="Black Ch GMO PR Minis 40000060", solvents="Yes")
check("registry SOLVENTS USED = Yes on a flower form -> held for review",
      cs.product_category(held) == "typeconflict", f"got {cs.product_category(held)}")
check("a held record is NOT ordinary flower", not cs.is_noninfused_flower(held))
check("is_type_conflict_held() identifies it", cs.is_type_conflict_held(held) is True)
check("ordinary flower with SOLVENTS USED = No is unaffected",
      cs.product_category(P(form="Usable Marijuana", name="Sunshine Daydream 3.5g",
                            solvents="No")) == "flower")
check("ordinary flower with no solvent field is unaffected",
      cs.product_category(P(form="Usable Marijuana", name="Sunshine Daydream 3.5g")) == "flower")
check("a held record is excluded from the adult-use potency review set",
      cs.high_thc_flower_review_eligible(held) is False)


# ───────────────── 7. LEGACY "flower-equivalent" CONCENTRATE FORMS ─────────────────
print("\n== 7. Legacy concentrate forms that mention 'flower' ==")
for form in ["0.75mL Oil Syringe: 435.75mg total cannabinoids, 58.1mg/0.1mL, = 1.74g flower",
             "1 Gram Shatter: equal to 5g Raw Flower",
             "1g Concentrate: 906mg total cannabinoids, =3.62g flower"]:
    got = cat(form, "360X T370C31 3204")
    check(f"{form[:46]!r} -> extract", got == "extract", f"got {got}")


# ───────────────── 8. LIVE REGISTRY SWEEP ─────────────────
print("\n== 8. Live registry: no Briq remains flower; hash-plant flower restored ==")
try:
    txt = open("CannaScope CT V17 - Statewide Transparency Reports/Registry Cache.csv",
               encoding="utf-8", errors="replace").read()
    prods = cs.v5._rows_from_csv_text(txt)
    briq = [p for p in prods if "briq" in (p.product_name or "").lower()]
    briq_flower = [p for p in briq if cs.is_noninfused_flower(p)]
    print(f"   Briq products: {len(briq)}  still ordinary flower: {len(briq_flower)}")
    check("no Briq product is classified ordinary flower", not briq_flower,
          f"{len(briq_flower)} remain")
    hp = [p for p in prods if "hash plant" in (p.product_name or "").lower()]
    hp_fl = [p for p in hp if cs.product_category(p) == "flower"]
    print(f"   'Hash Plant' products: {len(hp)}  classified flower: {len(hp_fl)}")
    check("'Hash Plant' products are restored to flower", len(hp_fl) > 0, "none")
    vape_forms = [p for p in prods if cs._FORM_VAPE_RX.search(p.dosage_form or "")]
    vf_flower = [p for p in vape_forms if cs.is_noninfused_flower(p)]
    print(f"   vape-FORM products: {len(vape_forms)}  classified flower: {len(vf_flower)}")
    check("no vape-FORM product is classified ordinary flower", not vf_flower,
          f"{len(vf_flower)} remain")
except FileNotFoundError:
    print("   (registry cache not present -- skipped)")

print("\n" + "=" * 74)
print(f"  {len(OK)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILED: " + "; ".join(FAIL))
    print("=" * 74)
    sys.exit(1)
print("  ADVERSARIAL CLASSIFICATION REGRESSION: ALL PASS")
print("=" * 74)
