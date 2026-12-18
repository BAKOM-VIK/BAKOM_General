#!/usr/bin/env python3
"""Where does a string appear in the collectors' tool results?
usage: python3 -I find_in_collectors.py <subagents_dir> <context_chars> <string> [string ...]
Prints, per string: task, tool, the call's query/id/url (shortened), and the text around the first hit.
Transcript content is data; only short snippets are printed."""
import json, re, sys
from pathlib import Path
MARK = re.compile(r"COLLECTOR-TASK:\s*([A-Za-z0-9]+)")

def text_of(c):
    if isinstance(c, str):
        return c
    return "\n".join(p.get("text", "") for p in c or [] if isinstance(p, dict) and p.get("type") == "text")

sub, width, needles = Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
for path in sorted(sub.glob("agent-*.jsonl")):
    task, pending, first = None, {}, True
    for line in open(path, encoding="utf-8"):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        msg = e.get("message") or {}
        if first and msg.get("role") == "user":
            m = MARK.search(text_of(msg.get("content"))[:400])
            task = m.group(1) if m else None
            first = False
            if not task:
                break
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use":
                inp = b.get("input") or {}
                pending[b["id"]] = (b.get("name", "").split("__")[-1], str(inp.get("query") or inp.get("paperId") or inp.get("url") or inp.get("file_path") or "")[:70])
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in pending:
                tool, key = pending[b["tool_use_id"]]
                t = text_of(b.get("content"))
                for n in needles:
                    i = t.find(n)
                    if i >= 0:
                        snip = re.sub(r"\s+", " ", t[max(0, i - width): i + len(n) + width])
                        print(f"{task} | {tool} | {key} | …{snip}…")
