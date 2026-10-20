#!/usr/bin/env python3
"""V18.6 regression: TARGETED COA PDF METADATA FORENSICS.

Covers every case the correction brief §9 requires, plus the two real-world regression cases it
names. Guards the interpretive rules that must never erode:

  * A PDF timestamp is a FILE event, never a laboratory revision date.
  * A missing historical version is reported unavailable, never reconstructed.
  * A shared laboratory ORDER/SAMPLE number can never establish physical-lot identity.
  * A single self-contradicting document is not a before/after compliance change.

Run from the directory holding the engines:  python3 _test_coa_forensics.py
"""
import importlib.util
import json
import os
import sys
import tempfile
import zlib

spec = importlib.util.spec_from_file_location("cs_src", "cannascope_ct_v17_src.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

FAIL, OK = [], []


def check(name, cond, detail=""):
    (OK if cond else FAIL).append(name)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail and not cond else ""))


def member(reg, lab, date, value, status, raw=None, ids=None, shared=""):
    cfp = {"reg": reg, "report_url": f"https://example.invalid/{reg}", "shared_id": shared}
    if ids is not None:
        cfp["ids_labeled"] = ids
    return {"cfp": cfp, "lab": lab, "date_str": date, "value": value, "status": status,
            "raw": raw if raw is not None else value, "limit": 600.0, "unit": "ug/kg",
            "analyte": "Chromium", "analyte_key": "chromium"}


def doc(sha, created=None, modified=None, producer=None, author=None, content=None,
        xmp=None, incr=0, sig=False, available=True):
    if not available:
        return {"available": False, "reason": "no preserved source document on disk"}
    info = {}
    if created:
        info["CreationDate"] = created
    if modified:
        info["ModDate"] = modified
    if producer:
        info["Producer"] = producer
    if author:
        info["Author"] = author
    return {"available": True, "sha256": sha, "sha256_short": sha[:16], "info": info,
            "info_raw": dict(info), "xmp": xmp or {}, "file_bytes": 1234, "pages": 2,
            "xmp_present": bool(xmp), "content_text_sha256": content,
            "incremental_updates": incr, "startxref_count": incr + 1, "eof_count": incr + 1,
            "has_signature": sig, "signature_byteranges": 2 if sig else 0,
            "has_embedded_files": False, "annotation_objects": 0}


# ═════════ 1. IDENTICAL DOCUMENTS ═════════
print("\n== 1. Identical documents ==")
ids_same = {"lot": "LOT123456", "sample": "2501ANSCT0003"}
case1 = {"kind": "cross-record",
         "members": [member("R1", "Lab A", "2026-03-01", 500.0, "PASS", ids=ids_same),
                     member("R2", "Lab A", "2026-03-01", 500.0, "PASS", ids=ids_same)]}
case1["identity_verdict"], case1["identity_reason"] = cs.identity_coherence(case1["members"])
labels, conf, unexp = cs.classify_conflict_forensics(
    case1, {"R1": doc("a" * 64, content="c1"), "R2": doc("a" * 64, content="c1")})
check("shared lot id -> lot_confirmed", case1["identity_verdict"] == "lot_confirmed",
      case1["identity_verdict"])
check("identical bytes + identical values -> Identical duplicate", "Identical duplicate" in labels,
      f"{labels}")
check("not called an amended result", "Amended analytical result" not in labels)

# ═════════ 2. DIFFERENT PDFs, IDENTICAL ANALYTICAL CONTENT (regenerated) ═════════
print("\n== 2. Different PDFs, identical content (regenerated, not amended) ==")
labels, conf, unexp = cs.classify_conflict_forensics(
    case1, {"R1": doc("a" * 64, content="SAME"), "R2": doc("b" * 64, content="SAME")})
check("byte hashes differ + content hash identical -> Administrative-only revision",
      "Administrative-only document revision" in labels, f"{labels}")
check("the regeneration is explained as such",
      any("regenerated" in u for u in unexp), f"{unexp}")
check("NOT reported as an amended analytical result", "Amended analytical result" not in labels)

# ═════════ 3. SAME-LOT, DIFFERENT RESULTS ═════════
print("\n== 3. Same lot, different results ==")
case3 = {"kind": "cross-record",
         "members": [member("R1", "Lab A", "2026-03-01", 1205.6, "FAIL", ids=ids_same),
                     member("R2", "Lab A", "2026-05-02", 480.0, "PASS", ids=ids_same)],
         "fail_then_pass": True}
