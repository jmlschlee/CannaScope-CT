# CannaScope CT — HANDOFF (V18.8.1)

**Written:** 2026-10-20 · **Supersedes:** `00_READ_FIRST_HANDOFF_V17.5.1.md`
**Purpose:** a fresh session should be able to pick this up cold. Read §1–§4 first.

---

## 0. TL;DR

* **Live version: V18.8.1** — V18.8.0 plus the lightweight-metadata/reconciliation patch
  (`_V18_LEGAL_AUDIT/09_…md`). Version constants in the source still read `18.8.0`; bump them
  if a distinct release number is wanted.
* **Work in the FLAT tree `/Users/josiahschlee/Downloads/`.** That is where the canonical source,
  the engines, the builder and the accumulated run state live. The folder
  `00_CannaScope_LATEST_V17.6.0/` is an ARCHIVE whose `cannascope_ct_v17_src.py` is a **stale
  V17.5.1 copy — do not build from it.**
* **Everything relevant is also copied, labeled, into `00_CannaScope_LATEST_V17.6.0/_V18_HANDOFF/`**
  (see §3).
* **15/15 curated test files pass** (the 14 below + `_test_case_reconciliation.py`, 60 assertions).
  A full 32-file sweep shows one FAILURE, `_test_training_ledger.py`, which fails **identically on
  the pre-patch source** — pre-existing, tracked as open-work item #2, not a regression.
* **GITHUB: COMMIT MADE, PUSH BLOCKED.** A complete V18.8.0 commit is staged and committed in a
  ready-to-push clone at **`/Users/josiahschlee/Downloads/CannaScope-CT-PUSH-V18.8.0`**
  (commit `66d5e1e`, 1 ahead of `origin/main`, clean tree). The push itself returns **403
  Permission denied** — the credential can read but has no write scope. See §8.
* Latest report: see §5 for the path. Window **2025-01-01 → 2026-10-19**.

---

## 1. WHERE EVERYTHING IS

| Thing | Path |
|---|---|
| **Canonical source (EDIT THIS)** | `/Users/josiahschlee/Downloads/cannascope_ct_v17_src.py` |
| Engines | `/Users/josiahschlee/Downloads/cannascope_ct_v{4,5}.py`, `ct_cannabis_names.py`, `coa_csv_cache.py`, `cannascope_multiproduct.py`, `cannascope_ocr_worker.py` |
| Builder | `/Users/josiahschlee/Downloads/_make_v17.py` |
| **Built self-contained program** | `/Users/josiahschlee/Downloads/CannaScope_CT_V17.py` (13,548,520 B, V18.8.0) |
| Run output root (`OUT_DIR`) | `/Users/josiahschlee/Downloads/CannaScope CT V17 - Statewide Transparency Reports/` |
| Release zips (3 OS) | `/Users/josiahschlee/Downloads/CannaScopeCT-V18.8.0-{Windows,macOS,Linux}.zip` |
| **Labeled handoff bundle** | `00_CannaScope_LATEST_V17.6.0/_V18_HANDOFF/` |
| Audit/research docs | `00_CannaScope_LATEST_V17.6.0/_V18_LEGAL_AUDIT/` (7 markdown files + `primary_sources/`) |
| V17.6.0 baseline (preserved) | `00_CannaScope_LATEST_V17.6.0/_BASELINE_V17.6.0_20261019/` |
| Source backups | `/Users/josiahschlee/Downloads/cannascope_ct_v17_src.py.V18*BACKUP_*` |

