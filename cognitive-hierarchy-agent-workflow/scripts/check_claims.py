#!/usr/bin/env python3
"""Deterministic check: are the quoted words in the claims file really in the stored sources?

Usage: python3 -I check_claims.py <claims.md> <loop2_data_dir> <loop1_data_dir>

For every line `- [key] «quote» «quote»` the script loads the stored text for `key`
and reports each quote as found or missing. It checks wording only, not whether the
claim follows from the evidence.
"""
import json
import re
import sys
from pathlib import Path


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace(" ", " ")
    s = re.sub(r"[*_`\\]", "", s)          # markdown emphasis and escapes
    return re.sub(r"\s+", " ", s).strip().lower()


def main():
    claims, d2, d1 = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    papers = {}
    for line in open(d2 / "index" / "papers.jsonl", encoding="utf-8"):
        r = json.loads(line)
        papers[r["id"]] = " ".join(filter(None, [r["title"], r["abstract"], r.get("passage")]))
    # full-text passages, split per paper section
    reads = {}
    cur = None
    for line in open(d2 / "index" / "paper-reads.md", encoding="utf-8"):
        m = re.match(r"^## (\S+)\s*$", line)
        if m:
            cur = m.group(1)
            continue
        if cur:
            reads[cur] = reads.get(cur, "") + line
    web = [json.loads(line) for line in open(d2 / "index" / "web-results.jsonl", encoding="utf-8")]

    def text_for(key):
        kind, _, rest = key.partition(":")
        if kind in ("arxiv", "pmcid"):
            if key not in papers and key not in reads:
                return None
            return papers.get(key, "") + " " + reads.get(key, "")
        if kind == "page":
            hits = sorted((d2 / "pages").glob(f"*{rest}*.md"))
            return hits[0].read_text(encoding="utf-8") if len(hits) == 1 else None
        if kind == "loop1":
            hits = sorted(d1.glob(f"*{rest}*"))
            return "\n".join(h.read_text(encoding="utf-8", errors="replace") for h in hits) if hits else None
        if kind == "web":
            return " ".join(f"{w['title']} {w['description']}" for w in web if rest in (w.get("url") or "")) or None
        return None

    total = found = 0
    problems = []
    claim = "?"
    per_claim = {}
    for line in open(claims, encoding="utf-8"):
        h = re.match(r"^## (K\d+)\.", line)
        if h:
            claim = h.group(1)
            per_claim[claim] = {"quotes": 0, "sources": set()}
        m = re.match(r"^- \[([^\]]+)\]\s*(.*)$", line)
        if not m:
            continue
        key, rest = m.group(1), m.group(2)
        quotes = re.findall(r"«(.*?)»", rest)
        if not quotes:
            continue
        text = text_for(key)
        if claim in per_claim:
            per_claim[claim]["sources"].add(key)
        for q in quotes:
            total += 1
            if claim in per_claim:
                per_claim[claim]["quotes"] += 1
            if text is None:
                problems.append(f"{claim} [{key}] SOURCE NOT FOUND for «{q[:70]}»")
            elif norm(q) in norm(text):
                found += 1
            else:
                problems.append(f"{claim} [{key}] WORDS NOT FOUND: «{q[:110]}»")
    print(f"quotes checked: {total}   found word for word: {found}   problems: {len(problems)}")
    for c, v in per_claim.items():
        print(f"  {c}: {v['quotes']:2d} quotes from {len(v['sources']):2d} sources")
    for p in problems:
        print("  ! " + p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