case3["identity_verdict"], case3["identity_reason"] = cs.identity_coherence(case3["members"])
labels, conf, unexp = cs.classify_conflict_forensics(
    case3, {"R1": doc("c" * 64, content="x"), "R2": doc("d" * 64, content="y")})
check("changed values on a confirmed lot -> Amended analytical result",
      "Amended analytical result" in labels, f"{labels}")
check("genuine FAIL -> PASS is labelled", "Earlier FAIL -> later PASS" in labels)
check("same laboratory -> Same-lot retest", "Same-lot retest" in labels)
check("confidence is HIGH with two preserved documents", conf.startswith("HIGH"), conf)

# ═════════ 4. CROSS-LAB RETEST ═════════
print("\n== 4. Cross-laboratory retest ==")
case4 = {"kind": "cross-record",
         "members": [member("R1", "Analytics Labs", "2026-03-01", 1205.6, "FAIL", ids=ids_same),
                     member("R2", "Northeast Laboratories", "2026-05-02", 480.0, "PASS", ids=ids_same)],
         "fail_then_pass": True}
labels, _, _ = cs.classify_conflict_forensics(
    case4, {"R1": doc("e" * 64), "R2": doc("f" * 64)})
check("two laboratories -> Cross-laboratory retest", "Cross-laboratory retest" in labels, f"{labels}")
check("same-lot retest not also claimed", "Same-lot retest" not in labels)

# ═════════ 5. THE CURALEAF CASE — FAIL/FAIL IS NOT A REVERSAL ═════════
print("\n== 5. REGRESSION (real case MMBR.0026360): FAIL/FAIL must not be a compliance change ==")
klass, size, subst, label = cs._classify_change(
    {"status": "FAIL", "value": None}, {"status": "FAIL", "value": None}, "within-document")
check("within-document is NOT change_class 'compliance_changed'", klass != "compliance_changed", klass)
check("within-document has its own class", klass == "within_document_inconsistency", klass)
check("the label does not claim a before/after change",
      "not a before/after change" in label.lower(), label)
check("the label does not say PASS vs FAIL", "pass" not in label.lower(), label)
case5 = {"kind": "within-document", "change_class": klass,
         "members": [member("MMBR.0026360", "Analytics Labs", "2025-01-17", None, "FAIL"),
                     member("MMBR.0026360", "Analytics Labs", "2025-01-17", None, "FAIL")]}
labels, conf, unexp = cs.classify_conflict_forensics(case5, {"MMBR.0026360": doc("g" * 64)})
check("a self-contradicting document is not labelled FAIL->PASS",
      "Earlier FAIL -> later PASS" not in labels, f"{labels}")
check("it is explained as one document with no before/after",
      any("no before/after" in u for u in unexp), f"{unexp}")

# ═════════ 6. THE EARL BAKER CASE — SHARED ORDER NUMBER IS NOT LOT IDENTITY ═════════
print("\n== 6. REGRESSION (real case MMBR.0025742 / MMBR.0025734): order number != lot identity ==")
eb = [member("MMBR.0025742", "Analytics Labs", "2025-01-08", 2450.0, "PASS",
             ids={"lot": "3343616796812789", "biotrack": "3343616796812789",
                  "sample": "2501ANSCT0003"}),
      member("MMBR.0025734", "Analytics Labs", "2025-01-08", 100.0, "PASS",
             ids={"lot": "912197745592243", "biotrack": "912197745592243",
                  "sample": "2501ANSCT0003"})]
verdict, reason = cs.identity_coherence(eb)
print(f"   verdict={verdict}")
check("differing lot ids + shared order number -> lot_contradicted",
      verdict == "lot_contradicted", verdict)
check("the reason names the shared order number", "2501ANSCT0003" in reason, reason)
check("the reason states they are different physical lots",
      "different physical lots" in reason, reason)
case6 = {"kind": "cross-record", "members": eb, "change_class": "result_changed",
         "change_label": "Reported result changed", "severity": "Medium"}
cs._apply_identity_coherence([case6])
check("reclassified to identity_mismatch", case6["change_class"] == "identity_mismatch",
      case6["change_class"])
check("relationship becomes a parser/identity error",
      case6["relationship"] == "Potential parser or identity-matching error", case6.get("relationship"))
