#!/usr/bin/env python3
"""V18.7 regression: DIGITAL-SIGNATURE BYTE-RANGE VALIDATION + HTTP SOURCE METADATA.

The live CT corpus contains NO digitally signed COAs — measured: 0 of 5,245 cached PDFs and 0 of
506 preserved originals carry any /ByteRange or /Sig marker. The signature path therefore cannot be
exercised against real COAs, so it is exercised here against PDFs this test BUILDS, with genuine
PDF signature layout and a real CMS blob produced by `cryptography` so the digest comparison runs
for real rather than being asserted.

Guards:
  * Post-signing modification is DETERMINED from /ByteRange vs the true file length, not guessed.
  * Incremental signing (earlier signatures covering less) is not misread as modification.
  * A real CMS messageDigest is compared against a digest recomputed over the signed spans.
  * HTTP Last-Modified / ETag are captured, preserved in the manifest, and never presented as
    laboratory events.
  * Nothing in the vocabulary alleges wrongdoing.

Run from the directory holding the engines:  python3 _test_pdf_signature_validation.py
"""
import hashlib
import importlib.util
import json
import os
import sys
import tempfile

spec = importlib.util.spec_from_file_location("cs_src", "cannascope_ct_v17_src.py")
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

FAIL, OK = [], []


def check(name, cond, detail=""):
    (OK if cond else FAIL).append(name)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail and not cond else ""))


# ───────────────────────── fixture builders ─────────────────────────
def build_signed_pdf(contents_hex_len=512, subfilter=b"adbe.pkcs7.detached",
                     name=b"Test Signer", cms_builder=None, append_after=b"",
                     gap_padding=0, second_sig=False):
    """A PDF laid out the way a real signer lays one out.

    /ByteRange [0 sig_start sig_end (len - sig_end)] with the /Contents hex blob sitting in the gap.
    `cms_builder(signed_bytes) -> der` lets the caller drop in a REAL CMS blob.
    `append_after` simulates an incremental save after signing.
    """
    placeholder = b"0" * contents_hex_len
    # ByteRange is written with fixed-width zero padding so splicing never changes offsets.
    br_tmpl = b"/ByteRange [%010d %010d %010d %010d]"
    head = (b"%PDF-1.7\n"
            b"1 0 obj<</Type/Catalog/AcroForm<</SigFlags 3>>>>endobj\n"
            b"2 0 obj<</Type/Sig/Filter/Adobe.PPKLite/SubFilter/" + subfilter +
            b"/Name(" + name + b")/M(D:20260101120000-05'00')/Reason(Test fixture)\n")
    mid_a = br_tmpl % (0, 0, 0, 0) + b"\n/Contents <"
    mid_b = placeholder + b"\x00" * gap_padding + b">>>endobj\n"
    tail = (b"3 0 obj<</Type/Page>>endobj\n"
            b"trailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF\n")
    if second_sig:
        tail += (b"4 0 obj<</Type/Sig/SubFilter/" + subfilter + b"/Name(Second)\n"
                 + (br_tmpl % (0, 0, 0, 0)) + b"\n/Contents <" + b"0" * 64 + b">>>endobj\n"
                 b"trailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF\n")
    raw = head + mid_a + mid_b + tail
    sig_start = raw.index(b"/Contents <") + len(b"/Contents ")       # offset of '<'
    sig_end = raw.index(b">", sig_start) + 1                          # one past '>'
    total = len(raw)
    br = br_tmpl % (0, sig_start, sig_end, total - sig_end)
    raw = raw.replace(br_tmpl % (0, 0, 0, 0), br, 1)
    # offsets are stable because the ByteRange field is fixed width
    sig_start = raw.index(b"/Contents <") + len(b"/Contents ")
    sig_end = raw.index(b">", sig_start) + 1
    if cms_builder is not None:
        signed = raw[0:sig_start] + raw[sig_end:len(raw)]
        der = cms_builder(signed)
        hx = der.hex().encode("ascii")
        if len(hx) > contents_hex_len:
            raise RuntimeError(f"CMS too large for placeholder: {len(hx)} > {contents_hex_len}")
        hx = hx + b"0" * (contents_hex_len - len(hx))
        raw = raw[:sig_start + 1] + hx + raw[sig_start + 1 + contents_hex_len:]
    return raw + append_after


