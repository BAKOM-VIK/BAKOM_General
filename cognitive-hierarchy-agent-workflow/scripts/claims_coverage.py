#!/usr/bin/env python3
"""Which finds of the evidence table are used in the claims file, and which are not.

usage: python3 -I claims_coverage.py <evidence-table.tsv> <claims.md> [--all]

Prints counts per task and rating, then every unused find rated against or mixed
(with --all: every unused find). A find counts as used when its id appears in a
source key of the claims file (for web and page finds: when the host or slug of
its address appears in a key).
"""
import csv, re, sys
from pathlib import Path

tsv, claims = Path(sys.argv[1]), Path(sys.argv[2]).read_text(encoding="utf-8")
show_all = "--all" in sys.argv
keys = set(re.findall(r"^\s*- \[([^\]]+)\]", claims, flags=re.M))
key_blob = " ".join(keys).lower()

rows = list(csv.DictReader(open(tsv, encoding="utf-8"), delimiter="\t"))
used, unused = [], []
for r in rows:
    fid = (r["id"] or "").strip()
    low = fid.lower()
    hit = False
    if re.match(r"^(arxiv|pmcid|pmid):", low):
        hit = low in key_blob
    else:
        # web address or page: build the stored page name (<task>--<slug of the address>) and compare
        m = re.search(r"https?://(\S+)", fid)
        addr = m.group(1) if m else low
        slug = re.sub(r"[^a-z0-9]+", "-", addr.lower().replace("www.", "")).strip("-")
        name = f"{r['task']}--{slug}".lower()
        for k in keys:
            kind, _, rest = k.partition(":")
            if kind == "page" and rest.lower() in name:
                hit = True
            if kind == "web" and rest.lower() in fid.lower():
                hit = True
    (used if hit else unused).append(r)

print(f"finds: {len(rows)}   used in claims: {len(used)}   not used: {len(unused)}")
def tally(rs):
    t = {}
    for r in rs:
        for col in ("a", "b"):
            v = (r[col] or "").strip() or "-"
            t[v] = t.get(v, 0) + 1
    return "  ".join(f"{k}:{v}" for k, v in sorted(t.items()))
print("ratings of used finds   (parts a and b):", tally(used))
print("ratings of unused finds (parts a and b):", tally(unused))
print()
for r in unused:
    crit = {"against", "mixed"} & {(r["a"] or "").strip(), (r["b"] or "").strip()}
    if crit or show_all:
        print(f"{r['key']:7} {r['id'][:46]:46} a={r['a']:9} b={r['b']:9} {r['read as'][:9]:9} | {r['title'][:70]}")
        print(f"        reports: {r['reports'][:230]}")
