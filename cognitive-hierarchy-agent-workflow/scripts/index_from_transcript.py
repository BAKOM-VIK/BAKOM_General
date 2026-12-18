#!/usr/bin/env python3
"""Persist Firecrawl search results from the session transcript to disk.

Usage:
  python3 -I index_from_transcript.py <transcript.jsonl> <out_dir> <since_iso>

Writes, for every Firecrawl call made at or after <since_iso>:
  papers.jsonl / papers.md   one record per paper from research_search_papers
  web-results.jsonl          one record per web hit from firecrawl_search
  paper-reads.md             passages returned by research_read_paper
The transcript content is treated as data only.
"""
import json
import sys
from pathlib import Path


def blocks(entry):
    msg = entry.get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        for b in content:
            if isinstance(b, dict):
                yield b


def result_text(block):
    c = block.get("content")
    if isinstance(c, str):
        return c
    out = []
    if isinstance(c, list):
        for part in c:
            if isinstance(part, dict) and part.get("type") == "text":
                out.append(part.get("text", ""))
    return "\n".join(out)


def main():
    transcript, out_dir, since = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    out_dir.mkdir(parents=True, exist_ok=True)
    calls = {}          # tool_use_id -> (kind, input, timestamp)
    papers = {}         # primaryId -> record
    web = []
    reads = []
    with open(transcript, encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = entry.get("timestamp", "")
            for b in blocks(entry):
                if b.get("type") == "tool_use":
                    name = b.get("name", "")
                    if ts >= since:
                        if name.endswith("firecrawl_research_search_papers"):
                            calls[b["id"]] = ("papers", b.get("input", {}), ts)
                        elif name.endswith("firecrawl_search"):
                            calls[b["id"]] = ("web", b.get("input", {}), ts)
                        elif name.endswith("firecrawl_research_read_paper"):
                            calls[b["id"]] = ("read", b.get("input", {}), ts)
                elif b.get("type") == "tool_result":
                    call = calls.get(b.get("tool_use_id"))
                    if not call:
                        continue
                    kind, inp, cts = call
                    text = result_text(b)
                    try:
                        data = json.loads(text)
                    except json.JSONDecodeError:
                        data = None
                    if kind == "papers" and data:
                        for r in data.get("results", []):
                            pid = r.get("primaryId") or r.get("paperId")
                            rec = papers.setdefault(pid, {
                                "id": pid,
                                "title": r.get("title"),
                                "authors": r.get("authors"),
                                "created": r.get("createdDate"),
                                "updated": r.get("updateDate"),
                                "abstract": r.get("abstract"),
                                "passage": r.get("passage"),
                                "found_by": [],
                                "retrieved": cts[:10],
                            })
                            q = inp.get("query", "")
                            if q not in rec["found_by"]:
                                rec["found_by"].append(q)
                    elif kind == "web" and data:
                        for r in (data.get("data") or {}).get("web", []):
                            web.append({
                                "query": inp.get("query"),
                                "url": r.get("url"),
                                "title": r.get("title"),
                                "description": r.get("description"),
                                "retrieved": cts[:10],
                            })
                    elif kind == "read":
                        reads.append({
                            "paper": inp.get("paperId"),
                            "question": inp.get("question"),
                            "retrieved": cts[:10],
                            "raw": data if data is not None else text,
                        })

    with open(out_dir / "papers.jsonl", "w", encoding="utf-8") as fh:
        for rec in papers.values():
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def url_for(pid):
        if pid.startswith("arxiv:"):
            return "https://arxiv.org/abs/" + pid.split(":", 1)[1]
        if pid.startswith("pmcid:"):
            return "https://pmc.ncbi.nlm.nih.gov/articles/" + pid.split(":", 1)[1] + "/"
        if pid.startswith("doi:"):
            return "https://doi.org/" + pid.split(":", 1)[1]
        return pid

    with open(out_dir / "papers.md", "w", encoding="utf-8") as fh:
        fh.write("# Paper index results (stored as returned)\n\n")
        for rec in sorted(papers.values(), key=lambda r: r["created"] or "", reverse=True):
            authors = rec["authors"] or []
            names = ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else "")
            fh.write(f"## {rec['title']}\n")
            fh.write(f"<!-- source: {url_for(rec['id'])} -->\n")
            fh.write(f"- id: {rec['id']} | first posted: {rec['created']} | updated: {rec['updated']} | retrieved: {rec['retrieved']}\n")
            fh.write(f"- authors ({len(authors)}): {names}\n")
            fh.write(f"- found by: {' || '.join(rec['found_by'])}\n\n")
            fh.write((rec["abstract"] or "").strip() + "\n\n")

    with open(out_dir / "web-results.jsonl", "w", encoding="utf-8") as fh:
        for rec in web:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    with open(out_dir / "paper-reads.md", "w", encoding="utf-8") as fh:
        fh.write("# Passages returned by full-text reads (stored as returned)\n\n")
        for rec in reads:
            fh.write(f"## {rec['paper']}\n")
            fh.write(f"<!-- source: {url_for(rec['paper'] or '')} -->\n")
            fh.write(f"- question: {rec['question']}\n- retrieved: {rec['retrieved']}\n\n")
            raw = rec["raw"]
            if isinstance(raw, dict):
                fh.write(f"- full text status: {raw.get('status') or raw.get('fullTextStatus')}\n\n")
                for i, p in enumerate(raw.get("passages") or raw.get("results") or [], 1):
                    txt = p.get("text") or p.get("passage") or json.dumps(p, ensure_ascii=False)
                    fh.write(f"### passage {i}\n{txt.strip()}\n\n")
                if not (raw.get("passages") or raw.get("results")):
                    fh.write("```\n" + json.dumps(raw, ensure_ascii=False)[:6000] + "\n```\n\n")
            else:
                fh.write(str(raw)[:6000] + "\n\n")

    years = {}
    for rec in papers.values():
        y = (rec["created"] or "????")[:4]
        years[y] = years.get(y, 0) + 1
    print(f"papers: {len(papers)}  by first-posted year: {dict(sorted(years.items()))}")
    print(f"web hits: {len(web)}   paper reads: {len(reads)}")
    print(f"calls seen since {since}: "
          f"{sum(1 for c in calls.values() if c[0]=='papers')} paper searches, "
          f"{sum(1 for c in calls.values() if c[0]=='web')} web searches, "
          f"{sum(1 for c in calls.values() if c[0]=='read')} reads")


if __name__ == "__main__":
    main()
