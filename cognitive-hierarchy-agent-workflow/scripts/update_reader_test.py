# Usage: python3 -I update_reader_test.py <old.json> <new.json>
# Brings the reader test in line with the content as corrected after the second claims review.
import json, sys
old, new = sys.argv[1], sys.argv[2]
d = json.load(open(old, encoding='utf-8'))
qs = d['questions']
by = {q['id']: q for q in qs}

def setq(i, **kw):
    by[i].update(kw)

setq('B2', points=[["word for word", "verbatim"],
                   ["(every|each|all) (later |agent |other |following )?(window|frame|step)"],
                   ["short", "never summari", "not summari"]])
setq('B9', points=[["variet", "varied", "\\bvary", "different (brief|source|model)"],
                   ["apart", "separate", "(do not|don.t|cannot|can.t) see", "independent"]])
setq('C2b', q="What happens once the drift is noticed, and from where?",
     points=[["restart"], ["brief", "last tested"]])
setq('D1', points=[["every agent step", "fresh window"], ["gate"],
                   ["task and loop", "hand back", "question"], ["execute", "restart"]])

c1 = [
 {"id": "C1b", "q": "Case 1: the collector copied the figure wrongly, so it differs from the stored source. Which gate is meant to catch that, and who runs it?",
  "points": [["first gate", "data gate", "processed", "after collect", "above collect", "collect and process", "collect to process", "against (its |the )?(stored )?source"], ["code"]]},
 {"id": "C1c", "q": "Case 2: the collector copied correctly, but the source itself is wrong. Would the gates run by code catch that? Start with yes, no or not shown, then the reason in a few words.",
  "type": "yesno", "expect": "no"},
 {"id": "C1d", "q": "In case 2, what in the design could still catch it?",
  "points": [["second (independent )?(source|finding)", "two or more", "independent (source|finding)", "another source", "other source"],
             ["checker", "verif", "separate agent", "analys", "knowledge"]]},
 {"id": "C1e", "q": "Can a wrong figure still reach the person? Start with yes, no or not shown, then say when.",
  "type": "yesno", "expect": "yes"},
 {"id": "C1f", "q": "What does the design do if a wrong entry is discovered later?",
  "points": [["withdraw"], ["re-?check"]]},
]
extra_b = [
 {"id": "B14", "q": "Plan the search writes tasks and Generate options writes options. Neither passes a gate. Where are they kept?",
  "points": [["raw log"]]},
 {"id": "B15", "q": "After the loop 'ask again', which step starts again, and what is put in its window besides the brief?",
  "points": [["collect"], ["gap"]]},
]
extra_c = [
 {"id": "C3d", "q": "What does the check set contain, and when is it re-run?",
  "points": [["confirmed", "answers"], ["schedule"], ["change"]]},
]
extra_d = [
 {"id": "D6", "q": "The guard at every hand-off (pinned words, typed entries): when does a failure still get through, according to the picture?",
  "points": [["grows long", "too long", "long"], ["poses as", "pose", "imperson", "pretend", "fake"]]},
 {"id": "D7", "q": "The guard for the long run in Execute: when does a failure still get through, and what is the backstop?",
  "points": [["each step passes", "every step passes", "pass(es)? (its|their) test", "whole (run )?(slides|drifts)"], ["assess"]]},
]
out = []
for q in qs:
    i = q['id']
    if i in ('C1b', 'C1c', 'C1d', 'C1e'):
        if i == 'C1b':
            out.extend(c1)
        continue
    out.append(q)
    if i == 'B13': out.extend(extra_b)
    if i == 'C3c': out.extend(extra_c)
    if i == 'D5': out.extend(extra_d)
d['questions'] = out
d['note'] = (d['note'] + " Revised once, after the second claims review corrected the content of the layer (first gate against the stored source, "
             "check set on a schedule, restart from the brief, unchecked work in the raw log, 'still gets through when') and before any reader ran. "
             "The earlier version is kept beside this file.")
json.dump(d, open(new, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
ids = [q['id'] for q in out]
assert len(ids) == len(set(ids)), 'duplicate ids'
pts = 0
for q in out:
    t = q.get('type', 'points')
    if t == 'points': pts += len(q['points'])
    elif t in ('choice', 'yesno'): pts += 1
    elif t == 'order': pts += len(q['steps'])
print('questions', len(out), 'scored points', pts)
