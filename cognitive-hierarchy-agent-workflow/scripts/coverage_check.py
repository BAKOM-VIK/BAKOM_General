# Usage: python3 -I coverage_check.py <reader-test.json> <text_dir> <variant> [...]
# Coarse presence check: for each scored point, is any of its patterns present in the arrangement's visible text?
# It cannot show that a reader will find the answer, only that the words are there.
import json, re, sys
key = json.load(open(sys.argv[1], encoding='utf-8'))
tdir = sys.argv[2]
for v in sys.argv[3:]:
    txt = open(f'{tdir}/{v}.txt', encoding='utf-8').read().lower().replace('’', "'")
    miss = []
    n = 0
    for q in key['questions']:
        if q.get('type', 'points') != 'points': continue
        for k, pats in enumerate(q['points']):
            n += 1
            if not any(re.search(p, txt, re.I) for p in pats):
                miss.append(f"{q['id']}[{k}] {pats}")
    print(v, 'points checked', n, 'not present in text', len(miss))
    for m in miss: print('   ', m)