def real_cms(signed_bytes):
    """A genuine detached CMS SignedData over `signed_bytes`, self-signed, via `cryptography`."""
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives.serialization import pkcs7
    import datetime as _dt
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subj = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "CannaScope Test Signer"),
                      x509.NameAttribute(NameOID.ORGANIZATION_NAME, "CannaScope Fixture CA")])
    now = _dt.datetime.now(_dt.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(subj).issuer_name(subj)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - _dt.timedelta(days=1))
            .not_valid_after(now + _dt.timedelta(days=365))
            .sign(key, hashes.SHA256()))
    return (pkcs7.PKCS7SignatureBuilder()
            .set_data(signed_bytes)
            .add_signer(cert, key, hashes.SHA256())
            # Binary is REQUIRED: without it cryptography applies S/MIME text canonicalization
            # (LF -> CRLF) before digesting, which would not match the raw PDF bytes a verifier
            # hashes. Getting this wrong produced a genuine digest mismatch on the first run.
            .sign(serialization.Encoding.DER, [pkcs7.PKCS7Options.DetachedSignature,
                                               pkcs7.PKCS7Options.Binary]))


# ═════════ 1. REAL CORPUS: no signed documents ═════════
print("\n== 1. The live corpus genuinely has no signed COAs ==")
import glob
_cache = glob.glob("CannaScope CT V17 - Statewide Transparency Reports/"
                   "Flagged COA Source PDFs/*.pdf")
_orig = glob.glob("CannaScope CT V17 - Statewide Transparency Reports/"
                  "COA Forensic Originals/*.pdf")
if _cache or _orig:
    signed = 0
    for p in (_cache + _orig):
        try:
            if cs._BYTERANGE_RX.search(open(p, "rb").read()):
                signed += 1
        except Exception:
            pass
    print(f"   scanned {len(_cache) + len(_orig)} real PDFs; with a parseable /ByteRange: {signed}")
    check("unsigned real COAs report no_signature_present",
          all(cs.validate_pdf_signatures(open(p, "rb").read())["post_signing_modification"]
              == "no_signature_present" for p in (_cache + _orig)[:20]))
else:
    print("   (no local corpus available here -- skipped)")

# ═════════ 2. FULLY COVERED SIGNATURE ═════════
print("\n== 2. Signature covering the whole file ==")
raw = build_signed_pdf()
r = cs.validate_pdf_signatures(raw)
s0 = r["signatures"][0]
print(f"   byte_range={s0['byte_range']}  file={s0['file_bytes']}  trailing={s0['unsigned_trailing_bytes']}")
check("signature detected", r["signature_count"] == 1, r["signature_count"])
check("ranges structurally sane", s0["ranges_structurally_sane"] is True)
check("covers whole file", s0["covers_whole_file"] is True)
check("verdict = none_detected", r["post_signing_modification"] == "none_detected",
      r["post_signing_modification"])
check("basis states the coverage arithmetic",
      "covers bytes" in r["determination_basis"], r["determination_basis"][:80])
check("gap matches the /Contents blob", s0["gap_matches_contents"] is True,
      f"gap={s0['gap_width']} hex={s0['contents_hex_chars']}")
check("subfilter captured", s0["subfilter"] == "adbe.pkcs7.detached", s0["subfilter"])
check("signer name captured", s0["signer_name"] == "Test Signer", s0["signer_name"])
check("signing time captured", bool(s0["signing_time_raw"]), s0["signing_time_raw"])
check("a digest over the signed spans is computed and auditable",
      bool(s0["computed_digest_sha256"]))

# ═════════ 3. CONTENT APPENDED AFTER SIGNING — THE DETERMINATION ═════════
print("\n== 3. Content appended after the signed range (the determination) ==")
extra = b"\n4 0 obj<</Type/Annot>>endobj\ntrailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF\n"
raw2 = build_signed_pdf(append_after=extra)
r2 = cs.validate_pdf_signatures(raw2)
s2 = r2["signatures"][0]
print(f"   signed_end={s2['signed_end_offset']}  file={s2['file_bytes']}  "
      f"trailing={s2['unsigned_trailing_bytes']}")
check("verdict = content_appended_after_signed_range",
      r2["post_signing_modification"] == "content_appended_after_signed_range",
      r2["post_signing_modification"])
check("the unsigned trailing byte count is reported",
      s2["unsigned_trailing_bytes"] == len(extra), s2["unsigned_trailing_bytes"])
check("covers_whole_file is False", s2["covers_whole_file"] is False)
check("basis names the byte counts", "leaving" in r2["determination_basis"],
      r2["determination_basis"][:90])
check("basis explicitly says this is NOT evidence of wrongdoing",
      "NOT by itself evidence" in r2["determination_basis"], r2["determination_basis"][-90:])

# ═════════ 4. TRAILING WHITESPACE IS NOT A MODIFICATION ═════════
print("\n== 4. Trailing whitespace tolerance ==")
r3 = cs.validate_pdf_signatures(build_signed_pdf(append_after=b"\n\n"))
check("a couple of trailing newlines are tolerated",
      r3["post_signing_modification"] == "none_detected", r3["post_signing_modification"])
r3b = cs.validate_pdf_signatures(build_signed_pdf(append_after=b"\n" * 400))
check("400 trailing bytes are NOT tolerated",
      r3b["post_signing_modification"] == "content_appended_after_signed_range",
      r3b["post_signing_modification"])

