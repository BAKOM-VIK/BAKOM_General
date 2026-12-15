#!/usr/bin/env python3
"""Score cold-reader answer sheets against the key. Fixed code: same input, same output.
usage: python3 -I score_readers.py <reader-test.json> <sheets_dir> [--misses]
Sheets are files named reader-<prototype>-<reader>.md with lines "<id>: answer".
Prints: per sheet and per group, points hit / points possible; a table per prototype; and,
with --misses, every missed point with the answer text so that a paraphrase can be spotted."""
import json, sys, os, re

spec = json.load(open(sys.argv[1], encoding='utf-8'))
sheets_dir = sys.argv[2]
show_misses = '--misses' in sys.argv
qs = spec['questions']
ids = [q['id'] for q in qs]
id_re = re.compile(r'^\W*(' + '|'.join(sorted(ids, key=len, reverse=True)) + r')\s*[:.)\-]\s*(.*)$')

def parse(path):
    ans, cur = {}, None
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        m = id_re.match(line.strip().lstrip('*').strip())
        if m:
            cur = m.group(1)
            ans[cur] = m.group(2).strip().strip('*').strip()
        elif cur and line.strip():
            ans[cur] += ' ' + line.strip()
    return ans

def score(q, a):
    """returns (hit, possible, [missed descriptions])"""
    t = q.get('type', 'points')
    low = (a or '').lower().replace('’', "'")
    if t == 'report':
        return 0, 0, []
    if not a:
        n = len(q['points']) if t == 'points' else (14 if t == 'order' else 1)
        return 0, n, ['no answer']
    if t == 'points':
        hit, missed = 0, []
        for alts in q['points']:
            if any(re.search(p, low) for p in alts):
                hit += 1
            else:
                missed.append('missing: ' + ' | '.join(alts))
        return hit, len(q['points']), missed
    if t == 'choice':
        pos = {w: low.find(w) for w in ('person', 'agent', 'code')}
        named = [w for w, p in sorted(pos.items(), key=lambda kv: kv[1]) if p >= 0]
        first = named[0] if named else None
        ok = first == q['expect']
        return (1 if ok else 0), 1, ([] if ok else [f'expected {q["expect"]}, first named: {first}'])
    if t == 'yesno':
        m = re.match(r"\W*(not shown|yes|no)\b", low)
        first = m.group(1) if m else None
        ok = first == q['expect']
        return (1 if ok else 0), 1, ([] if ok else [f'expected {q["expect"]}, got: {first}'])
    if t == 'order':
        steps = q['steps']
        # split the answer into items and match each item to a step name (longest name first)
        items = [s.strip(' .*`') for s in re.split(r',|;|→|->|\n|\d+[.)]', low) if s.strip(' .*`')]
        seq = []
        for it in items:
            for s in sorted(steps, key=len, reverse=True):
                if s in it or (s == 'analyse and verify' and 'analyze and verify' in it):
                    seq.append(s)
                    break
        present = len(set(seq))
        order_ok = seq == steps
        missed = []
        if present < 13:
            missed.append('steps missing: ' + ', '.join(s for s in steps if s not in seq))
        if not order_ok:
            missed.append('order differs from the main flow')
        return present + (1 if order_ok else 0), 14, missed

files = sorted(f for f in os.listdir(sheets_dir) if f.startswith('reader-') and f.endswith('.md'))
groups = [g for g in spec['groups'] if g != 'F']
table, all_missed, lengths, reports = {}, [], {}, {}
for f in files:
    name = f[len('reader-'):-3]
    proto = name.split('-')[0]
    ans = parse(os.path.join(sheets_dir, f))
    per = {g: [0, 0] for g in groups}
    unanswered = [q['id'] for q in qs if q['id'] not in ans]
    words = []
    for q in qs:
        a = ans.get(q['id'], '')
        if q.get('type') == 'report':
            reports.setdefault(name, {})[q['id']] = a
            continue
        h, n, missed = score(q, a)
        per[q['id'][0]][0] += h
        per[q['id'][0]][1] += n
        w = len(a.split())
        words.append(w)
        for m in missed:
            all_missed.append((name, q['id'], m, a))
    table[name] = (proto, per, unanswered)
    lengths[name] = (sum(words), max(words) if words else 0, sum(1 for w in words if w > 45))

print('SCORES (points hit / points possible)')
print(f'{"sheet":<22}' + ''.join(f'{g:>9}' for g in groups) + f'{"total":>10}{"  %":>6}   unanswered')
by_proto = {}
for name, (proto, per, un) in table.items():
    th = sum(v[0] for v in per.values()); tn = sum(v[1] for v in per.values())
    print(f'{name:<22}' + ''.join(f'{per[g][0]:>5}/{per[g][1]:<3}' for g in groups) + f'{th:>6}/{tn:<3}{100*th/tn:>6.1f}   {",".join(un) or "-"}')
    agg = by_proto.setdefault(proto, {g: [0, 0] for g in groups})
    for g in groups:
        agg[g][0] += per[g][0]; agg[g][1] += per[g][1]
print()
print('BY PROTOTYPE (all readers of that prototype together)')
for proto, agg in by_proto.items():
    th = sum(v[0] for v in agg.values()); tn = sum(v[1] for v in agg.values())
    print(f'{proto:<22}' + ''.join(f'{agg[g][0]:>5}/{agg[g][1]:<3}' for g in groups) + f'{th:>6}/{tn:<3}{100*th/tn:>6.1f}')
print()
print('ANSWER LENGTH (scored answers): total words, longest answer, answers over 45 words')
for name, (tot, mx, over) in lengths.items():
    print(f'{name:<22}{tot:>7}{mx:>6}{over:>5}')
print()
print('PLACES NEEDED (reader\'s own count, questions F1 to F3)')
for name, r in reports.items():
    nums = []
    for k in ('F1', 'F2', 'F3'):
        m = re.search(r'\d+', r.get(k, ''))
        nums.append(m.group(0) if m else '?')
    print(f'{name:<22}' + '  '.join(f'{k}={v}' for k, v in zip(('Collect', 'Analyse', 'Execute'), nums)))
if show_misses:
    print()
    print('MISSED POINTS (answer text shown so that a paraphrase can be recognised)')
    for name, qid, m, a in all_missed:
        print(f'- {name} {qid}: {m}\n    answer: {a[:300]}')
    print()
    print('READER REPORTS')
    for name, r in reports.items():
        for k in ('F1', 'F2', 'F3', 'F4', 'F5'):
            print(f'- {name} {k}: {r.get(k, "")[:700]}')