### Persistent state in `OUT_DIR` (do not delete)
| File | What it is |
|---|---|
| `Conflict Fingerprints.json` | ~30,590 per-COA comparison records, 2015–2026, all labs. **Cross-run; never prune.** Not part of the embedded seed — a fresh folder starts empty and silently loses history. |
| `COA Forensic Originals/` | **506+** hash-addressed original COA PDFs (`<sha256>.pdf`). Never overwritten. |
| `COA Forensic Manifest.json` | 591 registration↔sha↔file↔url↔retrieval records, incl. HTTP blocks |
| `COA Forensic Metadata.json` | hash-keyed deep-metadata cache (`reg:sha:v<parser>`) |
| `COA Forensic Queue.json` | deferred forensic cases (pending count is printed in the report) |
| `COA Lightweight Fingerprints.json` | **V18.8.1** — `by_sha` cheap metadata records + `by_reg` version history for EVERY retrieved COA. Feeds metadata-nominated forensics and SHA-256 reuse. **Cross-run; never prune.** |
| `COA Data Cache.csv`, `Registry Cache.csv`, `Already-Scanned Skip List.txt`, `OCR Text Cache.json` | seeded from the embedded snapshot on first run |
| `Flagged COA Source PDFs/` | **PRUNABLE** — PDFs for unflagged records are deleted mid-scan (§7.1) |

---

## 2. HOW TO RUN

```bash
cd /Users/josiahschlee/Downloads

# authoritative report (the deliverable form)
SSL_CERT_FILE=$(python3 -c 'import certifi;print(certifi.where())') \
  python3 CannaScope_CT_V17.py statewide --since 2025-01-01 --until 2026-10-19 --validate --workers 8

# CHEAP RENDER SMOKE TEST — always do this after editing render code (≈2 min, 606 products,
# contains the named cases). Two full runs were lost to render-path errors that this catches.
SSL_CERT_FILE=$(python3 -c 'import certifi;print(certifi.where())') \
  python3 CannaScope_CT_V17.py statewide --since 2025-01-01 --until 2025-02-15 --validate --workers 8

# rebuild after editing any source/engine file
python3 _make_v17.py

# full test suite
for t in _test_recent_first_integrity.py _test_pdf_signature_validation.py _test_coa_forensics.py \
         _test_product_classification_adversarial.py _test_oct1_2026_transition.py \
         _test_market_status_and_product_type.py _test_conflict_fingerprint_ids.py \
         _test_provenance.py _test_b1_cannabinoid_legend.py _test_date_window.py \
         _test_consistency_math.py _test_acceptance_guards.py _test_coverage_gap.py \
         _test_altered_status.py; do python3 "$t" >/dev/null 2>&1 || echo "FAIL $t"; done

# identity gates against a rendered run folder
python3 _gates_identity.py "CannaScope CT V17 - Statewide Transparency Reports/<run folder>"
```

**Environment notes (hard-won):**
* macOS has **no `timeout`**. Use `nohup … &` plus an `until ! pgrep -f …` wait loop.
* Live runs need `SSL_CERT_FILE=$(python3 -c 'import certifi;print(certifi.where())')`.
* `--workers 8` is the proven-stable setting.
* **Runtime varies 4× with portal throttling.** The same 11,365-COA window took 17 min at
  0.13 s/COA and 55 min at 0.58 s/COA on the same day. Budget up to ~60 min.
* `python3 -I` breaks imports of the engines (isolated mode drops cwd from `sys.path`). Run project
  scripts **without** `-I`, from `/Users/josiahschlee/Downloads/`.

---

## 3. THE LABELED BUNDLE — `_V18_HANDOFF/`

| Folder | Contents |
|---|---|
| `01_SOURCE_canonical/` | `cannascope_ct_v17_src.py` (the one to edit) + `CannaScope_CT_V17__BUILT_V18.8.0.py` (the built artifact) |
| `02_ENGINES/` | v4, v5, names, cache, multiproduct, OCR worker |
| `03_TESTS_new/` | the 7 test files added across V18 |
| `04_TESTS_existing/` | the 7 pre-existing tests + `_gates_identity.py` |
| `05_BUILD_RELEASE/` | `_make_v17.py`, `_build_release_zips_v17.py`, `_gh_release.py`, `_gh_commit_files.py`, `streamlit_app.py`, `requirements.txt` |
| `06_RELEASE_ZIPS_V18.8.0/` | the 3 OS zips, built and ready to publish |
| `07_AUDIT_DOCS/` | all 7 audit/research markdown documents |

---

## 4. WHAT CHANGED V17.6.0 → V18.8.0, AND WHY

