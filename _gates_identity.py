#!/usr/bin/env python3
"""V17.5.0 Producer Identity acceptance gates G1-G6. Usage: python3 _gates_identity.py "<report folder>" """
import json, os, re, sys
import fitz

RPT = sys.argv[1]
EXP = os.path.join(RPT, "Data Exports")
pdf = [f for f in os.listdir(RPT) if f.endswith(".pdf")][0]
body = "\n".join(fitz.open(os.path.join(RPT, pdf))[i].get_text() for i in range(fitz.open(os.path.join(RPT, pdf)).page_count))
open("/tmp/_report_body.txt", "w").write(body)
canon = json.load(open(os.path.join(EXP, "producers_canonical.json")))
ranking = json.load(open(os.path.join(EXP, "producer_ranking.json")))

results = {}
# G1 — no banned smoosh patterns
g1 = not re.search(r'Earl Baker \(Early Birds\)|Early Birds \(Earl Baker\)', body)
results["G1 no banned smoosh (Earl Baker/Early Birds)"] = g1
# G2 — no LLC suffix used as a producer label parenthetical in the body findings/ranking rows.
#      (Exclude the Producer Identity appendix lines, which legitimately list the LLC in its own column.)
appendix_terms = ("Legal Entity (LLC)", "IDENTITY COLLISION", "Chain A", "Chain B")
bad_g2 = [ln for ln in body.splitlines()
          if re.search(r'(LLC|Inc\.|Corp\.|Co\.)\s*\(', ln) and not any(t in ln for t in appendix_terms)]
results["G2 no LLC-as-label parenthetical in body"] = (len(bad_g2) == 0)
# G3 — canonical model keeps 3 levels separate
g3 = (all('(' not in (p.get('trade_name') or '') for p in canon)
      and all(isinstance(p['dba_brands'], list) for p in canon)
      and all((p['trade_name'] not in (p.get('legal_entity_llc') or '') ) or p.get('legal_entity_llc') is None
              or p['trade_name'] != p.get('legal_entity_llc') for p in canon))
results["G3 canonical keeps 3 levels separate"] = g3
# G4 — ranking one row per producer_id
ids = [r['producer_id'] for r in ranking]
results["G4 ranking one row per producer_id"] = (len(ids) == len(set(ids)))
# G6 — collision detection from the canonical model
from collections import defaultdict
m = defaultdict(set)
for p in canon:
    for b in (p['dba_brands'] + [p['trade_name']]):
        if b and b.strip():
            m[b.strip().lower()].add(p.get('legal_entity_llc') or p['producer_id'])
collisions = [k for k, v in m.items() if len(v) > 1]
results["G6 collisions detected (model)"] = collisions
# G5 — collision <-> surfaced contract: IF collisions exist, the body MUST carry an IDENTITY COLLISION block
g5 = ("IDENTITY COLLISION" in body) if collisions else True
results["G5 collision surfaced iff exists"] = g5

print("=" * 60)
allpass = True
for k, v in results.items():
    if k.startswith("G6"):
        print(f"  {k}: {v}")
        continue
    ok = bool(v)
    allpass = allpass and ok
    print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    if not ok and k.startswith("G2") and bad_g2:
        for ln in bad_g2[:3]:
            print("       offending:", ln.strip()[:90])
print("=" * 60)
print("ALL GATES PASS" if allpass else "SOME GATES FAILED")
print(f"producers in canonical model: {len(canon)} | ranking rows: {len(ranking)} | collisions: {len(collisions)} -> {collisions[:6]}")
# trade_names that still contain a parenthetical (must be 0)
paren = [p['trade_name'] for p in canon if '(' in (p.get('trade_name') or '')]
print(f"trade_names with a parenthetical (must be 0): {len(paren)} {paren[:4]}")
