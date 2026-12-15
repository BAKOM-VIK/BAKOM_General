#!/usr/bin/env python3
"""Print the stored text around a phrase, for choosing an exact quote.
usage: python3 -I quote_context.py <loop2_data_dir> <loop1_data_dir> <width> <key>::<phrase> [...]
key = arxiv:<id>, pmcid:<id>, page:<fragment>, loop1:<fragment>, or any:  (search every paper)"""
import json, re, sys
from pathlib import Path
d2, d1, width = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
papers = {}
for line in open(d2 / 'index' / 'papers.jsonl', encoding='utf-8'):
    r = json.loads(line)
    papers[r['id']] = ' '.join(filter(None, [r['title'], r['abstract'], r.get('passage')]))
reads, cur = {}, None
for line in open(d2 / 'index' / 'paper-reads.md', encoding='utf-8'):
    m = re.match(r'^## (\S+)\s*$', line)
    if m:
        cur = m.group(1); continue
    if cur:
        reads[cur] = reads.get(cur, '') + line
def text_for(key):
    kind, _, rest = key.partition(':')
    if kind in ('arxiv', 'pmcid'):
        return papers.get(key, '') + ' ' + reads.get(key, '')
    if kind == 'page':
        hits = sorted((d2 / 'pages').glob(f'*{rest}*.md'))
        return hits[0].read_text(encoding='utf-8') if len(hits) == 1 else ''
    if kind == 'loop1':
        return '\n'.join(h.read_text(encoding='utf-8', errors='replace') for h in sorted(d1.glob(f'*{rest}*')))
    return ''
for arg in sys.argv[4:]:
    key, _, phrase = arg.partition('::')
    targets = [(k, papers[k] + ' ' + reads.get(k, '')) for k in papers] if key == 'any:' else [(key, text_for(key))]
    hit = False
    for k, t in targets:
        t1 = re.sub(r'\s+', ' ', t)
        i = t1.lower().find(phrase.lower())
        if i >= 0:
            hit = True
            print(f'[{k}] …{t1[max(0, i - width):i + len(phrase) + width]}…\n')
    if not hit:
        print(f'[{key}] NOT FOUND: {phrase}\n')