Full detail lives in `_V18_LEGAL_AUDIT/`. Condensed:

### Legal rules (V18.0.0) — `01_LEGAL_RESEARCH_LOG.md`
* **PA 26-100, not PA 26-8, controls potency from 2026-10-01.** PA 26-8 § 78 would have *deleted*
  the 35% flower cap; PA 26-100 repealed and substituted that section and **restored** it. Verified
  against primary statutory text (hashed PDFs in `primary_sources/`).
* From 2026-10-01: flower **35%**; concentrates **no cap**; other cannabis plant material **no cap**;
  prefilled vape cartridges **no cap**; all other products **70%**.
* **Flower became 35% on 2025-10-01** (30% before). That is an effective date, not a calendar year,
  and is asserted by tests at 2025-09-30 / 2025-10-01 / 2026-09-30 / 2026-10-01.
* Removed every "October 1, 2026 is after this window" statement (false for a window ending 10-19).
* Statistical narrative gated on the real p-value — p=0.129 is no longer called "statistically
  unusual".

### Market status (V18.1–18.2.1) — `02_…AUDIT.md`, `04_ADDENDUM…md`
* The caps bind **sale to consumers** and except qualifying patients/caregivers, so a >35% flower COA
  is **not** by itself a violation.
* The public registry's `Market` column (certificate-based) **survived** the 2026-09-30 BioTrack
  change and is 100% populated. Verified **not** potency-derived: 13.1% of ≤35% flower is
  medical-only, and 77% of >35% flower registry-wide is *not*.
* Provenance is honest: current-snapshot only, no DCP designation history, column semantics
  undocumented. 21 of 27 designations were byte-stable June→October.
* `cannascope_ct_v5.py` has its **own** registry loader — the one the run uses. It never mapped
  `Market`, so every product was `UNKNOWN`. Fixed, with a regression guard asserting the *run's*
  loader yields 0 unknown.

### Classification (V18.3) — `_test_product_classification_adversarial.py`
* `product_category()` never read the official `DOSAGE-FORM`. 2,021 vape-form products fell to
  "other"; 1,681 flower prerolls/grind were excluded from flower analysis entirely.
* "Hash Plant" is a real strain — bare-substring `hash` matching had misclassified 33 flower
  products as extract.
* 3 Curaleaf "Briq" vapes registered `Usable Marijuana` at 87–90% THC reached flower analysis.
* Added a **held review queue** (`typeconflict`) for contradicted evidence, incl. registry
  `Solvents Used = Yes` on a flower form.

### Lab precision (V18.4) — `05_LAB_REPORTING_PRECISION_FINDINGS.md`
* Northeast resolves to **50 CFU/g** at low values; Analytics to 100. Above 10,000 CFU/g Northeast is
  **99.7% exact multiples of 1,000** vs Analytics 33.5%.
* `_cg_round_cluster()` was scoring Northeast's **method resolution** as suspicious rounding (a fixed
  +10 on the Convenience Score). Now grid-aware and **suppressed with the suppression printed inline**.
* Non-detects are analysed separately; `<100` is never a measurement of 100.

### COA forensics (V18.5–18.7) — `06_…VALIDATION.md`, `07_…NAMED_CASES.md`
* Root cause of "0 preserved documents": the scan **deletes** a cached PDF when a record raises no
  severity flag, and conflict detection runs afterwards. Fixed with a hash-addressed preservation
  store + **targeted re-fetch**.
* Deep metadata from the **original bytes**: Info dict, XMP, PDF version, incremental-update
  structure, signatures, SHA-256, normalized content hash.
* **Identity coherence**: a shared lab **order/sample number** can never establish physical-lot
  identity. 40 of 108 cross-record cases (37%) were false matches. Only 13 have a confirmed shared lot.
* **Signature `/ByteRange` validation** determines post-signing modification; CMS `messageDigest`
  verified against the signed spans; signer certificates extracted. **0 of 5,245 real COAs are
  signed** — the path is fixture-tested, not corpus-proven.
