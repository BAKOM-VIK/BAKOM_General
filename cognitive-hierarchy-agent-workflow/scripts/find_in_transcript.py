#!/usr/bin/env python3
"""Find messages in the session transcript that contain a phrase and print them.
usage: python3 -I find_in_transcript.py <transcript.jsonl> <phrase> [max_chars] [role_filter]
Prints: line number, type, timestamp, and the text blocks that contain the phrase."""
import json, sys

path, phrase = sys.argv[1], sys.argv[2]
max_chars = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
role = sys.argv[4] if len(sys.argv) > 4 else None

def texts(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, list):
        for n in node:
            texts(n, out)
    elif isinstance(node, dict):
        for k, v in node.items():
            if k in ('text', 'content', 'result', 'message'):
                texts(v, out)

with open(path, encoding='utf-8', errors='replace') as f:
    for i, line in enumerate(f, 1):
        if phrase not in line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        t = rec.get('type')
        if role and t != role:
            continue
        out = []
        texts(rec.get('message', rec), out)
        hits = [s for s in out if phrase in s]
        if not hits:
            continue
        print(f'=== line {i} type={t} ts={rec.get("timestamp")} blocks={len(hits)}')
        for s in hits:
            print(s[:max_chars])
            print('--- (block length %d)' % len(s))
