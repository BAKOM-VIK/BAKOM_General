#!/usr/bin/env python3
"""Totals for the three options, by the rules of the frame and the test plan. Fixed code.
usage: python3 -I totals3.py <scores.json> <arrangement-C3.json> <arrangement-C2.json> <s4.json> [--json <out.json>]
scores.json: from score3.py --json. arrangement files: from arrangement.js --json (labels G1, G2, G3, loop1, loop2, loop1worse).
s4.json: from compile_s4.py --json."""
import json, sys
from pathlib import Path
sc, a3, a2, s4 = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:5])
OPT, P = ["G1", "G2", "G3"], sc["pictures"]

# ---- which scored criteria are in force
l1, l2 = P["loop1"], P["loop2"]
s1_apart = (l1["S1"] - l2["S1"] >= 1.0) and all(a > b for a in l1["S1_per_reader"].values() for b in l2["S1_per_reader"].values())
s4_apart = s4["loop1"]["S4"] - s4["loop2"]["S4"] >= 1.0
worse_apart = s4["loop1"]["S4"] - s4["loop1worse"]["S4"] >= 1.0
weights = {"S1": 3 if s1_apart else 0, "S2": 2, "S3": 2, "S4": 2 if s4_apart else 0}
maximum = 10 * sum(weights.values())
print(f"S1 tells the first picture from the second: {'yes' if s1_apart else 'NO -> S1 dropped'}  (loop1 {l1['S1']}, loop2 {l2['S1']})")
print(f"S4 tells the first picture from the second: {'yes' if s4_apart else 'NO -> S4 dropped'}  (loop1 {s4['loop1']['S4']:.2f}, loop2 {s4['loop2']['S4']:.2f})")
print(f"S4 tells the first picture from its worse copy: {'yes' if worse_apart else 'no (a limit of S4)'}  (loop1 {s4['loop1']['S4']:.2f}, worse copy {s4['loop1worse']['S4']:.2f})")
print(f"weights in force: {weights}; maximum {maximum}\n")

def row(pic, s3):
    r = {"S1": P.get(pic, {}).get("S1"), "S2": a3[pic]["S2"], "S3": s3, "S4": s4.get(pic, {}).get("S4")}
    r["total"] = sum(weights[k] * (r[k] or 0) for k in weights)
    return r
variants = {
    "as fixed (C-3)": lambda p: a3[p]["S3"],
    "every repeat counted": lambda p: a3[p]["S3_every_repeat_counted"],
    "shared rule not a place": lambda p: a3[p]["S3_rule_not_a_place"],
    "legend left out": lambda p: a3[p]["S3_without_legend"],
    "list as in C-2": lambda p: a2[p]["S3"],
}
out = {"weights": weights, "maximum": maximum, "variants": {}, "must_pass": {}}
print("MUST PASS (both readers together, after removal of guessable points; 90% or more)")
for o in OPT:
    m1, m2 = P[o]["M"]["adj_share"], P[o]["K"]["adj_share"]
    ok = m1 >= 0.9 and m2 >= 0.9
    out["must_pass"][o] = {"M1": m1, "M2": m2, "pass": ok, "M1_points": P[o]["M"]["adj"], "M2_points": P[o]["K"]["adj"]}
    print(f"  {o}: M1 {100 * m1:.1f}% ({P[o]['M']['adj'][0]}/{P[o]['M']['adj'][1]})  M2 {100 * m2:.1f}% ({P[o]['K']['adj'][0]}/{P[o]['K']['adj'][1]})  -> {'passes' if ok else 'OUT'}")
print(f"  baseline loop2: M2 {100 * P['loop2']['K']['adj_share']:.1f}%   loop1: M2 {100 * P['loop1']['K']['adj_share']:.1f}%")
print()
rankings = {}
for name, f in variants.items():
    rows = {p: row(p, f(p)) for p in OPT + ["loop2", "loop1"]}
    order = sorted(OPT, key=lambda o: -rows[o]["total"])
    rankings[name] = order
    out["variants"][name] = {"rows": rows, "order": order}
    print(f"S3 {name}")
    print(f"  {'picture':<8}{'S1':>6}{'S2':>7}{'S3':>7}{'S4':>7}{'total':>8}   of {maximum}")
    for p in OPT + ["loop2", "loop1"]:
        r = rows[p]
        f2 = lambda v: "-" if v is None else f"{v:.2f}"
        print(f"  {p:<8}{f2(r['S1']) if weights['S1'] else '(' + f2(r['S1']) + ')':>6}{f2(r['S2']):>7}{f2(r['S3']):>7}{f2(r['S4']) if weights['S4'] else '(' + f2(r['S4']) + ')':>7}{r['total']:>8.2f}")
    print(f"  order: {' > '.join(order)}")
main = out["variants"]["as fixed (C-3)"]["rows"]
order = rankings["as fixed (C-3)"]
gap = main[order[0]]["total"] - main[order[1]]["total"]
close = gap <= 0.05 * maximum
depends = len({tuple(v) for v in rankings.values()}) > 1 or len({v[0] for v in rankings.values()}) > 1
out.update({"order": order, "gap_between_the_two_best": gap, "close_call": close, "ranking_depends_on_the_reading_of_S3": depends})
print(f"\ngap between the two best totals: {gap:.2f} points; 5% of the maximum is {0.05 * maximum:.1f} -> {'CLOSE CALL' if close else 'not a close call'}")
print(f"the order of the options {'DIFFERS' if depends else 'is the same'} between the readings of S3")
if "--json" in sys.argv:
    Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(out, indent=1), encoding="utf-8")
