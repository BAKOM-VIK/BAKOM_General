# Try-out on known cases: what the instrument can and cannot tell apart

Run on 14 December 2026, 18:07 to 18:08 UTC, before any prototype was shown to a reader. Nine sessions: two readers (opus, sonnet) each on the first picture, the second picture and the worse copy of the first; one reader (sonnet) on the copy with content removed; two sessions (opus, sonnet) with the questions and no picture. Checked from the traces by scripts/floor_check.py test-post: 5 of 5 parts pass (all nine ran, on the planned models, each opened only its own room, each wrote its first-view answers before opening the second task or any band).

## Results against the five known cases

| Known case | Expected | Found | Told apart? | What the plan's rule says |
|---|---|---|---|---|
| Second picture against the first on S1 (first view) | lower | 10.0 and 10.0. All four readers hit 38 of 38 points, also on the second picture reduced to 677 by 1000 px | No | S1 is dropped. The total is out of 60. |
| Worse copy against the first on S3 (arrangement, by code) | lower | 10 and 10: the code finds no crossing in either | No | Reported as a limit of S3: it counts crossings, repeats and places, and does not see alignment, jogs or detours. |
| Worse copy against the first on S4 (first impression) | lower | open until the evaluators have run | | |
| Copy with content removed against the first on group K | lower by 2 points or more | 7 of 18 and 7 of 18 (same reader model) | No | The K questions do not reach what was removed. Reported; M2 kept. |
| No picture, on groups M and K | under 25% | M: 18% and 11%. K: 33% and 39% | M yes, K no | The 45 points that either session earned are removed from every sheet. |

## Points left after removal

| Group | Points a reader | Left | Rule |
|---|---|---|---|
| V (first view, fed S1) | 38 | 17 | Fewer than half. Not rewritten: S1 is dropped, and V fed nothing else. Kept as a recorded group. This departs from the letter of the plan. |
| W (purple layer at first view, recorded) | 4 | 3 | |
| M (method answers, M1) | 28 | 23 | Kept. Lost: the name "test plan", the word "code" for step 8, and "gate or fan-out" for steps 2, 7 and 10. |
| K (keep-list, M2) | 18 | 11 | Kept. Lost: what the diamonds stand for, Discover and Define, two of the three points of judgment, who runs the lowest gate. |
| L (loops and so on, recorded) | 10 | 5 | Exactly half; kept. |
| N (scope and source, recorded) | 9 | 3 | Fewer than half. Rewritten before any prototype was read: N1 retired (the M questions name the steps), N2 now asks which steps are outside the layer. Two more no-picture sessions answer the new file; only their group N counts. |

## What this means for the comparison

- The first-view question test does not measure what it was meant to. Language-model readers list all thirteen steps in order from a picture in which 12 px type appears at 4.5 px. Their own reports do differ (for the second picture both name the card text, the record lanes, the legend and the lower panels as too small to read), but the questions did not ask for those.
- Two of the three remaining scores come from code and see size, repeats and places. Whether anything in the instrument sees arrangement now rests on S4.
- The must-pass marks stay: M1 on 23 points a reader, M2 on 11.

## Scoring code

scripts/score3.py was extended after the try-out for the second pair of no-picture sessions and for the retired question. The version that scored the try-out is scripts/score3.v1-tryout.py. No key of an unchanged question was touched.