check("severity downgraded", case6["severity"] == "Low", case6["severity"])
check("no longer presented as a substantial change", case6["change_substantial"] is False)
labels, conf, unexp = cs.classify_conflict_forensics(
    case6, {"MMBR.0025742": doc("h" * 64), "MMBR.0025734": doc("i" * 64)})
check("forensics reports it as an identity-matching error",
      labels == ["Potential parser or identity-matching error"], f"{labels}")
check("it is NOT reported as an amended result", "Amended analytical result" not in labels)

# a genuine shared lot must still be accepted
verdict2, _ = cs.identity_coherence(
    [member("R1", "L", "2026-01-01", 1, "PASS", ids={"lot": "ABC999", "sample": "S1"}),
     member("R2", "L", "2026-02-01", 2, "PASS", ids={"lot": "ABC999", "sample": "S2"})])
check("a genuinely shared lot id is still lot_confirmed", verdict2 == "lot_confirmed", verdict2)
verdict3, _ = cs.identity_coherence(
    [member("R1", "L", "2026-01-01", 1, "PASS", ids={"sample": "SHARED1"}),
     member("R2", "L", "2026-02-01", 2, "PASS", ids={"sample": "SHARED1"})])
check("order id alone with no lot evidence -> order_id_only", verdict3 == "order_id_only", verdict3)

# ═════════ 7. CONFLICTING Info / XMP TIMESTAMPS ═════════
print("\n== 7. Conflicting PDF Info vs XMP timestamps ==")
sigs = cs.forensic_anomaly_signals(
    {"members": [member("R1", "Lab A", "2026-03-10", 1.0, "PASS")]},
    {"R1": doc("j" * 64, created="D:20260301120000-05'00'",
               xmp={"xmp_create_date": "2026-02-01T10:00:00Z"})})
names = [x["signal"] for x in sigs]
check("Info/XMP creation-date disagreement is raised",
      any("XMP and Info" in n for n in names), f"{names}")
check("every signal carries evidence", all(x.get("evidence") for x in sigs))
check("every signal carries a confidence", all(x.get("confidence") for x in sigs))
check("every signal offers innocent alternatives",
      all(x.get("alternative_explanations") for x in sigs))
check("no signal name alleges wrongdoing",
      not any(w in n.lower() for n in names for w in ("fraud", "tamper", "falsif", "manipul")))

print("\n== 7b. ModDate before CreationDate, and created-before-test-date ==")
sigs = cs.forensic_anomaly_signals(
    {"members": [member("R1", "Lab A", "2026-06-14", 1.0, "PASS")]},
    {"R1": doc("k" * 64, created="D:20260601120000-05'00'", modified="D:20260501090000-05'00'")})
names = [x["signal"] for x in sigs]
check("ModDate precedes CreationDate is raised", any("precedes" in n for n in names), f"{names}")
check("created-before-test-date is raised",
      any("before the test date" in n for n in names), f"{names}")
check("the created-before-test signal says it is NOT a lab event",
      any("NOT a laboratory event" in x["confidence"] for x in sigs), f"{sigs}")

# ═════════ 8. ABSENT METADATA ═════════
print("\n== 8. Absent metadata ==")
sigs = cs.forensic_anomaly_signals(
    {"members": [member("R1", "Lab A", "2026-06-14", 1.0, "PASS")]}, {"R1": doc("l" * 64)})
check("a document with no dates raises no timestamp signals", sigs == [], f"{sigs}")
labels, conf, unexp = cs.classify_conflict_forensics(
    case1, {"R1": doc("", available=False), "R2": doc("", available=False)})
check("no preserved documents -> Insufficient evidence",
      "Insufficient evidence to determine the relationship" in labels, f"{labels}")
check("confidence says none preserved", conf.startswith("NONE"), conf)

# ═════════ 9. TIMEZONE HANDLING ═════════
print("\n== 9. Timestamp timezone handling ==")
iso, tz = cs._pdf_date_parse("D:20260614101507-05'00'")
check("ISO normalized", iso == "2026-06-14 10:15:07", f"{iso!r}")
check("original offset preserved", tz and "05" in tz, f"{tz!r}")
iso_z, tz_z = cs._pdf_date_parse("D:20250110190144Z00'00'")
check("Zulu offset preserved", iso_z == "2025-01-10 19:01:44" and tz_z and "Z" in tz_z,
      f"{iso_z!r} {tz_z!r}")
