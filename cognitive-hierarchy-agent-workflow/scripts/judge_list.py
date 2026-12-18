#!/usr/bin/env python3
"""Turn the scorer's list of missed points into the list a blind judge reads.
usage: python3 -I judge_list.py <misses.tsv> <content-pack.json> <out.md>
The list has no sheet, picture or reader name: an id, the question, the fact the point stands for, and the answer."""
import json, sys
misses, pack, out = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")), sys.argv[3]
rows = [l.rstrip("\n").split("\t") for l in open(misses, encoding="utf-8") if l.strip()]
with open(out, "w", encoding="utf-8") as fh:
    fh.write("# Missed points\n\nFor each entry: does the ANSWER state the FACT?\n\n")
    for mid, qid, pk, qtext, desc, ans in rows:
        fact = pack.get(f"{qid}.{pk}", "(pattern) " + desc)
        fh.write(f"## {mid}\nQUESTION: {qtext}\nFACT: {fact}\nANSWER: {ans}\n\n")
print(f"{len(rows)} entries -> {out}")
