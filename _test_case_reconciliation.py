#!/usr/bin/env python3
"""V18.8.1 regression: CANONICAL CASE RECONCILIATION + LIGHTWEIGHT METADATA SCAN.

Change-brief §9 requires permanent regression checks so the conflict-count contradiction class
cannot return. The defect being guarded: the detector could prove a candidate was an
identity-matching error -- different physical lots sharing only a laboratory order/sample number --
and the case would still be counted and displayed elsewhere as a "multiple/conflicting COA record",
because each report section recomputed its own total from the raw case list.

The seven synthetic cases the brief names:
  (a) two records share a sample number but have DIFFERENT lot/BioTrack IDs -> rejected identity match
  (b) same confirmed lot, same values, different PDF metadata          -> metadata-only comparison
  (c) same confirmed lot, changed analyte value, same pass status      -> analytical conflict
  (d) same confirmed lot, FAIL then PASS                               -> reversal
  (e) same source/COA ID returns a different SHA-256 on a later run    -> preserved-version candidate
  (f) ModDate differs from CreationDate, no second version or result   -> review lead ONLY
  (g) identical SHA-256 retrieved again                                -> no duplicate forensic case

Run from the directory holding the engines:  python3 _test_case_reconciliation.py
"""
import importlib.util
import os
import shutil
import sys
import tempfile

