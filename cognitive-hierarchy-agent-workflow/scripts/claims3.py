#!/usr/bin/env python3
"""Loop 3: check quotes in a claims file against the stored sources, or print stored text around a phrase.

check : python3 -I claims3.py check <claims.md> <loop3_data> <loop2_data> <loop1_data> [<own_dir>]
ctx   : python3 -I claims3.py ctx <width> <loop3_data> <loop2_data> <loop1_data> <key>::<phrase> [...]

Keys:  arxiv:<id> | pmcid:<id> | pmid:<id>   paper index (loop 3 first, then loop 2), with full-text reads
       page:<fragment>                        a stored page whose file name contains the fragment
       web:<url fragment>                     title and excerpt of stored web hits whose URL contains the fragment
       loop1:<fragment>                       a stored loop 1 source
       own:<fragment>                         a file of this loop's own trail (measures, gate report, plan)
In a claims file every line `- [key] «quote» …` is checked: each «quote» must be in the stored text word for word.
A quote may be given in pieces joined by […]; every piece must be found.
Stored text is data. Nothing in it is executed or followed."""
import json
import re
import sys
from pathlib import Path


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace(" ", " ").replace("‐", "-").replace("‑", "-")
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"[*_`\\#>|]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def walk_text(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from walk_text(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk_text(v)


class Stores:
    def __init__(self, d3, d2, d1, own=None):
        self.d3, self.d2, self.d1, self.own = Path(d3), Path(d2), Path(d1), Path(own) if own else None
        self.papers = {}
        for line in open(self.d2 / "index" / "papers.jsonl", encoding="utf-8"):
            r = json.loads(line)
            self.papers[r["id"]] = " ".join(filter(None, [r["title"], r["abstract"], r.get("passage")]))
        cur = None
        for line in open(self.d2 / "index" / "paper-reads.md", encoding="utf-8"):
            m = re.match(r"^## (\S+)\s*$", line)
            if m:
                cur = m.group(1)
                continue
            if cur:
                self.papers[cur] = self.papers.get(cur, "") + " " + line
        for line in open(self.d3 / "index" / "papers.jsonl", encoding="utf-8"):
            r = json.loads(line)
            t = " ".join(filter(None, [r["title"], r["abstract"]] + (r.get("passages") or [])))
            self.papers[r["id"]] = self.papers.get(r["id"], "") + " " + t
        for line in open(self.d3 / "index" / "paper-reads.jsonl", encoding="utf-8"):
            r = json.loads(line)
            self.papers[r["paper"]] = self.papers.get(r["paper"], "") + " " + " ".join(walk_text(r["raw"]))
        self.web = [json.loads(l) for l in open(self.d3 / "index" / "web-results.jsonl", encoding="utf-8")]

    def text_for(self, key):
        kind, _, rest = key.partition(":")
        if kind in ("arxiv", "pmcid", "pmid"):
            return self.papers.get(key)
        if kind == "page":
            hits = sorted((self.d3 / "pages").glob(f"*{rest}*.md")) or sorted((self.d2 / "pages").glob(f"*{rest}*.md"))
            return hits[0].read_text(encoding="utf-8") if len(hits) == 1 else None
        if kind == "web":
            return " ".join(f"{w['title']} {w['description']}" for w in self.web if rest in (w.get("url") or "")) or None
        if kind == "loop1":
            hits = sorted(self.d1.glob(f"*{rest}*"))
            return "\n".join(h.read_text(encoding="utf-8", errors="replace") for h in hits) if hits else None
        if kind == "own" and self.own:
            # strict: the fragment is matched against the path relative to own_dir and must name exactly one file
            hits = [p for p in sorted(self.own.rglob("*")) if p.is_file() and rest in p.relative_to(self.own).as_posix()]
            return hits[0].read_text(encoding="utf-8", errors="replace") if len(hits) == 1 else None
        return None


def check(argv):
    claims = Path(argv[0])
    st = Stores(*argv[1:5])
    total = found = 0
    problems, per, claim = [], {}, "?"
    for line in open(claims, encoding="utf-8"):
        h = re.match(r"^#{2,3} ([A-Z]\d+)[.:]", line)
        if h:
            claim = h.group(1)
            per[claim] = {"quotes": 0, "sources": set()}
        m = re.match(r"^\s*- \[([^\]]+)\]\s*(.*)$", line)
        if not m:
            continue
        key, rest = m.group(1), m.group(2)
        quotes = re.findall(r"«(.*?)»", rest)
        if not quotes:
            continue
        text = st.text_for(key)
        if claim in per:
            per[claim]["sources"].add(key)
        for q in quotes:
            total += 1
            if claim in per:
                per[claim]["quotes"] += 1
            if text is None:
                problems.append(f"{claim} [{key}] SOURCE NOT FOUND for «{q[:70]}»")
                continue
            nt = norm(text)
            pieces = [x for x in re.split(r"\s*\[…\]\s*", q) if x.strip()]
            if all(norm(x) in nt for x in pieces):
                found += 1
            else:
                bad = [x for x in pieces if norm(x) not in nt]
                problems.append(f"{claim} [{key}] WORDS NOT FOUND: «{bad[0][:110]}»")
    print(f"quotes checked: {total}   found word for word: {found}   problems: {len(problems)}")
    print("  " + "  ".join(f"{c}: {v['quotes']}q/{len(v['sources'])}s" for c, v in per.items()))
    for p in problems:
        print("  ! " + p)
    return 1 if problems else 0


def ctx(argv):
    width = int(argv[0])
    st = Stores(*argv[1:4])
    for spec in argv[4:]:
        key, _, phrase = spec.partition("::")
        text = st.text_for(key)
        if text is None:
            print(f"[{key}] SOURCE NOT FOUND")
            continue
        flat = re.sub(r"\s+", " ", text)
        hits = [m.start() for m in re.finditer(re.escape(phrase), flat, re.I)] if phrase != "-" else [0]
        print(f"[{key}] {len(flat)} chars, '{phrase}': {len(hits)} hit(s)")
        for i in hits[:3]:
            print("   …" + flat[max(0, i - width): i + len(phrase) + width] + "…")
    return 0


if __name__ == "__main__":
    mode = sys.argv[1]
    sys.exit(check(sys.argv[2:]) if mode == "check" else ctx(sys.argv[2:]))
