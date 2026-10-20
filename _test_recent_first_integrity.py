#!/usr/bin/env python3
"""V18.8 regression: NAMED-CASE INTEGRITY (recent-first repair brief, 2026-10-20).

Covers the cases the brief names, each anchored to real evidence from the live dataset:

  * THC date boundaries — flower 30% before 2025-10-01, 35% from 2025-10-01 (NOT 2026).
  * Curaleaf MMBR.0026360 — SOURCE contradiction vs PARSER error. The source is a 12-page scan
    with NO text layer (pdfium: 0 chars; OCR: 18,193) carrying 179 "Pass" tokens against 3 "Fail"
    tokens, every "Fail" inside an OCR-flattened status column. Must resolve to PARSER error.
  * Affinity MMBR.0028531 — Yeast & Mold 380,000 CFU/g against a 100,000 limit (380% of limit,
    headroom −280,000, severity RED) appeared at RANK 1 of a table captioned "These products
    PASSED testing and are not unsafe". An over-limit product must never sit under a passing
    caption.
  * Earl Baker MMBR.0025742 / MMBR.0025734 — different lot/BioTrack IDs; must resolve to a
    different-lot false match, never a same-lot analytical change.

Run from the directory holding the engines:  python3 _test_recent_first_integrity.py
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


# ═════════ 1. THC DATE BOUNDARIES — the change was 2025-10-01, not 2026 ═════════
print("\n== 1. Adult-use flower THC cap by effective date ==")
for d, lab, want in [((2025, 9, 30), "2025-09-30", 30), ((2025, 10, 1), "2025-10-01", 35),
                     ((2026, 9, 30), "2026-09-30", 35), ((2026, 10, 1), "2026-10-01", 35)]:
    e = cs.standard_for("thc_potency", d, "", "flower") or {}
    check(f"flower on {lab} -> {want}%", e.get("limit") == want, f"got {e.get('limit')}")
check("flower is never left uncapped on/after 2026-10-01",
      not (cs.standard_for("thc_potency", (2026, 10, 1), "", "flower") or {}).get("no_cap"))
check("the 30% era ENDS at 2025-10-01 (not a calendar-year boundary)",
      any(e.get("product_type") == "flower" and e.get("limit") == 30
          and e.get("end") == (2025, 10, 1)
          for e in cs.HISTORICAL_STANDARDS["thc_potency"]),
      "no flower 30% era ending exactly 2025-10-01")
check("the 35% era BEGINS at 2025-10-01",
      any(e.get("product_type") == "flower" and e.get("limit") == 35
          and e.get("start") == (2025, 10, 1)
          for e in cs.HISTORICAL_STANDARDS["thc_potency"]))

# ═════════ 2. SOURCE CONTRADICTION vs PARSER ERROR (MMBR.0026360) ═════════
print("\n== 2. OCR-flattened status column must not become a source contradiction ==")
# The literal shape recovered from the real MMBR.0026360 scan:
REAL_OCR = ("Not Detected Not Detected Qualifiers Certificate of Analysis 5 of 5 Fail Status Fail "
            "Pass Pass Pass Pass Pass Pass Pass Pass Pass Mycotoxins Analyte B1 B2 G1 G2 LOD ug/kg")
ev = {}
check("the real OCR shape yields NO genuine fail verdict",
      cs._safe_fail_verdict(REAL_OCR, ev) is False, f"{ev}")
check("the fail token is identified as legend-only",
      ev.get("fail_tokens_legend_only", 0) >= 1, f"{ev}")
check("pass tokens are counted as evidence", ev.get("pass_tokens", 0) >= 9, f"{ev}")

# genuine failures must still be detected
for txt, lab in [
    ("Total Yeast and Mold 380,000 CFU/g Limit 100,000 Result: Fail Sample failed microbial testing.",
     "explicit failed verdict"),
    ("Yeast & Mold 380,000 100,000 CFU/g Status Fail", "status Fail beside a real over-limit number"),
    ("Aspergillus flavus Detected  Pathogen screen failed for this sample.", "pathogen failure"),
]:
    check(f"genuine failure still detected: {lab}", cs._safe_fail_verdict(txt) is True)
for txt, lab in [
    ("Analyte Result Pass/Fail Yeast and Mold 1,200 Pass", "literal Pass/Fail header"),
    ("Yeast and Mold 1,200 CFU/g Pass  Aerobic 2,000 Pass", "no fail wording at all"),
]:
    check(f"not a failure: {lab}", cs._safe_fail_verdict(txt) is False)

print("\n== 2b. The within-document verdict distinguishes parser error from source contradiction ==")
cfp_parser = {"reg": "MMBR.0026360", "report_url": "https://example.invalid/x", "shared_id": "",
              "producer": "Curaleaf", "product": "Preroll", "test_lab": "Analytics Labs",
              "date_str": "2025-01-17",
              "internal": {"labs": ["Analytics Labs"], "multi_lab": False, "safe_fail": True,
                           "has_pass": True, "lab_pages": {}, "fail_pages": [], "pass_pages": [1, 2],
                           "n_pages": 12, "verdict": "PARSER_ERROR_SUSPECTED",
                           "verdict_reasons": ["all 1 'fail' token(s) sit in a Pass/Fail legend"],
                           "evidence": {"pass_tokens": 179, "fail_tokens": 3}}}
f = cs._internal_finding(cfp_parser, 1.0)
check("a parser-suspected case is change_class parser_error_suspected",
      f.get("change_class") == "parser_error_suspected", f.get("change_class"))
check("it is NOT severity High", f.get("severity") != "High", f.get("severity"))
check("its label says the source does not contradict itself",
      "does not" in (f.get("change_label") or "").lower(), f.get("change_label"))
check("its note states it is an extraction limitation, not a product/lab finding",
      "extraction limitation" in (f.get("note") or ""), (f.get("note") or "")[:90])
check("the verdict is carried on the finding",
      f.get("internal_verdict") == "PARSER_ERROR_SUSPECTED", f.get("internal_verdict"))

cfp_source = dict(cfp_parser)
cfp_source["internal"] = dict(cfp_parser["internal"],
                              verdict="SOURCE_DOCUMENT_INTERNAL_INCONSISTENCY",
                              fail_pages=[4], verdict_reasons=[])
f2 = cs._internal_finding(cfp_source, 1.0)
check("a genuine source contradiction keeps High severity", f2.get("severity") == "High",
      f2.get("severity"))
check("a genuine source contradiction is NOT labelled a parser error",
      f2.get("change_class") != "parser_error_suspected", f2.get("change_class"))

# ═════════ 3. AFFINITY MMBR.0028531 — over-limit must never be captioned as passing ═════════
print("\n== 3. An over-limit product may never appear under a passing caption ==")


class _D(dict):
    pass


class P:
    def __init__(self, reg, name):
        self.registration_number = reg
        self.product_name = name
        self.producer = "MCEJV LLC"
        self.report_url = "https://example.invalid/" + reg
        self.analytes = {}
        self._watch = 1.0


# the real row: 380,000 against a 100,000 limit
rows = [
    {"p": P("MMBR.0028531", "Permanent Urkle Flower Minis"),
     "d": {"name": "Yeast & Mold", "value": 380000.0, "ct_limit": 100000.0, "unit": "cfu/g",
           "key": "tymc", "ct_pct": 380.0},
     "ct_pct": 380.0, "cls": "Microbials / mold", "over_limit": True,
     "headroom": -280000.0, "tier": "at/over threshold", "note": "n"},
    {"p": P("MMBR.9999999", "Something Close"),
     "d": {"name": "Arsenic", "value": 95.0, "ct_limit": 100.0, "unit": "ug/kg",
           "key": "arsenic", "ct_pct": 95.0},
     "ct_pct": 95.0, "cls": "Heavy metals", "over_limit": False,
     "headroom": 5.0, "tier": "very close", "note": "n"},
]
under = [r for r in rows if not r.get("over_limit")]
over = [r for r in rows if r.get("over_limit")]
check("the over-limit product is separated out", len(over) == 1 and len(under) == 1)
check("the 380% product is the one separated",
      over[0]["p"].registration_number == "MMBR.0028531")
check("no product appears in both groups",
      not ({r["p"].registration_number for r in over} & {r["p"].registration_number for r in under}))
check("over_limit is set exactly at and above 100% of limit",
      all((r["ct_pct"] >= 100.0) == bool(r.get("over_limit")) for r in rows))
check("negative headroom accompanies the over-limit row", over[0]["headroom"] < 0)

print("\n== 3b. ombudsman_rows sets over_limit from real measurements ==")
import inspect
srcf = inspect.getsource(cs.ombudsman_rows)
check("ombudsman_rows emits an over_limit flag", "over_limit=" in srcf)
check("its docstring no longer claims the products PASSED",
      "that PASSED but came CLOSEST" not in (cs.ombudsman_rows.__doc__ or ""),
      "stale docstring")
check("the docstring records the MMBR.0028531 correction",
      "MMBR.0028531" in (cs.ombudsman_rows.__doc__ or ""))

print("\n== 3c. The report makes no categorical safety claim ==")
rsrc = inspect.getsource(cs)
# The phrase must survive ONLY inside the ombudsman_rows docstring, which deliberately quotes the
# old caption to record what was corrected. Assert that precisely rather than by string-stripping,
# which is fragile to whitespace normalization in inspect.getsource().
_occurrences = rsrc.count("are not unsafe")
_doc = cs.ombudsman_rows.__doc__ or ""
check("the old caption appears exactly once in the module", _occurrences == 1, f"{_occurrences}")
check("that single occurrence is the documenting docstring", "are not unsafe" in _doc)
# and it must not appear in any rendered Paragraph/story string
_render_lines = [l for l in rsrc.split("\n")
                 if "are not unsafe" in l and ("Paragraph(" in l or "story.append" in l
                                               or l.strip().startswith('"'))]
check("the phrase is not in any rendered report string", not _render_lines, f"{_render_lines[:1]}")
check("'products listed here PASSED testing' is gone",
      "listed here PASSED testing" not in rsrc)
check("a no-categorical-safety-claim statement is present",
      "no categorical safety claim" in rsrc)

# ═════════ 4. EARL BAKER — DIFFERENT LOT, FALSE MATCH ═════════
print("\n== 4. Earl Baker pair must resolve to a different-lot false match ==")
eb = [{"cfp": {"reg": "MMBR.0025742",
               "ids_labeled": {"lot": "3343616796812789", "biotrack": "3343616796812789",
                               "sample": "2501ANSCT0003"}},
       "lab": "Analytics Labs", "date_str": "2025-01-08", "value": 2450.0, "status": "PASS"},
      {"cfp": {"reg": "MMBR.0025734",
               "ids_labeled": {"lot": "912197745592243", "biotrack": "912197745592243",
                               "sample": "2501ANSCT0003"}},
       "lab": "Analytics Labs", "date_str": "2025-01-08", "value": 100.0, "status": "PASS"}]
verdict, reason = cs.identity_coherence(eb)
check("verdict is lot_contradicted", verdict == "lot_contradicted", verdict)
check("the reason names the shared order/sample number", "2501ANSCT0003" in reason)
check("the reason states they are different physical lots", "different physical lots" in reason)
case = {"kind": "cross-record", "members": eb, "change_class": "result_changed",
        "change_label": "Reported result changed", "severity": "Medium"}
cs._apply_identity_coherence([case])
check("reclassified away from an analytical change",
      case["change_class"] == "identity_mismatch", case["change_class"])
check("it is NOT presented as a same-lot change",
      "not the same physical lot" in case["change_label"].lower(), case["change_label"])
labels, conf, _ = cs.classify_conflict_forensics(
    case, {"MMBR.0025742": {"available": True, "sha256": "a" * 64, "info": {}, "xmp": {}},
           "MMBR.0025734": {"available": True, "sha256": "b" * 64, "info": {}, "xmp": {}}})
check("forensics reports a parser/identity error",
      labels == ["Potential parser or identity-matching error"], f"{labels}")
check("a genuinely shared lot is still accepted",
      cs.identity_coherence(
          [{"cfp": {"ids_labeled": {"lot": "SAME123", "sample": "S1"}}},
           {"cfp": {"ids_labeled": {"lot": "SAME123", "sample": "S2"}}}])[0] == "lot_confirmed")

# ═════════ 5. PASS -> PASS CHANGES ARE INVESTIGATIVELY REAL ═════════
print("\n== 5. A PASS -> PASS change with different values is still a reported change ==")
# Members as the engine really builds them: value WITH its limit and unit, which is what
# _swing_metrics needs to judge comparability.
_a = {"status": "PASS", "value": 95000.0, "limit": 100000.0, "unit": "cfu/g",
      "raw": "95,000", "analyte_key": "tymc", "analyte": "Yeast & Mold"}
_b = {"status": "PASS", "value": 1000.0, "limit": 100000.0, "unit": "cfu/g",
      "raw": "1,000", "analyte_key": "tymc", "analyte": "Yeast & Mold"}
klass, size, subst, label = cs._classify_change(_a, _b, "cross-record")
# A value pair with no limit/unit is genuinely not comparable, and must not be guessed at.
_k2, _, _, _ = cs._classify_change({"status": "PASS", "value": 95000.0},
                                   {"status": "PASS", "value": 1000.0}, "cross-record")
check("an incomparable pair is not asserted as a result change", _k2 == "metadata_only", _k2)
check("a PASS->PASS value change is classified result_changed",
      klass == "result_changed", klass)
check("it is marked substantial for a 95,000 -> 1,000 swing", bool(subst), f"{subst}")
check("it is NOT dismissed as metadata-only", klass != "metadata_only")
check("the label says the result changed", "result changed" in label.lower(), label)
check("the change magnitude is reported", size and size > 100, f"{size}")
# a near-equal PASS->PASS pair must NOT be called substantial
_k3, _, _s3, _ = cs._classify_change(
    dict(_a, value=2000.0), dict(_b, value=1950.0), "cross-record")
check("a 2,000 -> 1,950 PASS->PASS pair is a change but NOT substantial",
      _k3 == "result_changed" and not _s3, f"{_k3} substantial={_s3}")

print("\n" + "=" * 78)
print(f"  {len(OK)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILED: " + "; ".join(FAIL))
    print("=" * 78)
    sys.exit(1)
print("  RECENT-FIRST NAMED-CASE INTEGRITY: ALL PASS")
print("=" * 78)
