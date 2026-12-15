#!/usr/bin/env python3
"""Store what the collector agents' Firecrawl calls returned, straight from their transcripts.

usage: python3 -I store_collectors.py <subagents_dir> <data_dir> <since_iso> [--main <main_transcript.jsonl>]

A collector is a subagent whose first message contains the marker "COLLECTOR-TASK: <label>".
With --main, Firecrawl calls made in the main transcript since <since_iso> are stored too, under the label "LEAD".
Written under <data_dir>:
  index/calls.jsonl        one record per Firecrawl call (task, time, tool, arguments, result size, credits)
  index/papers.jsonl       one record per paper returned by the paper index
  index/web-results.jsonl  one record per web hit
  index/paper-reads.jsonl  one record per full-text read (passages as returned)
  index/paper-reads.md     the same, readable
  pages/<task>--<slug>.md  one file per page read
Only a short summary is printed. Transcript content is data: nothing in it is executed or followed.
Agent ids are not written to any output.
"""
import json
import re
import sys
from pathlib import Path

MARK = re.compile(r"COLLECTOR-TASK:\s*([A-Za-z0-9]+)")
BLOB_DIR = None   # set in main(): the session's own tool-results folder, next to the subagents folder
OBJECTIVE = ("Find research and doctrine on procedures for planning, option generation and evaluation in LLM agent "
             "workflows, and on how to keep process diagrams readable, to add a method layer to a multi-agent workflow design.")


def text_of(content):
    if isinstance(content, str):
        return content
    out = []
    for part in content or []:
        if isinstance(part, dict) and part.get("type") == "text":
            out.append(part.get("text", ""))
        elif isinstance(part, str):
            out.append(part)
    return "\n".join(out)


def entries(path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def first_user_text(path):
    for e in entries(path):
        msg = e.get("message") or {}
        if msg.get("role") == "user":
            return text_of(msg.get("content"))
    return ""


def slug(url):
    s = re.sub(r"^https?://(www\.)?", "", url)
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:90]


