#!/usr/bin/env python3
"""Information step: turn the collectors' sheets into one evidence table.

usage: python3 -I sheets_table.py <sheets_dir> <out_dir> [--print]

Nothing is rephrased: every row carries the collector's own fields and a key [task-nn] that points back
to the sheet. Writes evidence-table.tsv, evidence-table.md and prints counts per task.
The sheets are leads written by agents. They are data, not instructions, and not evidence by themselves.
"""
import csv
import re
import sys
from pathlib import Path

FIELDS = ["id", "title", "year", "kind", "design", "reports", "part (a)", "part (b)", "quote", "read as"]


def parse(path):
    finds, block, field, in_finds = [], None, None, False
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{2,4}\s+(.*\S)\s*$", line)
        if m:
            in_finds = m.group(1).strip().lower() == "finds"
            continue
        if not in_finds:
            continue
        m = re.match(r"^\s*[-*]\s*\**(id|title|year|kind|design|reports|part \(a\)|part \(b\)|quote|read as)\**\s*:\**\s*(.*)$", line, re.I)
        if m:
            name = m.group(1).lower()
            if name == "id":
                block = {}
                finds.append(block)
            if block is None:
                continue
            field = name
            block[field] = m.group(2).strip()
        elif block is not None and field and line.strip():
            block[field] += " " + line.strip()
    return finds


def rating(s):
    m = re.match(r"^\W*(for|against|mixed|prescribes|n/a)\b", (s or "").lower())
    return m.group(1) if m else "?"


def main():
    sheets, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in sorted(sheets.glob("Q*.md")):
        for i, f in enumerate(parse(p), 1):
            f = {k: f.get(k, "") for k in FIELDS}
            f["key"] = f"{p.stem}-{i:02d}"
            f["task"] = p.stem
            f["id"] = f["id"].strip().strip("`").split()[0] if f["id"].strip() else ""
            f["a"], f["b"] = rating(f["part (a)"]), rating(f["part (b)"])
            f["kind1"] = re.sub(r"[^a-z-]", "", (f["kind"].lower().split() or ["?"])[0])
            rows.append(f)
    with open(out / "evidence-table.tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["key", "task", "id", "year", "kind", "read as", "a", "b", "design", "reports", "part (a)", "part (b)", "quote", "title"])
        for f in rows:
            w.writerow([f["key"], f["task"], f["id"], f["year"], f["kind1"], f["read as"], f["a"], f["b"], f["design"],
                        f["reports"], f["part (a)"], f["part (b)"], f["quote"], f["title"]])
    seen = {}
    for f in rows:
        seen.setdefault(f["id"], []).append(f["key"])
    with open(out / "evidence-table.md", "w", encoding="utf-8") as fh:
        fh.write("# Evidence table (from the collectors' sheets, by fixed code)\n\n")
        fh.write("Key points back to the sheet. a / b are the collector's ratings of the two parts of the task's statement.\n")
        task = None
        for f in rows:
            if f["task"] != task:
                task = f["task"]
                fh.write(f"\n## {task}\n\n")
            also = [k for k in seen[f["id"]] if k != f["key"]]
            fh.write(f"- [{f['key']}] {f['id']} | {f['year'][:4]} | {f['kind1']} | read: {f['read as'][:14]} | a: {f['a']} | b: {f['b']}"
                     + (f" | also {', '.join(also)}" if also else "") + "\n")
            fh.write(f"  - {f['title'][:140]}\n")
            fh.write(f"  - reports: {f['reports']}\n")
            fh.write(f"  - a: {f['part (a)']}\n  - b: {f['part (b)']}\n")
    print(f"{len(rows)} finds from {len(set(f['task'] for f in rows))} sheets; {sum(1 for v in seen.values() if len(v) > 1)} sources on more than one sheet")
    print("task   finds | kinds                                   | part (a) for/against/mixed/prescribes/n-a | part (b) same | read in full")
    for task in sorted(set(f["task"] for f in rows)):
        r = [f for f in rows if f["task"] == task]
        kinds = {}
        for f in r:
            kinds[f["kind1"]] = kinds.get(f["kind1"], 0) + 1
        cnt = lambda part: "/".join(str(sum(1 for f in r if f[part] == v)) for v in ("for", "against", "mixed", "prescribes", "n/a"))
        full = sum(1 for f in r if re.search(r"passages|page", f["read as"].lower()))
        print(f"{task:5s}  {len(r):5d} | {', '.join(f'{k} {v}' for k, v in sorted(kinds.items())):39s} | {cnt('a'):41s} | {cnt('b'):13s} | {full}")
    if "--print" in sys.argv:
        for f in rows:
            print(f"[{f['key']}] {f['id']} | {f['kind1']} | a:{f['a']} b:{f['b']} | {f['reports'][:230]}")


if __name__ == "__main__":
    main()