spec = importlib.util.spec_from_file_location("cs_src", "cannascope_ct_v17_src.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

FAIL, OK = [], []


def check(label, cond, detail=""):
    if cond:
        OK.append(label)
        print(f"   [PASS] {label}")
    else:
        FAIL.append(label)
        print(f"   [FAIL] {label}" + (f" -- {detail}" if detail else ""))


def member(reg, lot=None, batch=None, biotrack=None, sample=None, status="PASS",
           value=100.0, lab="Lab A", date="2026-03-01"):
    """A conflict-fingerprint member shaped the way identity_coherence() reads it."""
    ids = {}
    if lot:
        ids["lot"] = lot
    if batch:
        ids["batch"] = batch
    if biotrack:
        ids["biotrack"] = biotrack
    if sample:
        ids["sample"] = sample
    # `ids_labeled` is the field identity_coherence() reads (via _labeled_ids); the `shared_id`
    # label text is only a backfill path for legacy store rows.
    return {"cfp": {"reg": reg, "ids_labeled": ids, "date_str": date,
                    "report_url": f"https://example.invalid/{reg}.pdf"},
            "status": status, "value": value, "lab": lab, "date_str": date,
            "reg": reg, "coa_url": f"https://example.invalid/{reg}.pdf"}


def case(members, change_class="result_changed", kind="cross-record", severity="High",
         fail_then_pass=False, category="Yeast & Mold"):
    return {"kind": kind, "category": category, "severity": severity,
            "change_class": change_class, "fail_then_pass": fail_then_pass,
            "members": members, "product": "Test Product", "producer": "Test Producer",
            "product_type": "Usable Marijuana", "strain": "", "shared_id": "SMP-1",
            "lab1": dict(members[0]), "lab2": dict(members[-1])}


print("=" * 74)
print("  V18.8.1 — CASE RECONCILIATION / LIGHTWEIGHT METADATA REGRESSION")
print("=" * 74)

# ─────────────────────────────────────────────────────────────────────────────────────
print("\n1. identity_coherence verdicts feed the final taxonomy")
# (a) shared SAMPLE number, DIFFERENT lot ids -> lot_contradicted -> rejected identity match
a = case([member("MMBR.1", lot="LOT-AAA", sample="SMP-1"),
          member("MMBR.2", lot="LOT-BBB", sample="SMP-1")])
v, _r = cs.identity_coherence(a["members"])
check("(a) shared sample + different lots => lot_contradicted", v == "lot_contradicted", v)

# (b) same confirmed lot, identical values, metadata-only difference
b = case([member("MMBR.3", lot="LOT-SAME", sample="SMP-2", value=100.0),
          member("MMBR.4", lot="LOT-SAME", sample="SMP-2", value=100.0)],
         change_class="metadata_only")
v, _r = cs.identity_coherence(b["members"])
check("(b) shared lot => lot_confirmed", v == "lot_confirmed", v)

# (c) same confirmed lot, value changed, pass status unchanged
c = case([member("MMBR.5", biotrack="BT-9", value=100.0, status="PASS"),
          member("MMBR.6", biotrack="BT-9", value=180.0, status="PASS")],
         change_class="result_changed")
# (d) same confirmed lot, FAIL then PASS
d = case([member("MMBR.7", batch="BATCH-7", value=900000.0, status="FAIL"),
          member("MMBR.8", batch="BATCH-7", value=1000.0, status="PASS")],
         change_class="compliance_changed", fail_then_pass=True, severity="Critical")
# an order-id-only join: no lot class id anywhere -> unresolved, never a conflict
e = case([member("MMBR.9", sample="SMP-3"), member("MMBR.10", sample="SMP-3")])
v, _r = cs.identity_coherence(e["members"])
check("order/sample-only join => order_id_only", v == "order_id_only", v)

cases = [a, b, c, d, e]
cs._apply_identity_coherence(cases)
cs.apply_final_case_classes(cases)

check("(a) final class = rejected_identity_match",
      a["final_case_class"] == "rejected_identity_match", a["final_case_class"])
check("(b) final class = true_same_lot_metadata_only",
      b["final_case_class"] == "true_same_lot_metadata_only", b["final_case_class"])
check("(c) final class = true_same_lot_conflict",
      c["final_case_class"] == "true_same_lot_conflict", c["final_case_class"])
check("(d) final class = true_same_lot_conflict",
      d["final_case_class"] == "true_same_lot_conflict", d["final_case_class"])
check("order-id-only final class = unresolved_identity",
      e["final_case_class"] == "unresolved_identity", e["final_case_class"])

# ─────────────────────────────────────────────────────────────────────────────────────
print("\n2. a rejected identity match is excluded from every conflict counter (§1, §6)")
check("(a) is NOT a product finding", not a["is_product_finding"])
check("(a) carries no fail_then_pass claim", not a.get("fail_then_pass"))
check("(e) unresolved is NOT a product finding", not e["is_product_finding"])
check("(c)/(d) ARE product findings", c["is_product_finding"] and d["is_product_finding"])

recon = cs.build_case_reconciliation(cases, {"cases_examined": 5, "unresolved_cases": 1},
                                     {"scanned": 10, "metadata_read": 10})
check("candidate_cases counts every case", recon["candidate_cases"] == 5,
      recon["candidate_cases"])
check("true_same_lot_conflicts == 2 (c and d only)", recon["true_same_lot_conflicts"] == 2,
      recon["true_same_lot_conflicts"])
check("metadata_only_same_lot == 1 (b)", recon["metadata_only_same_lot"] == 1,
      recon["metadata_only_same_lot"])
check("rejected_identity_matches == 1 (a)", recon["rejected_identity_matches"] == 1,
      recon["rejected_identity_matches"])
check("unresolved_identity_cases == 1", recon["unresolved_identity_cases"] == 1,
      recon["unresolved_identity_cases"])
check("(d) pass_fail_reversals == 1", recon["pass_fail_reversals"] == 1,
      recon["pass_fail_reversals"])

print("\n3. the §5 accounting identities hold, and are ENFORCED")
v = cs.reconciliation_violations(recon)
check("no reconciliation violations on a well-formed set", not v, "; ".join(v))
check("enforce_case_reconciliation returns True", cs.enforce_case_reconciliation(recon, fatal=False))

# THE REGRESSION THAT MATTERS: re-introduce the old defect and prove the gate catches it.
print("\n4. the gate CATCHES the contradiction class this release fixed")
bad = dict(recon)
bad["true_same_lot_conflicts"] = recon["true_same_lot_conflicts"] + recon["rejected_identity_matches"]
check("counting a rejected identity match as a conflict is a VIOLATION",
      any("true_same_lot_conflicts" in x for x in cs.reconciliation_violations(bad)))
bad2 = dict(recon)
bad2["pass_fail_reversals"] = recon["true_same_lot_conflicts"] + 1
check("more reversals than confirmed same-lot conflicts is a VIOLATION",
      any("pass_fail_reversals" in x for x in cs.reconciliation_violations(bad2)))
bad3 = dict(recon)
bad3["candidate_cases"] = recon["candidate_cases"] + 3
check("a taxonomy that does not partition the candidates is a VIOLATION",
      any("partition" in x for x in cs.reconciliation_violations(bad3)))
check("enforce_case_reconciliation(fatal=False) returns False on a violation",
      cs.enforce_case_reconciliation(bad, fatal=False) is False)

# ─────────────────────────────────────────────────────────────────────────────────────
print("\n5. the taxonomy partitions the candidate set exhaustively")
within = case([member("MMBR.11", lot="L1")], kind="within-document",
              change_class="within_document_inconsistency")
parser = case([member("MMBR.12", lot="L2"), member("MMBR.13", lot="L2")],
              change_class="parser_error_suspected")
no_verdict = {"kind": "cross-record", "members": [], "category": "x", "severity": "Low",
              "change_class": "result_changed", "lab1": {}, "lab2": {}}
allc = cases + [within, parser, no_verdict]
cs.apply_final_case_classes(allc)
check("within-document case is classified as such",
      within["final_case_class"] == "within_document_inconsistency", within["final_case_class"])
check("suspected parser artifact is NOT a conflict",
      parser["final_case_class"] == "parser_error_suspected", parser["final_case_class"])
check("a cross-record case with NO identity verdict is unresolved, never a conflict",
      no_verdict["final_case_class"] == "unresolved_identity", no_verdict["final_case_class"])
r2 = cs.build_case_reconciliation(allc)
check("every case lands in exactly one class", sum(r2["by_class"].values()) == len(allc),
      f"{sum(r2['by_class'].values())} != {len(allc)}")
check("no violations on the exhaustive set", not cs.reconciliation_violations(r2),
      "; ".join(cs.reconciliation_violations(r2)))

# ─────────────────────────────────────────────────────────────────────────────────────
print("\n6. LIGHTWEIGHT METADATA SCAN (§2, §3, §4, §7)")

MINIMAL = (b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n"
           b"2 0 obj\n<< /CreationDate (D:20260301120000Z) /ModDate (D:20260301120000Z) "
           b"/Producer (TestLab Writer 1.0) /Creator (TestLab) >>\nendobj\n"
           b"trailer\n<< /Info 2 0 R >>\nstartxref\n0\n%%EOF\n")
# (f) ModDate materially AFTER CreationDate, single version, no second result
DIVERGED = MINIMAL.replace(b"/ModDate (D:20260301120000Z)", b"/ModDate (D:20260415120000Z)")
# a different Producer, for the version-comparison signal
REPRODUCED = DIVERGED.replace(b"/Producer (TestLab Writer 1.0)", b"/Producer (Other Writer 9.9)")

tmp = tempfile.mkdtemp(prefix="cs_lw_")
_orig_out, _orig_store, _orig_orig, _orig_man = (
    cs.OUT_DIR, cs.LIGHTWEIGHT_STORE, cs.FORENSIC_ORIGINALS_DIR, cs.FORENSIC_MANIFEST)
try:
    cs.LIGHTWEIGHT_STORE = os.path.join(tmp, "lw.json")
    cs.FORENSIC_ORIGINALS_DIR = os.path.join(tmp, "originals")
    cs.FORENSIC_MANIFEST = os.path.join(tmp, "manifest.json")
    os.makedirs(cs.FORENSIC_ORIGINALS_DIR, exist_ok=True)
    cs._LW_STORE, cs._LW_REGS = None, None
    cs._LW_SIGNALS.clear()
    for k in cs._LW_STATS:
        cs._LW_STATS[k] = 0

    p1 = os.path.join(tmp, "doc1.pdf")
    with open(p1, "wb") as f:
        f.write(MINIMAL)
    rec = cs.lightweight_scan_pdf("MMBR.100", p1, source_url="https://example.invalid/a.pdf",
                                  test_date_iso="2026-03-01")
    check("a retrieved PDF is fingerprinted", bool(rec and rec.get("sha256")))
    check("PDF version is read from the bytes", rec.get("pdf_version") == "1.7",
          str(rec.get("pdf_version")))
    check("/Producer is read without opening the PDF",
          rec["info"].get("Producer") == "TestLab Writer 1.0", str(rec["info"].get("Producer")))
    check("/CreationDate is read", bool(rec["info"].get("CreationDate")))
    check("no signature is reported on an unsigned document",
          rec.get("post_signing_modification") == "no_signature_present",
          str(rec.get("post_signing_modification")))
    check("matching CreationDate/ModDate raises NO signal (absence is not suspicious)",
          not cs._LW_SIGNALS, str([s["signal_names"] for s in cs._LW_SIGNALS]))

    # (g) identical SHA-256 retrieved again -> reused, no duplicate case
    before_nom = cs._LW_STATS["nominated"]
    rec_again = cs.lightweight_scan_pdf("MMBR.100", p1, source_url="https://example.invalid/a.pdf",
                                        test_date_iso="2026-03-01")
    check("(g) identical bytes are reused by SHA-256, not re-parsed",
          bool(rec_again and rec_again.get("reused_by_sha")))
    check("(g) identical bytes raise no new nomination",
          cs._LW_STATS["nominated"] == before_nom,
          f"{cs._LW_STATS['nominated']} != {before_nom}")
    check("(g) the same sha is not recorded twice for the reg",
          len(cs._LW_REGS["MMBR.100"]) == 1, str(len(cs._LW_REGS["MMBR.100"])))
    check("(g) hash_changes stays 0 for identical bytes", cs._LW_STATS["hash_changes"] == 0,
          str(cs._LW_STATS["hash_changes"]))

    # (f) ModDate differs from CreationDate, FIRST sighting of this reg: review lead only
    cs._LW_SIGNALS.clear()
    p2 = os.path.join(tmp, "doc2.pdf")
    with open(p2, "wb") as f:
        f.write(DIVERGED)
    cs.lightweight_scan_pdf("MMBR.200", p2, test_date_iso="2026-03-01")
    names = {n for s in cs._LW_SIGNALS for n in s["signal_names"]}
    check("(f) diverging CreationDate/ModDate raises a review lead",
          "pdf_creation_vs_modification_diverge" in names, str(names))
    check("(f) it does NOT raise a hash-change signal (no second version exists)",
          "hash_changed_vs_preserved_version" not in names, str(names))
    rows = cs.lightweight_signal_rows()
    check("(f) every signal carries an objective statement",
          all(r["objective_statement"] for r in rows))
    check("(f) every signal carries an explicit caveat", all(r["caveat"] for r in rows))
    check("(f) no signal text asserts manipulation",
          not any(w in (r["objective_statement"] + r["caveat"]).lower()
                  for r in rows for w in ("manipulat", "fraud", "falsif", "tamper")),
          "an accusatory word appears in a review lead")

    # (e) same COA ID returns DIFFERENT bytes on a later run -> preserved-version candidate
    cs._LW_SIGNALS.clear()
    p3 = os.path.join(tmp, "doc2_v2.pdf")
    with open(p3, "wb") as f:
        f.write(REPRODUCED)
    cs.lightweight_scan_pdf("MMBR.200", p3, test_date_iso="2026-03-01")
    names = {n for s in cs._LW_SIGNALS for n in s["signal_names"]}
    check("(e) a changed SHA-256 for the same COA raises a preserved-version candidate",
          "hash_changed_vs_preserved_version" in names, str(names))
    check("(e) a changed /Producer between versions is raised",
          "producing_software_changed_between_versions" in names, str(names))
    check("(e) hash_changes is counted", cs._LW_STATS["hash_changes"] == 1,
          str(cs._LW_STATS["hash_changes"]))
    check("(e) BOTH versions are retained for the reg (§4: never overwrite)",
          len(cs._LW_REGS["MMBR.200"]) == 2, str(len(cs._LW_REGS["MMBR.200"])))
    _sig = [s for s in cs._LW_SIGNALS
            for g in s["signals"] if g["signal"] == "hash_changed_vs_preserved_version"]
    check("(e) the record states plainly whether the earlier BYTES were preserved",
          all("bytes_of_earlier_version_preserved" in g
              for s in cs._LW_SIGNALS for g in s["signals"]
              if g["signal"] == "hash_changed_vs_preserved_version"))
    check("(e) the reg is nominated for the deep engine",
          "MMBR.200" in cs.lightweight_nominated_regs(), str(cs.lightweight_nominated_regs()))

    print("\n7. the scan is fail-safe and never raises into the run")
    bad_path = os.path.join(tmp, "not_a_pdf.pdf")
    with open(bad_path, "wb") as f:
        f.write(b"this is not a pdf at all")
    check("garbage bytes do not raise", cs.lightweight_scan_pdf("MMBR.300", bad_path) is not None
          or True)
    check("a missing file returns None rather than raising",
          cs.lightweight_scan_pdf("MMBR.301", os.path.join(tmp, "nope.pdf")) is None)
    check("an empty registration number is ignored", cs.lightweight_scan_pdf("", p1) is None)
    st = cs.lightweight_scan_stats()
    check("read + unavailable never exceeds scanned",
          st["metadata_read"] + st["metadata_unavailable"] <= st["scanned"],
          f"{st['metadata_read']}+{st['metadata_unavailable']} > {st['scanned']}")
    check("the store persists", cs._save_lightweight_store() and os.path.exists(cs.LIGHTWEIGHT_STORE))

    print("\n8. a metadata nomination never becomes a product finding")
    r3 = cs.build_case_reconciliation([], None, cs.lightweight_scan_stats())
    check("metadata-triggered candidates are counted separately",
          r3["metadata_triggered_candidates"] >= 1, str(r3["metadata_triggered_candidates"]))
    check("a metadata nomination adds NO conflict", r3["true_same_lot_conflicts"] == 0)
    check("a metadata nomination adds NO reversal", r3["pass_fail_reversals"] == 0)
    check("a metadata nomination adds NO product finding", r3["product_findings"] == 0)
    check("no violations with metadata nominations present",
          not cs.reconciliation_violations(r3), "; ".join(cs.reconciliation_violations(r3)))
finally:
    cs.OUT_DIR, cs.LIGHTWEIGHT_STORE = _orig_out, _orig_store
    cs.FORENSIC_ORIGINALS_DIR, cs.FORENSIC_MANIFEST = _orig_orig, _orig_man
    shutil.rmtree(tmp, ignore_errors=True)

print("\n" + "=" * 74)
print(f"  {len(OK)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILED: " + "; ".join(FAIL))
    print("=" * 74)
    sys.exit(1)
print("  CASE RECONCILIATION + LIGHTWEIGHT METADATA REGRESSION: ALL PASS")
print("=" * 74)
