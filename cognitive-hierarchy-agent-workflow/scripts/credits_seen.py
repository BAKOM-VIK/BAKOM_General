#!/usr/bin/env python3
"""List what Firecrawl tool results in a transcript say about credits and page counts.
usage: python3 -I credits_seen.py <transcript.jsonl> [more.jsonl ...]
Prints one line per Firecrawl call: time, tool, target (url or query, shortened), and every
'credits'/'numPages'-like field found in the result. Transcript content is treated as data."""
import json, re, sys

KEYS = re.compile(r'"(creditsUsed|credits_used|creditsCost|credits|numPages|totalPages|pages)"\s*:\s*([0-9.]+)')

def text_of(block):
    c = block.get("content")
    if isinstance(c, str):
        return c
    return "\n".join(p.get("text", "") for p in c or [] if isinstance(p, dict) and p.get("type") == "text")

for path in sys.argv[1:]:
    calls = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            content = (e.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for b in content:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use" and "Firecrawl" in b.get("name", ""):
                    inp = b.get("input", {})
                    target = inp.get("url") or inp.get("query") or inp.get("paperId") or inp.get("jobId") or ""
                    calls[b["id"]] = (e.get("timestamp", "")[:19], b["name"].split("__")[-1], str(target)[:70])
                elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
                    ts, tool, target = calls[b["tool_use_id"]]
                    found = sorted(set(f"{k}={v}" for k, v in KEYS.findall(text_of(b))))
                    print(ts, tool.ljust(34), target.ljust(70), " ".join(found)[:120])