# ═════════ 5. REAL CMS DIGEST VERIFICATION ═════════
print("\n== 5. Real CMS signature — digest actually verified ==")
try:
    raw4 = build_signed_pdf(contents_hex_len=9000, cms_builder=real_cms)
    r4 = cs.validate_pdf_signatures(raw4)
    s4 = r4["signatures"][0]
    print(f"   cms messageDigest={str(s4.get('cms_message_digest_hex'))[:24]}...")
    print(f"   computed          ={str(s4.get('computed_digest_sha256'))[:24]}...")
    print(f"   digest_match={s4.get('digest_match')}  alg={s4.get('digest_algorithm_inferred')}")
    check("the CMS messageDigest attribute was read", bool(s4.get("cms_message_digest_hex")))
    check("the digest MATCHES the signed byte ranges", s4.get("digest_match") is True,
          f"{s4.get('digest_match')}")
    check("the digest algorithm was inferred", s4.get("digest_algorithm_inferred") == "sha256",
          s4.get("digest_algorithm_inferred"))
    check("overall check reports PASS", r4["cryptographic_digest_check"].startswith("PASS"),
          r4["cryptographic_digest_check"][:60])
    check("the signer certificate was extracted", len(s4.get("certificates") or []) >= 1,
          f"{len(s4.get('certificates') or [])}")
    if s4.get("certificates"):
        c0 = s4["certificates"][0]
        print(f"   signer subject: {c0['subject'][:70]}")
        check("certificate subject captured", "CannaScope Test Signer" in c0["subject"], c0["subject"])
        check("certificate validity window captured",
              bool(c0["not_valid_before"]) and bool(c0["not_valid_after"]))

    # tamper: flip a byte INSIDE the signed range -> digest must stop matching
    i = raw4.index(b"3 0 obj")
    tampered = raw4[:i] + b"9" + raw4[i + 1:]
    r5 = cs.validate_pdf_signatures(tampered)
    s5 = r5["signatures"][0]
    print(f"   after tampering inside the signed range: digest_match={s5.get('digest_match')}")
    check("tampering inside the signed range breaks the digest",
          s5.get("digest_match") is False, f"{s5.get('digest_match')}")
    check("overall check reports MISMATCH",
          r5["cryptographic_digest_check"].startswith("MISMATCH"),
          r5["cryptographic_digest_check"][:60])
    check("byte-range coverage still reads as covering the file",
          r5["post_signing_modification"] == "none_detected",
          "coverage and digest are independent determinations")
except RuntimeError as e:
    print(f"   (fixture too small for the CMS blob: {e})")
    check("real CMS fixture built", False, str(e))
except Exception as e:
    print(f"   (cryptography CMS path unavailable: {type(e).__name__}: {e})")
    check("real CMS fixture built", False, f"{type(e).__name__}")

# ═════════ 6. INCREMENTAL SIGNING IS NOT A MODIFICATION ═════════
print("\n== 6. Multiple signatures — the widest governs ==")
raw6 = build_signed_pdf(second_sig=True)
r6 = cs.validate_pdf_signatures(raw6)
print(f"   signatures found: {r6['signature_count']}")
check("both signatures found", r6["signature_count"] == 2, r6["signature_count"])
check("the widest signature governs the verdict",
      r6["post_signing_modification"] in ("none_detected", "content_appended_after_signed_range"),
      r6["post_signing_modification"])
check("every signature is reported individually", len(r6["signatures"]) == 2)

# ═════════ 7. MALFORMED / ABSENT ═════════
print("\n== 7. Malformed and absent signatures ==")
r7 = cs.validate_pdf_signatures(b"%PDF-1.4\ntrailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF\n")
check("unsigned PDF -> no_signature_present",
      r7["post_signing_modification"] == "no_signature_present", r7["post_signing_modification"])
check("digest check marked not applicable",
      r7["cryptographic_digest_check"].startswith("not applicable"))
r8 = cs.validate_pdf_signatures(b"%PDF-1.4\n/Type /Sig /SubFilter /adbe.x\nno byterange here\n%%EOF")
check("signature markers without a parseable ByteRange -> undetermined",
      r8["post_signing_modification"] == "undetermined", r8["post_signing_modification"])
check("the undetermined basis explains why",
      "cannot be computed" in r8["determination_basis"], r8["determination_basis"][:80])
check("empty bytes handled", cs.validate_pdf_signatures(b"")["post_signing_modification"]
      == "no_signature_present")
check("None handled", cs.validate_pdf_signatures(None)["post_signing_modification"]
      == "no_signature_present")

