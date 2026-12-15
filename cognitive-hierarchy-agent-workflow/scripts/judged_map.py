#!/usr/bin/env python3
"""Join the blind judge's verdicts with the private list of which sheet each missed point came from.
usage: python3 -I judged_map.py <verdicts file written by the judge> <misses.tsv.private> <out judged.tsv>
A verdict line starts with the miss id, then accept or reject, then a reason. Prints the counts and every accepted point."""
import re, sys
verdicts, private, out = sys.argv[1:4]
where = {}
for l in open(private, encoding="utf-8"):
    c = l.rstrip("\n").split("\t")
    if len(c) == 4: where[c[0]] = c[1:]
got, acc = {}, []
for l in open(verdicts, encoding="utf-8", errors="replace"):
    m = re.match(r"\W*(m\d{3})\W+(accept|reject)\b[\s|:,\-]*(.*)$", l.strip(), re.I)
    if m: got[m.group(1)] = (m.group(2).lower(), m.group(3).strip())
with open(out, "w", encoding="utf-8") as fh:
    for mid, (sheet, qid, pk) in sorted(where.items()):
        v, why = got.get(mid, ("missing", ""))
        fh.write(f"{sheet}\t{qid}\t{pk}\t{v}\t{mid}\t{why}\n")
        if v == "accept": acc.append((mid, sheet, qid, pk, why))
n = len(where)
print(f"missed points sent: {n}; verdicts found: {sum(1 for m in where if m in got)}; accepted: {len(acc)}; rejected: {sum(1 for m in where if got.get(m, ('',))[0] == 'reject')}; without a verdict: {sum(1 for m in where if m not in got)}")
for a in acc: print("  accepted:", *a)