* **HTTP source metadata** captured, with HEAD backfill. **The CT portal returns no `Last-Modified`,
  no `ETag`, no `Content-Length`** — recorded explicitly with its reason, so a blank is never
  unexplained. Consequence: the SHA-256 of preserved bytes is the only version identifier.
* Measured over the historical store: **388 cases, 629 documents, 0 missing, 5,278 metadata fields**
  (was 2 / 3 / 3 missing / 0).

### Named-case repairs (V18.8) — `07_…NAMED_CASES.md`
* **Curaleaf MMBR.0026360 → PARSER ERROR, not a source contradiction.** The source is a 12-page scan
  with **no text layer** (pdfium 0 chars, OCR 18,193) carrying **179 "Pass" vs 3 "Fail"** tokens,
  every "Fail" inside an OCR-flattened status column (`"… 5 of 5 Fail Status Fail Pass Pass Pass …"`).
  Added `_fail_match_is_column_legend()`; `safe_fail` True → **False**. Genuine failures still
  detected (6/6 controls).
* **Affinity MMBR.0028531 → integrity contradiction repaired.** Yeast & Mold **380,000 vs a 100,000
  limit** (380%, headroom −280,000, RED) sat at **rank 1** of a table captioned *"These products
  PASSED testing and are not unsafe"*, because `ombudsman_rows()` never checked pass status. Rows now
  carry `over_limit`, the render **splits** the groups, and the categorical safety claim is removed.
* **Two of my own bugs cost full runs** and are now guarded: `_CHG_TAG` defined inside a
  conditional render branch (`NameError`), and the integrity gate placed before `ombudsman` was
  assigned (`UnboundLocalError`). Both fixed; **always run the §2 smoke test after render edits.**
* **Pre-publication integrity gate** exits non-zero on critical contradictions and writes
  machine-readable results to `debug_log.json → integrity_results`.

---

### Lightweight metadata + conflict reconciliation (V18.8.1) — `09_…RECONCILIATION.md`

Targeted patch for the V18.8.x brief. **The adjudication already existed** —
`identity_coherence()` could prove two records were different physical lots — but every counter
re-derived its own total from the raw case list and ignored it, so a proven identity-matching error
was still published as a "conflicting COA record". Fixed at the data model:
`finalize_case_class()` assigns one final class per case, `build_case_reconciliation()` is the one
object every section reads, and `enforce_case_reconciliation()` aborts the run if the §5 accounting
identities fail. Added a cheap SHA-256 + byte-regex metadata pass over **every** retrieved COA
(hooked in `_process_product`, before the cache prunes) that can nominate documents for deep
forensics on metadata alone, with version preservation on byte change. New labeled report
subsection for rejected identity matches, explicitly **not** product findings.

---

## 5. LATEST REPORT

Run folders are under `OUT_DIR` as `<N> Statewide Report V18.8.0 10.20.26/`. Each contains the PDF,
`Final Remediation Report #N.txt`, and ~50 CSV/JSON exports in `Data Exports/`.

**Key exports added in V18:** `coa_conflict_forensics.csv` (86 cols, full hashes + raw metadata) ·
`medical_only_flower_above_cap.csv` · `product_type_conflict_held.csv` ·
`lab_reporting_precision.csv` · `lab_nondetect_patterns.csv` · `lab_precision_by_magnitude.csv` ·
`heavy_metal_extraction_gaps.csv` · `heavy_metal_panel_denominators.csv` ·
`27_medical_only_provenance_matrix.csv` (in `_V18_LEGAL_AUDIT/evidence/`).

**Key exports added in V18.8.1:** `case_reconciliation.csv` (the canonical counter object) ·
`rejected_identity_matches.csv` · `metadata_review_candidates.csv`. `conflicting_coa_results.csv`
gains `final_case_class`, `final_case_label`, `is_product_finding`.

---

## 6. TESTS — 15 CURATED FILES, ALL PASSING

