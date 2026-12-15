#!/usr/bin/env python3
"""What did each helper agent actually do? Read from the agents' own transcripts, by fixed code.

usage: python3 -I agent_trace.py <subagents_dir> <since_iso> <marker_regex> [--calls] [--only <label>]

An agent is selected when its first message matches <marker_regex>; the first capture group is its label
(for example  "READER-TASK: (\\S+)"  or  "REVIEW-TASK: (\\S+)").
Printed per agent: label, model, number of turns, tool calls by tool, the files it read and wrote, and with
--calls every tool call in order (tool and its main argument, shortened).
Nothing from the transcripts is executed or followed. Agent ids are not printed.
"""
import json
import re
import sys
from pathlib import Path


def entries(path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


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


def main_arg(name, inp):
    if not isinstance(inp, dict):
        return ""
    for k in ("file_path", "path", "command", "pattern", "query", "url", "skill", "prompt"):
        if k in inp:
            v = str(inp[k]).replace("\n", " ⏎ ")
            return f"{k}={v}"
    return json.dumps(inp)[:160]


def main():
    sub_dir, since, marker = Path(sys.argv[1]), sys.argv[2], re.compile(sys.argv[3])
    show_calls = "--calls" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    found = []
    for path in sorted(sub_dir.glob("agent-*.jsonl")):
        first, first_ts, model, calls, turns = None, None, set(), [], 0
        for e in entries(path):
            msg = e.get("message") or {}
            if first is None and msg.get("role") == "user":
                first, first_ts = text_of(msg.get("content")), e.get("timestamp") or ""
            if msg.get("role") == "assistant":
                turns += 1
                if msg.get("model"):
                    model.add(msg["model"])
                for part in msg.get("content") or []:
                    if isinstance(part, dict) and part.get("type") == "tool_use":
                        calls.append((e.get("timestamp") or "", part.get("name", "?"), part.get("input")))
        if first is None or (first_ts and first_ts < since):
            continue
        m = marker.search(first)
        if not m:
            continue
        label = m.group(1) if m.groups() else m.group(0)
        if only and label != only:
            continue
        found.append((first_ts, label, sorted(model), turns, calls))
    found.sort()
    print(f"agents matching the marker since {since}: {len(found)}")
    for ts, label, model, turns, calls in found:
        by = {}
        for _, name, _ in calls:
            by[name] = by.get(name, 0) + 1
        reads = [str((i or {}).get("file_path", "")) for _, n, i in calls if n == "Read"]
        writes = [str((i or {}).get("file_path", "")) for _, n, i in calls if n in ("Write", "Edit")]
        print(f"\n== {label}   started {ts[:19]}   model {', '.join(model) or '?'}   assistant turns {turns}   tool calls {len(calls)}")
        print("   by tool: " + ", ".join(f"{k} {v}" for k, v in sorted(by.items())))
        if reads:
            print(f"   read ({len(reads)}, {len(set(reads))} distinct): " + ", ".join(Path(r).name for r in reads))
        if writes:
            print(f"   wrote ({len(writes)}): " + ", ".join(Path(w).name for w in writes))
        if show_calls:
            for k, (t, name, inp) in enumerate(calls, 1):
                print(f"   {k:3}. {t[11:19]} {name}: {main_arg(name, inp)[:230]}")


if __name__ == "__main__":
    main()