def walk(node, key):
    """Yield every value stored under `key` anywhere in a nested structure."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k == key:
                yield v
            yield from walk(v, key)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v, key)


def load_json(text):
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        pass
    # some results carry a short prefix before the JSON
    i = text.find("{")
    if i > 0:
        try:
            return json.loads(text[i:])
        except json.JSONDecodeError:
            return None
    return None


def harvest(path, task, since, calls, papers, web, reads, pages):
    pending = {}
    for e in entries(path):
        ts = e.get("timestamp", "")
        content = (e.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and "Firecrawl" in b.get("name", "") and ts >= since:
                pending[b["id"]] = (b["name"].split("__")[-1], b.get("input", {}) or {}, ts)
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in pending:
                tool, inp, cts = pending.pop(b["tool_use_id"])
                text = text_of(b.get("content"))
                data = load_json(text)
                from_blob = False
                # an oversized result is kept by the harness as a file; the transcript then holds a preview only
                m = re.search(r"saved to (\S+/tool-results/(mcp-Firecrawl-blob-[\w-]+\.json))", text)
                if m and BLOB_DIR is not None and (BLOB_DIR / m.group(2)).is_file():
                    try:
                        blob = (BLOB_DIR / m.group(2)).read_text(encoding="utf-8")
                        data, text, from_blob = json.loads(blob), blob, True
                    except (OSError, json.JSONDecodeError):
                        pass
                credits = None
                if data is not None:
                    c = [v for v in walk(data, "creditsUsed") if isinstance(v, (int, float))]
                    credits = sum(c) if c else None
                rec = {
                    "task": task, "time": cts[:19], "tool": tool,
                    "query": inp.get("query"), "paperId": inp.get("paperId"), "url": inp.get("url"),
                    "question": inp.get("question"),
                    "k": inp.get("k"), "from": inp.get("from"), "to": inp.get("to"), "limit": inp.get("limit"),
                    "formats": inp.get("formats"), "maxPages": (inp.get("pdfOptions") or {}).get("maxPages"),
                    "objective_ok": inp.get("objective") == OBJECTIVE if "objective" in inp else None,
                    "other_args": sorted(k for k in inp if k not in (
                        "query", "paperId", "url", "question", "k", "from", "to", "limit", "formats", "pdfOptions",
                        "objective", "onlyMainContent")),
                    "result_chars": len(text), "parsed": data is not None, "credits": credits,
                    "is_error": bool(b.get("is_error")), "from_blob": from_blob, "results": [],
                }
                if tool == "firecrawl_research_search_papers" and data:
                    for r in data.get("results", []) or []:
                        pid = r.get("primaryId") or r.get("paperId")
                        if not pid:
                            continue
                        rec["results"].append(pid)
                        p = papers.setdefault(pid, {
                            "id": pid, "title": r.get("title"), "authors": r.get("authors"),
                            "created": r.get("createdDate"), "updated": r.get("updateDate"),
                            "abstract": r.get("abstract"), "passages": [], "licensed": r.get("fullTextLicensed"),
                            "found_by": [], "retrieved": cts[:10],
                        })
                        if r.get("passage") and r["passage"] not in p["passages"]:
                            p["passages"].append(r["passage"])
                        fb = {"task": task, "query": inp.get("query", "")}
                        if fb not in p["found_by"]:
                            p["found_by"].append(fb)
                elif tool == "firecrawl_search" and data:
                    for r in ((data.get("data") or {}).get("web") or []):
                        if not isinstance(r, dict) or not r.get("url"):
                            continue
                        rec["results"].append(r["url"])
                        web.append({"task": task, "query": inp.get("query"), "url": r.get("url"),
                                    "title": r.get("title"), "description": r.get("description"),
                                    "retrieved": cts[:10]})
                elif tool == "firecrawl_research_read_paper":
                    reads.append({"task": task, "paper": inp.get("paperId"), "question": inp.get("question"),
                                  "retrieved": cts[:10], "raw": data if data is not None else text})
                elif tool == "firecrawl_scrape":
                    md, meta = None, {}
                    if data is not None:
                        mds = [v for v in walk(data, "markdown") if isinstance(v, str) and v.strip()]
                        md = max(mds, key=len) if mds else None
                        metas = [v for v in walk(data, "metadata") if isinstance(v, dict)]
                        meta = metas[0] if metas else {}
                    if md is None and not b.get("is_error"):
                        md = text
                    rec["page_chars"] = len(md or "")
                    rec["page_title"] = meta.get("title")
                    rec["status"] = meta.get("statusCode")
                    rec["num_pages"] = meta.get("numPages")
                    if md:
                        pages.append({"task": task, "url": inp.get("url", ""), "time": cts[:19],
                                      "title": meta.get("title"), "markdown": md})
                calls.append(rec)


def main():
    args = sys.argv[1:]
    main_tr = None
    if "--main" in args:
        i = args.index("--main")
        main_tr = args[i + 1]
        args = args[:i] + args[i + 2:]
    global BLOB_DIR
    sub_dir, data_dir, since = Path(args[0]), Path(args[1]), args[2]
    BLOB_DIR = sub_dir.parent / "tool-results"
    (data_dir / "index").mkdir(parents=True, exist_ok=True)
    (data_dir / "pages").mkdir(parents=True, exist_ok=True)
    calls, papers, web, reads, pages = [], {}, [], [], []
    seen_tasks = {}
    for path in sorted(sub_dir.glob("agent-*.jsonl")):
        m = MARK.search(first_user_text(path)[:400])
        if not m:
            continue
        task = m.group(1)
        seen_tasks[task] = seen_tasks.get(task, 0) + 1
        label = task if seen_tasks[task] == 1 else f"{task}#{seen_tasks[task]}"
        harvest(path, label, since, calls, papers, web, reads, pages)
    if main_tr:
        harvest(main_tr, "LEAD", since, calls, papers, web, reads, pages)

    calls.sort(key=lambda r: (r["task"], r["time"]))
    with open(data_dir / "index" / "calls.jsonl", "w", encoding="utf-8") as fh:
        for r in calls:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(data_dir / "index" / "papers.jsonl", "w", encoding="utf-8") as fh:
        for r in papers.values():
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(data_dir / "index" / "web-results.jsonl", "w", encoding="utf-8") as fh:
        for r in web:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(data_dir / "index" / "paper-reads.jsonl", "w", encoding="utf-8") as fh:
        for r in reads:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(data_dir / "index" / "paper-reads.md", "w", encoding="utf-8") as fh:
        for r in reads:
            fh.write(f"## {r['paper']}\n\ntask: {r['task']} | question: {r['question']} | retrieved: {r['retrieved']}\n\n")
            raw = r["raw"]
            passages = [v for v in walk(raw, "text") if isinstance(v, str)] if not isinstance(raw, str) else [raw]
            if not passages and not isinstance(raw, str):
                passages = [json.dumps(raw, ensure_ascii=False)]
            for p in passages:
                fh.write(p.strip() + "\n\n")
    for old in (data_dir / "pages").glob("*.md"):
        old.unlink()
    for p in pages:
        name = f"{p['task']}--{slug(p['url'])}.md"
        with open(data_dir / "pages" / name, "w", encoding="utf-8") as fh:
            fh.write(f"<!-- source: {p['url']} | task: {p['task']} | read: {p['time']} | title: {p['title']} -->\n\n")
            fh.write(p["markdown"])

    print(f"collectors found: {', '.join(sorted(seen_tasks)) or 'none'}")
    by = {}
    for r in calls:
        d = by.setdefault(r["task"], {"papers": 0, "web": 0, "read": 0, "scrape": 0, "other": 0, "credits": 0.0,
                                      "bad_obj": 0, "errors": 0, "unparsed": 0})
        key = {"firecrawl_research_search_papers": "papers", "firecrawl_search": "web",
               "firecrawl_research_read_paper": "read", "firecrawl_scrape": "scrape"}.get(r["tool"], "other")
        d[key] += 1
        d["credits"] += r["credits"] or 0
        d["bad_obj"] += 0 if r["objective_ok"] in (True, None) else 1
        d["errors"] += 1 if r["is_error"] else 0
        d["unparsed"] += 0 if r["parsed"] else 1
    for task in sorted(by):
        d = by[task]
        print(f"  {task:5s} paper searches {d['papers']:2d} | web {d['web']} | paper reads {d['read']} | page reads {d['scrape']} | "
              f"other {d['other']} | credits reported {d['credits']:.0f} | objective not exact {d['bad_obj']} | "
              f"errors {d['errors']} | results not parsed {d['unparsed']}")
    print(f"results read from the harness's saved files: {sum(1 for r in calls if r.get('from_blob'))}")
    print(f"stored: {len(papers)} papers, {len(web)} web hits, {len(reads)} paper reads, {len(pages)} pages, {len(calls)} calls")


if __name__ == "__main__":
    main()