| File | Assertions | Guards |
|---|---|---|
| `_test_recent_first_integrity.py` | 49 | THC date boundaries; MMBR.0026360 parser-vs-source; MMBR.0028531 over-limit; Earl Baker false match; PASS→PASS changes |
| `_test_pdf_signature_validation.py` | 54 | ByteRange coverage, real CMS digest match/mismatch, certificates, incremental signing, HTTP metadata |
| `_test_coa_forensics.py` | 83 | 11 relationship classes, preservation, hash dedupe, triggered-only + queue |
| `_test_product_classification_adversarial.py` | 51 | Briq, "'fused", Hash Plant, "Med" name, solvent conflicts |
| `_test_oct1_2026_transition.py` | 34 | the four effective-date boundaries × product types × market status |
| `_test_market_status_and_product_type.py` | 25 | market normalization, anti-circularity, v5-loader guard |
| `_test_conflict_fingerprint_ids.py` | 8 | Northeast space-grouped BioTrack tags |
| `_test_case_reconciliation.py` | 60 | **V18.8.1** — the §9 synthetic cases (a)–(g): rejected identity match, metadata-only, analytical conflict, reversal, changed-SHA preserved version, ModDate-only review lead, identical-SHA no-duplicate; plus the §5 accounting identities and three negative tests that re-introduce the old contradiction and prove the gate aborts |
| 7 pre-existing | — | provenance, B-1, date window, consistency math, acceptance guards, coverage gap, altered status |
| *not in the curated set* | — | `_test_training_ledger.py` **FAILS (pre-existing, 3 assertions)** — training_run_id handoff + pipeline-status disconnect. Verified identical on the pre-V18.8.1 source. |

---

## 7. KNOWN TRAPS (read before editing)

1. **`Flagged COA Source PDFs/` is pruned mid-scan.** Anything needing source bytes later must use
   `COA Forensic Originals/`. This caused the "0 preserved documents" defect.
2. **Two registry loaders exist.** `cannascope_ct_v5.py::_rows_from_csv_text` is the one the run
   uses; `cannascope_ct_v4.py`'s is not. Patch **v5** (or both).
3. **Render helpers are function-scoped.** `_catL` (≈7548) and `_PE_PURPLE` (≈7551) are defined
   mid-function; anything referencing them must come later. **`_CHG_TAG` was defined inside a
   conditional branch** and aborted a full render with `NameError` — it is now module-level
   `CHANGE_TAGS`. Use the smoke test.
4. **Variable order matters.** The integrity gate crashed a 55-minute run with `UnboundLocalError`
   because it referenced `ombudsman` before assignment (≈16296). Place new gates after their inputs.
5. **`ANALYSIS_VERSION` bumps invalidate all cached analytical conclusions** — intended on a rules
   change, but it forces a full cold re-read.
6. **Bare `python3 -I` breaks engine imports.** See §2.
7. **`inspect.getsource()` whitespace** does not always match `__doc__` verbatim — don't build tests
   on string-stripping it.
8. **`requirements.txt` differs between trees.** The archive folder holds a minimal 4-line file;
   the REPO holds the correct pinned list (requests, reportlab, pypdfium2, pdfplumber, Pillow,
   ocrmac/pytesseract, psutil, streamlit). Copying the archive one over the repo one breaks
   installs — caught at the last moment during the V18.8.0 commit.
9. **The conflict store is not seeded.** A fresh deployment silently loses cross-run detection, and
   nothing warns. Recommended next fix: migrate it like the other caches and warn when it holds no
   pre-window history.
10. **V18.8.1 — never count a conflict by `len(coa_conflicts)` again.** Every conflict, candidate,
    reversal and multiple-COA count must come from `case_recon` (`build_case_reconciliation()`).
    `enforce_case_reconciliation(fatal=True)` **aborts the run** if two counters disagree, so a new
    section that re-derives its own total will not ship — it will crash the run instead. Add the
    counter to the reconciliation object; do not filter the raw list.
11. **V18.8.1 — `case_recon` must stay assigned unconditionally.** It is built straight-line after
    the forensics call and read as far away as the console summary (≈17800) and `compute_run_audit`.
    Putting it behind an `if` would reproduce trap #3/#4 exactly.