check("unparseable -> None", cs._pdf_date_parse("not a date")[0] is None)
check("empty -> None", cs._pdf_date_parse("")[0] is None)

# ═════════ 10. INCREMENTAL UPDATES + SIGNATURE COVERAGE (V18.7) ═════════
# V18.7 replaced the old presence-only "modified after signing" guess with a DETERMINATION from the
# validated /ByteRange. Signature-coverage signals must therefore come from the validator, never
# from the mere presence of a signature alongside an incremental save.
print("\n== 10. Incremental updates and signature coverage ==")
sigs = cs.forensic_anomaly_signals(
    {"members": [member("R1", "Lab A", "2026-06-14", 1.0, "PASS")]},
    {"R1": doc("m" * 64, incr=2, sig=True)})
names = [x["signal"] for x in sigs]
check("incremental updates raised", any("incremental" in n.lower() for n in names), f"{names}")
check("an incremental save is described as normal",
      any("normal result" in x["alternative_explanations"] for x in sigs))
check("signature PRESENCE alone no longer raises a post-signing claim",
      not any("signed byte range" in n.lower() for n in names), f"{names}")

# with a real validator verdict, the determination fires and carries the arithmetic
d_app = doc("n" * 64, incr=1, sig=True)
d_app["signatures"] = {
    "signature_count": 1,
    "post_signing_modification": "content_appended_after_signed_range",
    "determination_basis": ("the widest signature covers bytes 0..900 but the file is 1,000 bytes, "
                            "leaving 100 byte(s) AFTER the signed range"),
    "cryptographic_digest_check": "PASS - digest matches",
    "signatures": [{"index": 1, "unsigned_trailing_bytes": 100, "digest_match": True,
                    "gap_matches_contents": True}]}
sigs2 = cs.forensic_anomaly_signals(
    {"members": [member("R1", "Lab A", "2026-06-14", 1.0, "PASS")]}, {"R1": d_app})
n2 = [x["signal"] for x in sigs2]
check("a determined post-signing append IS raised",
      any("AFTER the signed byte range" in n for n in n2), f"{n2}")
check("the determination carries HIGH confidence",
      any(x["confidence"].startswith("HIGH") for x in sigs2 if "AFTER the signed" in x["signal"]))
check("it offers innocent explanations",
      any("coverage fact" in x["alternative_explanations"] for x in sigs2
          if "AFTER the signed" in x["signal"]))

# a digest mismatch is raised on its own
d_bad = doc("o" * 64, sig=True)
d_bad["signatures"] = {"signature_count": 1, "post_signing_modification": "none_detected",
                       "determination_basis": "covers the file",
                       "cryptographic_digest_check": "MISMATCH",
                       "signatures": [{"index": 1, "digest_match": False,
                                       "cms_message_digest_hex": "aa" * 32,
                                       "digest_algorithm_inferred": "sha256",
                                       "gap_matches_contents": True}]}
sigs3 = cs.forensic_anomaly_signals(
    {"members": [member("R1", "Lab A", "2026-06-14", 1.0, "PASS")]}, {"R1": d_bad})
n3 = [x["signal"] for x in sigs3]
check("a digest mismatch is raised", any("does NOT match" in n for n in n3), f"{n3}")
check("the mismatch signal is HIGH confidence",
      any(x["confidence"].startswith("HIGH") for x in sigs3 if "does NOT match" in x["signal"]))

# ═════════ 11. UNRECOVERABLE SOURCE PDFs ═════════
print("\n== 11. Unrecoverable source documents ==")
r = cs.extract_pdf_forensics("MMBR.DOES.NOT.EXIST.9999", {})
check("missing document reports unavailable", r.get("available") is False)
check("it is not fabricated", "sha256" not in r or not r.get("sha256"))
check("it explains that version history is unpublished",
      "version history" in (r.get("note") or ""), f"{r.get('note')}")
check("an empty registration number is handled", cs.extract_pdf_forensics("", {})["available"] is False)

