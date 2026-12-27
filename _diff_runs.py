#!/usr/bin/env python3
"""Per-finding diff between two CannaScope run folders.

Usage:
    python3 _diff_runs.py <OLD_RUN_DIR> <NEW_RUN_DIR> <OUT_DIR> [--label-old V17.6.0] [--label-new V18.8.0]
                          [--window-start YYYY-MM-DD] [--window-end YYYY-MM-DD]

`--window-start/--window-end` declare the COMPARABLE window: the intersection of the two runs'
scan windows. Two runs scanned over different windows produce membership differences that are
pure coverage, not changed judgment, and reporting them together overstates the change. Added
and removed findings are therefore split into `in_window` (attributable to engine/rule changes)
and `out_of_window` (attributable to the scan window moving). Omit the flags and every row is
treated as in-window, which is only correct when both runs scanned the same window.

Joins every CSV export the two runs share, on a per-table natural key, and writes:
    <OUT_DIR>/<table>__added.csv      findings present only in NEW
    <OUT_DIR>/<table>__removed.csv    findings present only in OLD
    <OUT_DIR>/<table>__changed.csv    same key, at least one compared field differs
    <OUT_DIR>/SUMMARY.csv             per-table counts
    <OUT_DIR>/SUMMARY.md              human-readable rollup

Design notes (fail loud, per project discipline):
  * A table is only diffed when BOTH runs carry it AND the headers match exactly. A header
    change is reported as SCHEMA_CHANGED rather than silently joined on a guessed subset.
  * `rank` / `review_priority` are presentation ordering, not findings. They are excluded
    from change detection and reported separately as reorder-only movement, so a table whose
    membership is identical does not read as 100% changed.
  * Rows whose key is empty are never dropped. They are grouped under the literal key
    `<NO_KEY>` and compared as whole rows, so a finding can never vanish from the diff.
  * Duplicate keys within one file are kept and compared positionally within the key group.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import Counter, OrderedDict, defaultdict

# Columns that express presentation order, not the finding itself.
VOLATILE = ("rank", "review_priority")

# Natural keys per export. First tuple whose columns all exist in the header wins.
KEYS: dict[str, tuple[tuple[str, ...], ...]] = {
    "CannaScope_CT_V15_Validated_Flagged.csv": (("coa", "product"),),
    "ombudsman_closeness.csv": (("coa", "product", "analyte"),),
    "compliance_flags.csv": (("coa", "product", "rule_category", "finding"),),
    "conflicting_coa_results.csv": (("lab1_coa", "lab2_coa", "test_category", "product"),),
    "convenient_lab_result_groupings.csv": (("shared_identifier", "test_category"), ("coa", "product")),
    "Multiple_COA_Alert.csv": (("product", "producer_dba"), ("coa", "product")),
    "thc_conflict_rootcause.csv": (("coa", "product"),),
    "high_thc_flower_noninfused.csv": (("coa", "product"),),
    "non_remediable_elemental_contamination.csv": (("coa", "product", "analyte"), ("coa", "product")),
    "tym_standard_review.csv": (("coa", "product"),),
    "COA_Provenance_Audit.csv": (("coa",), ("coa", "product")),
    "COA_Source_Mismatch_Review.csv": (("coa",), ("coa", "product")),
    "coa_verification_queue.csv": (("coa",), ("coa", "product")),
    "coa_extraction_held.csv": (("coa",), ("coa", "product")),
    "zero_result_verification_queue.csv": (("coa", "product", "analyte"), ("coa", "product")),
    "producer_coverage_reconciliation.csv": (("producer_dba",),),
    "producer_dba_identity_confidence.csv": (("producer_dba",),),
    "category_coverage.csv": (("type",), ("category",)),
    "validation_coverage.csv": (("metric",), ("check",)),
    "self_audit.csv": (("check",), ("metric",)),
    "coverage_gap_diagnosis.csv": (("reason",), ("category",)),
    "coa_format_confidence_by_year.csv": (("year",),),
    "cache_provenance_audit.csv": (("coa",), ("field",)),
    "glyph_coverage_audit.csv": (("glyph",), ("codepoint",)),
    "layout_overflow_audit.csv": (("section",), ("page",)),
}
# Every severity_<analyte>.csv shares one key.
for _a in ("arsenic", "cadmium", "chromium", "lead", "mercury", "total_aerobic_bacteria", "yeast_mold"):
    KEYS[f"severity_{_a}.csv"] = (("coa", "product"),)

# Exports that are run telemetry, not findings. Counted, never row-diffed.
TELEMETRY = {"debug_log.csv", "debug_log.json", "run_failure_audit.json"}

NO_KEY = "<NO_KEY>"

# Candidate test-date columns, in preference order, for window stratification.
DATE_COLS = ("date", "test_date", "lab1_date", "lab2_date", "year")

# Published findings vs run diagnostics. Only the finding class carries the headline: a
# diagnostic table recomputed over a different window turns over wholesale by design, and
# counting that as "a finding changed" is exactly the overstatement this tool exists to avoid.
FINDING_TABLES = {
    "CannaScope_CT_V15_Validated_Flagged.csv",
    "Multiple_COA_Alert.csv",
    "compliance_flags.csv",
    "conflicting_coa_results.csv",
    "high_thc_flower_noninfused.csv",
    "non_remediable_elemental_contamination.csv",
    "ombudsman_closeness.csv",
    "thc_conflict_rootcause.csv",
    "tym_standard_review.csv",
    "medical_only_flower_above_cap.csv",
    "product_type_conflict_held.csv",
} | {f"severity_{a}.csv" for a in
     ("arsenic", "cadmium", "chromium", "lead", "mercury", "total_aerobic_bacteria", "yeast_mold")}


def date_col(header: list[str]) -> str:
    for c in DATE_COLS:
        if c in header:
            return c
    return ""


def in_window(row: dict[str, str], col: str, start: str, end: str) -> bool:
    """True when the row's test date falls in the comparable window.

    A row with no parseable date is treated as IN window: an undated finding must never be
    silently excused as 'coverage', which would hide a real removal.
    """
    if not col or not (start or end):
        return True
    v = (row.get(col) or "").strip()
    if not v:
        return True
    if len(v) == 4 and v.isdigit():  # a bare year column: compare at year granularity
        if start and v < start[:4]:
            return False
        if end and v > end[:4]:
            return False
        return True
    v = v[:10]
    if len(v) < 10 or v[4] != "-":
        return True
    if start and v < start:
        return False
    if end and v > end:
        return False
    return True


def read_csv(path: str) -> tuple[list[str], list[dict[str, str]]]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rdr = csv.DictReader(fh)
        hdr = list(rdr.fieldnames or [])
        rows = [{k: (v if v is not None else "") for k, v in r.items() if k is not None} for r in rdr]
    return hdr, rows


def pick_key(name: str, header: list[str]) -> tuple[str, ...]:
    for cand in KEYS.get(name, ()):
        if all(c in header for c in cand):
            return cand
    # Fall back to the whole row minus volatile ordering columns: a set diff.
    return tuple(c for c in header if c not in VOLATILE)


def key_of(row: dict[str, str], cols: tuple[str, ...]) -> str:
    vals = [(row.get(c) or "").strip() for c in cols]
    return NO_KEY if not any(vals) else "\u001f".join(vals)


def group(rows: list[dict[str, str]], cols: tuple[str, ...]) -> "OrderedDict[str, list[dict[str, str]]]":
    out: OrderedDict[str, list[dict[str, str]]] = OrderedDict()
    for r in rows:
        out.setdefault(key_of(r, cols), []).append(r)
    return out


def diff_table(name: str, old_path: str, new_path: str, out_dir: str,
               win_start: str = "", win_end: str = "") -> dict:
    old_hdr, old_rows = read_csv(old_path)
    new_hdr, new_rows = read_csv(new_path)

    rec = {
        "table": name,
        "old_rows": len(old_rows),
        "new_rows": len(new_rows),
        "delta": len(new_rows) - len(old_rows),
        "status": "OK",
        "table_class": "finding" if name in FINDING_TABLES else "diagnostic",
        "key": "",
        "date_col": "",
        "attributable": "",
        "added": 0,
        "added_in_window": 0,
        "added_out_of_window": 0,
        "added_unattributable": 0,
        "removed": 0,
        "removed_in_window": 0,
        "removed_out_of_window": 0,
        "removed_unattributable": 0,
        "changed": 0,
        "reorder_only": 0,
        "unchanged": 0,
        "changed_fields": {},
    }
    if old_hdr != new_hdr:
        rec["status"] = "SCHEMA_CHANGED"
        rec["key"] = "n/a"
        rec["schema_only_old"] = [c for c in old_hdr if c not in new_hdr]
        rec["schema_only_new"] = [c for c in new_hdr if c not in old_hdr]
        return rec

    kcols = pick_key(name, new_hdr)
    rec["key"] = "+".join(kcols) if len(kcols) < len(new_hdr) else "<whole row>"
    cmp_cols = [c for c in new_hdr if c not in VOLATILE]

    g_old, g_new = group(old_rows, kcols), group(new_rows, kcols)
    added, removed, changed = [], [], []
    field_hits: Counter[str] = Counter()

    for k in g_new:
        if k not in g_old:
            added.extend(g_new[k])
    for k in g_old:
        if k not in g_new:
            removed.extend(g_old[k])

    for k in g_new:
        if k not in g_old:
            continue
        a, b = g_old[k], g_new[k]
        if len(a) != len(b):
            # Multiplicity change inside one key: report the surplus/deficit explicitly.
            if len(b) > len(a):
                added.extend(b[len(a):])
            else:
                removed.extend(a[len(b):])
        for ro, rn in zip(a, b):
            diffs = [c for c in cmp_cols if (ro.get(c) or "") != (rn.get(c) or "")]
            moved = [c for c in VOLATILE if c in new_hdr and (ro.get(c) or "") != (rn.get(c) or "")]
            if diffs:
                field_hits.update(diffs)
                row = {"_key": k.replace("\u001f", " | "), "_changed_fields": ";".join(diffs)}
                for c in new_hdr:
                    row[f"old__{c}"] = ro.get(c, "")
                    row[f"new__{c}"] = rn.get(c, "")
                changed.append(row)
            elif moved:
                rec["reorder_only"] += 1
            else:
                rec["unchanged"] += 1

    rec["added"], rec["removed"], rec["changed"] = len(added), len(removed), len(changed)
    rec["changed_fields"] = dict(field_hits.most_common())

    dcol = date_col(new_hdr)
    rec["date_col"] = dcol or "(none)"
    # With a window declared, a table carrying no test date cannot be stratified, so its
    # movement is UNATTRIBUTABLE — never silently credited to an engine/rule change.
    windowed = bool(dcol) or not (win_start or win_end)
    rec["attributable"] = "yes" if windowed else "UNATTRIBUTABLE (no date column)"
    tag = (lambda r: "in_window" if in_window(r, dcol, win_start, win_end) else "out_of_window") \
        if windowed else (lambda r: "unattributable")
    for r in added:
        r["_window"] = tag(r)
    for r in removed:
        r["_window"] = tag(r)
    for fld, rows in (("added", added), ("removed", removed)):
        c = Counter(r["_window"] for r in rows)
        rec[f"{fld}_in_window"] = c["in_window"]
        rec[f"{fld}_out_of_window"] = c["out_of_window"]
        rec[f"{fld}_unattributable"] = c["unattributable"]

    stem = name[:-4] if name.endswith(".csv") else name
    for suffix, rows, hdr in (
        ("added", added, ["_window"] + new_hdr),
        ("removed", removed, ["_window"] + old_hdr),
        ("changed", changed, (["_key", "_changed_fields"] + [f"{p}__{c}" for c in new_hdr for p in ("old", "new")]) if changed else []),
    ):
        if not rows:
            continue
        path = os.path.join(out_dir, f"{stem}__{suffix}.csv")
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=hdr, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("old_run")
    ap.add_argument("new_run")
    ap.add_argument("out_dir")
    ap.add_argument("--label-old", default="OLD")
    ap.add_argument("--label-new", default="NEW")
    ap.add_argument("--window-start", default="", help="comparable-window start, YYYY-MM-DD")
    ap.add_argument("--window-end", default="", help="comparable-window end, YYYY-MM-DD")
    args = ap.parse_args()

    old_ex = os.path.join(args.old_run, "Data Exports")
    new_ex = os.path.join(args.new_run, "Data Exports")
    for p in (old_ex, new_ex):
        if not os.path.isdir(p):
            print(f"FATAL: no 'Data Exports' under {p!r}", file=sys.stderr)
            return 2
    os.makedirs(args.out_dir, exist_ok=True)

    old_files = {f for f in os.listdir(old_ex) if not f.startswith(".")}
    new_files = {f for f in os.listdir(new_ex) if not f.startswith(".")}
    shared = sorted(old_files & new_files)
    only_old = sorted(old_files - new_files)
    only_new = sorted(new_files - old_files)

    records, skipped = [], []
    for name in shared:
        if name in TELEMETRY or not name.endswith(".csv"):
            skipped.append(name)
            continue
        records.append(diff_table(name, os.path.join(old_ex, name), os.path.join(new_ex, name),
                                  args.out_dir, args.window_start, args.window_end))

    sum_cols = ["table", "table_class", "status", "attributable", "key", "date_col",
                "old_rows", "new_rows", "delta",
                "added", "added_in_window", "added_out_of_window", "added_unattributable",
                "removed", "removed_in_window", "removed_out_of_window", "removed_unattributable",
                "changed", "reorder_only", "unchanged", "changed_fields"]
    with open(os.path.join(args.out_dir, "SUMMARY.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=sum_cols, extrasaction="ignore")
        w.writeheader()
        for r in records:
            w.writerow({**r, "changed_fields": ";".join(f"{k}={v}" for k, v in r["changed_fields"].items())})

    with open(os.path.join(args.out_dir, "SUMMARY.json"), "w", encoding="utf-8") as fh:
        json.dump({"old_run": args.old_run, "new_run": args.new_run,
                   "label_old": args.label_old, "label_new": args.label_new,
                   "exports_only_in_old": only_old, "exports_only_in_new": only_new,
                   "skipped_telemetry": skipped, "tables": records}, fh, indent=2)

    moved = [r for r in records if r["added"] or r["removed"] or r["changed"] or r["status"] != "OK"]
    still = [r for r in records if r not in moved]

    win = f"{args.window_start or '-∞'} .. {args.window_end or '+∞'}"
    find = [r for r in records if r["table_class"] == "finding"]
    diag = [r for r in records if r["table_class"] != "finding"]
    f_in = sum(r["added_in_window"] + r["removed_in_window"] + r["changed"] for r in find)
    f_out = sum(r["added_out_of_window"] + r["removed_out_of_window"] for r in find)
    f_un = sum(r["added_unattributable"] + r["removed_unattributable"] for r in find)
    d_mv = sum(r["added"] + r["removed"] + r["changed"] for r in diag)

    L = []
    L.append(f"# Per-finding diff — {args.label_old} → {args.label_new}\n")
    L.append(f"- OLD run: `{args.old_run}`")
    L.append(f"- NEW run: `{args.new_run}`")
    L.append(f"- Comparable window: **{win}**")
    L.append(f"- Shared exports diffed: **{len(records)}** · identical: **{len(still)}** · "
             f"moved: **{len(moved)}** · telemetry skipped: {len(skipped)}")
    L.append(f"- Exports only in {args.label_old}: {len(only_old)} · only in {args.label_new}: {len(only_new)}")
    L.append("")
    L.append(f"## Headline — published findings only ({len(find)} finding tables)\n")
    L.append(f"| Bucket | Count | What it means |")
    L.append(f"|---|---:|---|")
    L.append(f"| **Attributable to engine/rule change** | **{f_in}** | dated in the comparable window, so both runs looked at it |")
    L.append(f"| Scan window moved | {f_out} | dated outside the window; {args.label_old} never looked at these |")
    L.append(f"| Unattributable | {f_un} | finding table with no test-date column; cannot be stratified |")
    L.append(f"\nDiagnostic/telemetry tables moved {d_mv} rows across {len(diag)} tables. Those are run "
             f"instrumentation recomputed over a different window, not published findings, and are excluded "
             f"from the headline. They are itemized below for completeness.\n")
    if args.window_start or args.window_end:
        L.append("> Rows dated outside the comparable window are coverage, not changed judgment: the older run "
                 "never looked at them. Only the in-window columns support a claim that a finding changed.\n")

    L.append(f"## Tables that moved\n")
    L.append("| Export | class | key | date col | " + f"{args.label_old} | {args.label_new} | Δ | "
             "added (in-win / out / unattr) | removed (in-win / out / unattr) | changed | reorder-only |")
    L.append("|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in sorted(moved, key=lambda r: (r["table_class"] != "finding",
                                          -(r["added_in_window"] + r["removed_in_window"] + r["changed"]),
                                          -abs(r["delta"]), r["table"])):
        L.append(f"| `{r['table']}` | {r['table_class']} | {r['key'][:60]} | {r.get('date_col','')} | "
                 f"{r['old_rows']} | {r['new_rows']} | {r['delta']:+d} | "
                 f"{r['added']} ({r['added_in_window']} / {r['added_out_of_window']} / {r['added_unattributable']}) | "
                 f"{r['removed']} ({r['removed_in_window']} / {r['removed_out_of_window']} / {r['removed_unattributable']}) | "
                 f"{r['changed']} | {r['reorder_only']} |")

    L.append(f"\n## Fields that changed, by export\n")
    any_f = False
    for r in sorted(moved, key=lambda r: r["table"]):
        if r["changed_fields"]:
            any_f = True
            L.append(f"- `{r['table']}`: " + ", ".join(f"`{k}` ×{v}" for k, v in r["changed_fields"].items()))
    if not any_f:
        L.append("_No same-key field changes: every movement is membership (added/removed), not a value edit._")

    if only_new:
        L.append(f"\n## Exports new in {args.label_new}\n")
        for f in only_new:
            L.append(f"- `{f}`")
    if only_old:
        L.append(f"\n## Exports dropped since {args.label_old}\n")
        for f in only_old:
            L.append(f"- `{f}`")

    L.append(f"\n## Tables identical across both runs ({len(still)})\n")
    L.append(", ".join(f"`{r['table']}`" for r in sorted(still, key=lambda r: r["table"])) or "_none_")
    L.append("")

    with open(os.path.join(args.out_dir, "SUMMARY.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))

    print(f"diffed {len(records)} shared exports -> {args.out_dir}")
    print(f"  moved: {len(moved)}  identical: {len(still)}  new exports: {len(only_new)}  dropped: {len(only_old)}")
    for r in sorted(moved, key=lambda r: -abs(r["delta"]))[:12]:
        print(f"  {r['table']:<52} {r['old_rows']:>6} -> {r['new_rows']:<6} "
              f"(+{r['added']}/-{r['removed']}/~{r['changed']}) {r['status']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