12. **V18.8.1 — the lightweight scan hook is in `_process_product`, which runs under the thread
    pool.** All store mutation goes through `_LW_LOCK`. It must never raise into the scan: it is
    wrapped at the call site and internally, and a document it cannot read is counted
    `metadata_unavailable`, never as a suspicious signal.
13. **`_sha256_file` and `_FORENSIC_PDF_KEYS` are each defined TWICE** in the source (the later
    definition wins). Pre-existing, harmless, but confusing when grepping — collapse when convenient.

---

## 8. ⚠️ GITHUB: COMMIT READY, PUSH BLOCKED (403)

**A complete V18.8.0 commit exists and is ready to push.**

```
/Users/josiahschlee/Downloads/CannaScope-CT-PUSH-V18.8.0
  commit 66d5e1e  "CannaScope CT V18.8.0 — legal rules, market gating, classification,
                   lab precision, COA forensics"
  1 ahead of origin/main · working tree clean
  remote: https://github.com/jmlschlee/CannaScope-CT.git   (the desktop-app repo, NOT Lite)
```

**35 files**, taking the repo from **V17.5.1 → V18.8.0**: the built `CannaScope_CT_V17.py`
(V18.8.0), `cannascope_ct_v17_src.py`, the changed engines (`v4`, `v5`), 7 new test files,
`_gates_identity.py`, `_build_release_zips_v17.py`, **the three OS release zips**,
`HANDOFF_V18.8.0.md`, and `docs/V18_audit/` with all 7 audit documents, the 27-product provenance
matrix, and the 9 hashed primary government source PDFs.

### Measured credential state (2026-10-20)
| Check | Result |
|---|---|
| `api.github.com` reachable | ✅ 200 |
| PAT in `cannascope_ct.env` | ❌ **401** — dead/revoked, as the June handoff warned |
| `gh` CLI | ❌ not installed |
| `GH_TOKEN` / `GITHUB_TOKEN` env | ❌ not set |
| macOS keychain helper (`osxkeychain`) | ✅ configured, GitHub Desktop installed |
| `git ls-remote` **CannaScope-CT** | ✅ **works** — read access is fine |
| `git push` **CannaScope-CT** | ❌ **403 Permission denied to jmlschlee** — no write scope |
| `git ls-remote` **cannascope-lite** | ❌ 403 — cannot be touched even accidentally ✔ |

**So the keychain credential is read-only for this repo.** Nothing about the commit is wrong; only
the credential's scope is.

### To finish the push — easiest first
1. **GitHub Desktop:** *Add → Add Existing Repository…* →
   `/Users/josiahschlee/Downloads/CannaScope-CT-PUSH-V18.8.0` → click **Push origin**. Desktop will
   re-authenticate interactively if needed. The commit is already made; nothing needs re-staging.
2. **Re-auth the helper**, then `cd` to that folder and `git push origin main`.
3. **Token in your own shell** (never pasted into a chat transcript — that is what forced the last
   rotation), needs `Contents: write`:
   ```bash
   cd /Users/josiahschlee/Downloads/CannaScope-CT-PUSH-V18.8.0
   export GH_TOKEN=…
   git push origin main
   ```

### A tagged *Release* is a separate step
Releases are not git objects, so pushing does not create one. The three zips are committed **into
the repo**, which satisfies "all 3 OS types in the repo". For a tagged Release with the zips as
assets, run (needs an API token with `Contents: write`):
```bash
cd /Users/josiahschlee/Downloads
export GH_TOKEN=…
python3 _gh_release.py release
```

## 9. OPEN WORK, HIGHEST VALUE FIRST

