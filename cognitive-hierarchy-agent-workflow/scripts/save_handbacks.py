#!/usr/bin/env python3
"""Save subagent hand-back reports found in the session transcript to files.
usage: python3 -I save_handbacks.py <transcript.jsonl> <out_dir> <since_iso_timestamp>
Writes one file per distinct report (deduplicated by text) and prints an index:
timestamp, length, first 120 characters. Agent ids are not written to the files."""
import json, sys, os, re, hashlib

path, out_dir, since = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out_dir, exist_ok=True)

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

seen = {}
with open(path, encoding='utf-8', errors='replace') as f:
    for i, line in enumerate(f, 1):
        if 'Subagent hand-back' not in line and 'task-notification' not in line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        ts = rec.get('timestamp') or ''
        if ts < since:
            continue
        out = []
        texts(rec.get('message', rec), out)
        for s in out:
            if 'Subagent hand-back' not in s and '<task-notification>' not in s:
                continue
            if s.startswith('This session is being continued'):
                continue
            body = re.sub(r'<agent-message from="[^"]*">', '<agent-message>', s)
            body = re.sub(r'(agent[-_ ]?id|task[-_ ]?id)["=:>\s]+[a-z0-9]{8,}', r'\1 (removed)', body, flags=re.I)
            h = hashlib.sha1(body.encode()).hexdigest()[:10]
            if h in seen:
                continue
            seen[h] = (ts, len(body), i)
            name = f'handback-{ts[11:19].replace(":", "")}-{h}.txt'
            with open(os.path.join(out_dir, name), 'w', encoding='utf-8') as g:
                g.write(body)
            first = re.sub(r'\s+', ' ', body)[:60]
            m = re.search(r'never rely on it to authori[sz]e[^\n]*\n+(.*)', body, flags=re.S)
            print(f'{ts}  line {i}  {len(body):6d} chars  {name}')