# ═════════ 12. HASH PRESERVATION AND CACHE INTEGRITY ═════════
print("\n== 12. Hash-addressed preservation and cache integrity ==")
PDF_A = (b"%PDF-1.4\n1 0 obj<</Type/Catalog>>endobj\ntrailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF\n")
PDF_B = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/X 2>>endobj\ntrailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF\n")
_real_dir, _real_man = cs.FORENSIC_ORIGINALS_DIR, cs.FORENSIC_MANIFEST
with tempfile.TemporaryDirectory() as td:
    cs.FORENSIC_ORIGINALS_DIR = os.path.join(td, "originals")
    cs.FORENSIC_MANIFEST = os.path.join(td, "manifest.json")
    man = {}
    sha_a, path_a = cs.preserve_original_pdf("RX", raw=PDF_A, source_url="u1", manifest=man)
    check("original preserved", bool(sha_a) and os.path.exists(path_a))
    check("stored hash-addressed", os.path.basename(path_a) == f"{sha_a}.pdf")
    check("manifest records the version", len(man["RX"]["versions"]) == 1)
    check("manifest records the source url", man["RX"]["versions"][0]["source_url"] == "u1")
    check("manifest records a retrieval timestamp", bool(man["RX"]["versions"][0]["retrieved_at"]))
    sha_a2, path_a2 = cs.preserve_original_pdf("RX", raw=PDF_A, source_url="u1", manifest=man)
    check("identical bytes de-duplicate to one file", sha_a2 == sha_a and path_a2 == path_a)
    check("de-duplication adds no manifest version", len(man["RX"]["versions"]) == 1)
    sha_b, path_b = cs.preserve_original_pdf("RX", raw=PDF_B, source_url="u2", manifest=man)
    check("a DIFFERENT version is preserved alongside", sha_b != sha_a and os.path.exists(path_b))
    check("the earlier original is NOT overwritten", os.path.exists(path_a))
    check("manifest now holds both versions", len(man["RX"]["versions"]) == 2)
    check("non-PDF bytes are rejected",
          cs.preserve_original_pdf("RY", raw=b"not a pdf")[0] is None)
    # structure read from real bytes
    rec = cs.extract_pdf_forensics("RX", {}, raw_path=path_a)
    check("preserved original is readable offline", rec.get("available") is True)
    check("SHA-256 matches the preserved bytes", rec.get("sha256") == sha_a)
    check("PDF version read from the header", rec.get("pdf_version") == "1.4", rec.get("pdf_version"))
    check("incremental updates computed", rec.get("incremental_updates") == 0,
          rec.get("incremental_updates"))
    store = {}
    cs.extract_pdf_forensics("RX", store, raw_path=path_a)
    again = cs.extract_pdf_forensics("RX", store, raw_path=path_a)
    check("hash-keyed reuse avoids re-parsing", again.get("reused_from_store") is True)
    check("store key includes the parser version",
          any(f":v{cs.FORENSIC_PARSER_VERSION}" in k for k in store))
cs.FORENSIC_ORIGINALS_DIR, cs.FORENSIC_MANIFEST = _real_dir, _real_man

# ═════════ 13. TRIGGERED-ONLY, AND A CAP THAT NEVER HIDES WORK ═════════
print("\n== 13. Triggered-only scope and the persistent queue ==")
enr, st = cs.build_conflict_forensics([], session=None, allow_network=False, max_cases=5)
check("no cases -> nothing examined", enr == [] and st["cases_examined"] == 0)
many = [dict(case3) for _ in range(40)]
enr2, st2 = cs.build_conflict_forensics(many, session=None, allow_network=False, max_cases=4)
check("examination is capped", st2["cases_examined"] == 4, st2["cases_examined"])
check("the full population is reported", st2["cases_total"] == 40)
check("deferred cases are QUEUED, not hidden", st2["pending_queued"] == 36, st2["pending_queued"])
check("no network access when not permitted", st2["docs_refetched"] == 0)
check("summary counts identity mismatches", "identity_mismatches" in st2)
check("summary counts unresolved cases", "unresolved_cases" in st2)

# ═════════ 14. VOCABULARY ═════════
print("\n== 14. Classification vocabulary ==")
bad = [l for l in cs.FORENSIC_RELATIONSHIPS
       if any(w in l.lower() for w in ("fraud", "manipul", "falsif", "misconduct", "tamper"))]
check("no relationship label alleges wrongdoing", not bad, f"{bad}")
check("all 11 required categories present", len(cs.FORENSIC_RELATIONSHIPS) == 11,
      f"{len(cs.FORENSIC_RELATIONSHIPS)}")

print("\n" + "=" * 76)
print(f"  {len(OK)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILED: " + "; ".join(FAIL))
    print("=" * 76)
    sys.exit(1)
print("  TARGETED COA PDF METADATA FORENSICS REGRESSION: ALL PASS")
print("=" * 76)