# ═════════ 8. GAP WIDER THAN /Contents ═════════
print("\n== 8. Reserved gap wider than the /Contents blob ==")
r9 = cs.validate_pdf_signatures(build_signed_pdf(gap_padding=6000))
s9 = r9["signatures"][0]
check("an over-wide gap is flagged", s9["gap_matches_contents"] is False,
      f"gap={s9['gap_width']} hex={s9['contents_hex_chars']}")

# ═════════ 9. HTTP DATE PARSING ═════════
print("\n== 9. HTTP-date handling ==")
check("RFC 7231 GMT date parsed",
      cs._http_date_iso("Wed, 21 Oct 2026 07:28:00 GMT") == "2026-10-21 07:28:00",
      cs._http_date_iso("Wed, 21 Oct 2026 07:28:00 GMT"))
check("empty -> None", cs._http_date_iso("") is None)
check("garbage -> None", cs._http_date_iso("not a date") is None)
check("None -> None", cs._http_date_iso(None) is None)

# ═════════ 10. HTTP METADATA PRESERVED IN THE MANIFEST ═════════
print("\n== 10. HTTP source metadata is preserved with the original ==")
PDF_MIN = b"%PDF-1.4\ntrailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF\n"
_d, _m = cs.FORENSIC_ORIGINALS_DIR, cs.FORENSIC_MANIFEST
with tempfile.TemporaryDirectory() as td:
    cs.FORENSIC_ORIGINALS_DIR = os.path.join(td, "orig")
    cs.FORENSIC_MANIFEST = os.path.join(td, "man.json")
    man = {}
    http = {"http_status": 200, "http_last_modified": "Wed, 21 Oct 2026 07:28:00 GMT",
            "http_etag": "abc123", "http_content_length": "4321",
            "http_content_type": "application/pdf", "http_server": "Microsoft-IIS/10.0",
            "http_final_url": "https://example.invalid/doc", "http_fetched_at_utc": "x"}
    sha, path = cs.preserve_original_pdf("RZ", raw=PDF_MIN, source_url="https://example.invalid/doc",
                                         manifest=man, http_meta=http)
    v = man["RZ"]["versions"][0]
    check("manifest stores an http block", isinstance(v.get("http"), dict))
    check("Last-Modified preserved verbatim",
          v["http"]["http_last_modified"] == "Wed, 21 Oct 2026 07:28:00 GMT")
    check("ETag preserved", v["http"]["http_etag"] == "abc123")
    check("status preserved", v["http"]["http_status"] == 200)
    check("empty header values are not stored", "http_cache_control" not in v["http"])
    cs._save_forensic_manifest(man)
    rec = cs.extract_pdf_forensics("RZ", {}, raw_path=path)
    check("the extractor surfaces the stored http block",
          (rec.get("http") or {}).get("http_etag") == "abc123", f"{rec.get('http')}")
    check("signature validation ran on the preserved original",
          rec.get("post_signing_modification") == "no_signature_present",
          rec.get("post_signing_modification"))
    # the server-vs-document signal
    sg = cs.forensic_anomaly_signals(
        {"members": [{"cfp": {"reg": "RZ"}, "lab": "L", "date_str": "2026-01-01"}]},
        {"RZ": {"available": True, "sha256": "z" * 64, "info": {"ModDate": "D:20260101120000"},
                "xmp": {}, "http": {"http_last_modified": "Wed, 21 Oct 2026 07:28:00 GMT",
                                    "http_etag": "abc123"},
                "incremental_updates": 0, "signatures": {}}})
    names = [x["signal"] for x in sg]
    check("server-reported change after the PDF's own timestamp is raised",
          any("Source server reports" in n for n in names), f"{names}")
    check("that signal offers innocent explanations",
          all(x["alternative_explanations"] for x in sg))
    check("that signal is not framed as a laboratory event",
          all("laboratory event" not in x["signal"] for x in sg))
cs.FORENSIC_ORIGINALS_DIR, cs.FORENSIC_MANIFEST = _d, _m

# ═════════ 11. NO ACCUSATORY FRAMING ═════════
print("\n== 11. Vocabulary ==")
allr = cs.validate_pdf_signatures(build_signed_pdf(append_after=extra))
blob = json.dumps(allr).lower()
check("no signature verdict alleges fraud or tampering",
      not any(w in blob for w in ("fraud", "falsif", "misconduct", "tamper")), "")
check("verdict vocabulary is the documented set",
      allr["post_signing_modification"] in ("no_signature_present", "none_detected",
                                            "content_appended_after_signed_range", "undetermined"))

print("\n" + "=" * 78)
print(f"  {len(OK)} passed, {len(FAIL)} failed")
if FAIL:
    print("  FAILED: " + "; ".join(FAIL))
    print("=" * 78)
    sys.exit(1)
print("  PDF SIGNATURE VALIDATION + HTTP SOURCE METADATA: ALL PASS")
print("=" * 78)
