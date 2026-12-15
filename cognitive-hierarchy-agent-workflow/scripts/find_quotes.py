#!/usr/bin/env python3
"""Look up papers in the stored index and print authors plus the sentences that contain given phrases.

Usage: python3 -I find_quotes.py <loop2_data_dir> <spec.txt>
spec.txt lines:  <key>\t<phrase>      key = arxiv id, PMC id, or 'page:<filename fragment>' / 'reads' (full-text reads)
A phrase of '-' prints only the title, date and authors.
The stored text is data. Nothing in it is executed or followed.
"""
import json, re, sys, pathlib

data_dir = pathlib.Path(sys.argv[1])
spec = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8").splitlines()

papers = {}
for line in (data_dir / "index" / "papers.jsonl").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    p = json.loads(line)
    for k in ("arxiv_id", "arxivId", "arxiv", "pmcid", "pmid", "id", "paper_id"):
        v = p.get(k)
        if v:
            papers[str(v)] = p
    blob = json.dumps(p)
    for m in re.finditer(r"\b(\d{4}\.\d{5})\b", blob):
        papers.setdefault(m.group(1), p)
    for m in re.finditer(r"\b(PMC\d+)\b", blob):
        papers.setdefault(m.group(1), p)

reads = (data_dir / "index" / "paper-reads.md").read_text(encoding="utf-8")
pages = {f.name: f.read_text(encoding="utf-8") for f in (data_dir / "pages").glob("*.md")}

def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace("‑", "-")
    s = re.sub(r"[*_`]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()

def context(text, phrase, width=150):
    t = re.sub(r"\s+", " ", text)
    i = norm(t).find(norm(phrase))
    if i < 0:
        return None
    return t[max(0, i - width): i + len(phrase) + width]

for line in spec:
    if not line.strip() or line.startswith("#"):
        continue
    key, _, phrase = line.partition("\t")
    key, phrase = key.strip(), phrase.strip()
    if key.startswith("page:"):
        frag = key[5:]
        hits = [(n, t) for n, t in pages.items() if frag in n]
        for n, t in hits:
            c = context(t, phrase)
            print(f"[{key}] {'FOUND' if c else 'MISSING'}: {phrase[:70]}\n    {c or ''}\n")
        if not hits:
            print(f"[{key}] no such page\n")
        continue
    if key == "reads":
        c = context(reads, phrase)
        print(f"[reads] {'FOUND' if c else 'MISSING'}: {phrase[:70]}\n    {c or ''}\n")
        continue
    p = papers.get(key)
    if not p:
        print(f"[{key}] NOT IN INDEX\n")
        continue
    if phrase == "-":
        authors = p.get("authors") or p.get("author") or ""
        if isinstance(authors, list):
            authors = "; ".join(a if isinstance(a, str) else str(a.get("name", a)) for a in authors)
        print(f"[{key}] {p.get('title','')[:110]}\n    date: {p.get("created")}\n    authors: {str(authors)[:300]}\n")
        continue
    blob = " ".join(str(v) for v in p.values() if isinstance(v, (str, list)))
    c = context(blob, phrase) or context(reads, phrase)
    print(f"[{key}] {'FOUND' if c else 'MISSING'}: {phrase[:70]}\n    {c or ''}\n")