1. ~~**Per-finding diff V17.6.0 → V18.8.0.**~~ **DONE 2026-10-20** —
   `_V18_LEGAL_AUDIT/08_PER_FINDING_DIFF_V17.6.0_TO_V18.8.0.md`, evidence under
   `_V18_LEGAL_AUDIT/evidence/diff_V17.6.0_to_V18.8.0/`, reusable tool
   `/Users/josiahschlee/Downloads/_diff_runs.py`.
   **The governing caveat: the two runs scanned DIFFERENT windows** (V17.6.0 2026-01-01→2026-10-19,
   5,842 reviewed; V18.8.0 2025-01-01→2026-10-19, 11,365 reviewed), so the diff is stratified by test
   date. Result: **35 changes attributable to engine/rule change** (34 of them cosmetic producer
   brand-list reordering, 1 genuinely new finding), **711 from the window moving**, 37 unattributable.
   **0 contaminant findings withdrawn in-window.** The High-THC 31→0 drop is fully traced: 27
   reclassified to `medical_only_flower_above_cap.csv`, 4 correctly excluded as infused pre-rolls.
   *Still open:* the 2025 stratum has no V17.6.0 counterpart and has never been diffed against
   anything; comparing judgment there would require re-running V17.6.0 over 2025, which would apply
   the superseded 30% flower cap and is **not** recommended.
2. **From the recent-first brief (2026-10-20), NOT done:** PART I/PART II report split with a
   "PROGRAM SELF-DIAGNOSTIC — NOT AN INDUSTRY FINDING" header; recent-first
   year prioritization; the 17 explicit multi-COA class names; forensics triggered on *any* multi-COA
   group (currently needs a shared strong ID); a "One Product / Many COAs" view; the panel-state
   taxonomy and coverage matrices by analyte/lab/year/template; training-pipeline version
   diagnostics (**this is what `_test_training_ledger.py` fails on**); recent producer/lab pattern
   recalculation (Fine Fettle arsenic, Rodeo cadmium, CTPharma lead/chromium, Theraplant, AGL).
   *("One canonical data model" was on this list and is now DONE — see item 0 below.)*

0. **DONE 2026-10-20 — the V18.8.x lightweight-metadata/reconciliation brief**
   (`CannaScope_V18_8_Lightweight_Fix_Prompt_for_Claude.pdf`), all 10 sections. See
   `_V18_LEGAL_AUDIT/09_V18.8.1_LIGHTWEIGHT_METADATA_AND_RECONCILIATION.md`. Headlines:
   one canonical `build_case_reconciliation()` object every section reads; a run-aborting gate on the
   §5 accounting identities; a cheap SHA-256 + byte-regex metadata pass over **every** retrieved COA
   that can nominate documents for deep forensics; version preservation on byte change; and the Earl
   Baker Super Buff Cherry case reclassified everywhere as a **rejected identity match** (1 candidate
   examined, 0 confirmed same-lot conflicts, 1 rejected, 0 reversals).
3. **Curaleaf MMBR.0026361** — `Aspergillus species: DETECTED` confirmed (Analytics, 2025-01-24,
   yeast & mold PASS 600). Full source/registry/disposition/retest validation **not** done.
4. **Independence correction** for repeated same-lot measurements in the near-limit screen, plus a
   multiple-comparisons adjustment across producer×lab groupings.
5. **§8 PDF readability redesign** and **§7 source-binding counter reconciliation** (623/301/617/6/15
   denominators) — both deferred from the earlier correction brief.
6. **Forensic limits:** signature byte ranges validated but signatures not cryptographically
   *chain*-verified; earlier object-level document states not reconstructed; image-only COAs have no
   content hash (OCR deliberately not invoked in forensics); 68 "PDF created before the test date"
   cases not individually explained; 55 `order_id_only` cases remain uncorroborated.
7. **Conflict-store seeding + per-lab fingerprint-coverage gate** (see §7.8).

---

## 10. DISCIPLINE TO KEEP

Fix at root → add a guard → wire a gate → regenerate → run every gate as an assert → write the
changelog. **Never loosen fail-loud validation to make a test pass.** When evidence is ambiguous,
publish the ambiguity (`LEGAL_REVIEW_REQUIRED`, `HOLD_FOR_REVIEW`, "not independently confirmed")
rather than a guess. Never convert UNKNOWN into a violation, never call high THC contamination, and
never treat a missing extraction as a zero.
