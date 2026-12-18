#!/usr/bin/env python3
"""Build the question file for the final cold-reader check from the prototype test.
usage: python3 -I make_final_test.py <reader-test.json> <out.json>
Keeps the 63 questions unchanged, adds group G (record tracks) before the report group, and one more report question."""
import json, sys
src, out = sys.argv[1:3]
d = json.load(open(src, encoding='utf-8'))
P4 = ["\\b4\\b", "process\\b(?! results)"]
P9 = ["\\b9\\b", "process results"]
G = [
 {"id": "G1", "q": "The record under the grid keeps three stores. Name them.",
  "points": [["pinned brief", "pinned"], ["checked entr"], ["raw log"]]},
 {"id": "G2", "q": "Record: which numbered steps write to the pinned brief, and who writes it?",
  "points": [["\\b1\\b", "set direction"], ["\\b6\\b", "frame the problem"], ["\\b11\\b", "decide"], ["person"]]},
 {"id": "G3", "q": "Record: which numbered steps write to the checked entries, and which gate does each write pass?",
  "points": [P4, P9, ["\\b5\\b", "analyse", "analyze"], ["\\b10\\b", "evaluate"], ["information gate"], ["knowledge gate"]]},
 {"id": "G4", "q": "Record: which numbered steps write to the raw log?",
  "points": [["\\b2\\b", "plan"], ["\\b3\\b", "collect"], ["\\b7\\b", "generate"], ["\\b8\\b", "build"], ["\\b12\\b", "execute"], ["\\b13\\b", "assess"]]},
 {"id": "G5", "q": "Record: which steps read the raw log through a gate, which gate is it, and who runs it?",
  "points": [P4, P9, ["data gate"], ["code"]]},
 {"id": "G6", "q": "Follow the line labelled 'results return as new data'. In which store does it end?",
  "points": [["raw log"]]},
 {"id": "G7", "q": "Record: what carries over to the next run?",
  "points": [["three stores", "stores", "pinned brief.*checked entr.*raw log", "the record"]]},
 {"id": "G8a", "q": "Record, loop-backs: 'ask again' runs from which step number back to which step number?",
  "points": [["\\b5\\b", "analyse", "analyze"], ["\\b3\\b", "collect"]]},
 {"id": "G8b", "q": "Record, loop-backs: 'test again' runs from which step number back to which step number?",
  "points": [["\\b10\\b", "evaluate"], ["\\b8\\b", "build"]]},
 {"id": "G8c", "q": "Record, loop-backs: two of them end at the same step. Which step is it, from which two steps do they come, and what is each one's label?",
  "points": [["\\b6\\b", "frame the problem"], ["\\b11\\b", "decide"], ["\\b13\\b", "assess"], ["no option fits"], ["frame broken"]]},
 {"id": "G9", "q": "Which steps have no window, and how are their numbers drawn?",
  "points": [P4, P9, ["dashed", "dotted", "broken (out)?line"]]},
 {"id": "G10", "q": "Record: does step 4 (Process) read the pinned brief? Start with yes, no or not shown.", "type": "yesno", "expect": "no"},
 {"id": "G11", "q": "Record: does step 10 (Evaluate) read the raw log? Start with yes, no or not shown.", "type": "yesno", "expect": "no"},
 {"id": "G12", "q": "Record: does step 5 (Analyse and verify) read the raw log? Start with yes, no or not shown.", "type": "yesno", "expect": "yes"},
 {"id": "G13", "q": "Record: what does a ring around a triangle mean, and what does the ring's colour show?",
  "points": [["gate"], ["who runs", "who checks", "runs it", "runs the (gate|check)", "person, (an? )?agents? or code", "owner"]]},
 {"id": "G14", "q": "The pinned-brief line gets thicker twice. After which steps, and what does the picture say that shows?",
  "points": [["\\b6\\b", "frame the problem"], ["\\b11\\b", "decide"], ["gains? a part", "grows", "added", "adds", "more (is )?pinned", "longer", "new part"]]},
 {"id": "G15", "q": "What does a doubled step number mean?",
  "points": [["several agents", "many agents", "multiple agents", "more than one agent", "parallel"], ["own window", "separate window"]]},
]
F6 = {"id": "F6", "q": "Anything in the record under the grid (the three lanes, triangles, rings, loop-backs) that was hard to read or unclear? Up to 80 words, or 'none'.", "type": "report"}
qs = d['questions']
main = [q for q in qs if q['id'][0] != 'F']
rep = [q for q in qs if q['id'][0] == 'F']
assert len(main) + len(rep) == 63
groups = {}
for k, v in d['groups'].items():
    if k == 'F':
        groups['G'] = 'Record tracks: stores, reads, writes, gates and loop-backs (new in the blend)'
    groups[k] = v
new = {
 "note": "Questions and answer key for the final cold-reader check of the blended picture. The 63 questions of the prototype test are unchanged, with the key as widened after that run. Group G (17 questions on the record tracks) and report question F6 were written after the blend was built and before any reader saw it. Scoring types as before.",
 "groups": groups,
 "questions": main + G + rep + [F6],
}
json.dump(new, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('questions', len(new['questions']), 'groups', list(groups))
