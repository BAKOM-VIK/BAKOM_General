# Test record (step 8 to 10 of loop 3)

Written after the run, from the traces and the scripts' output. Numbers by code; nothing here rests on an agent's own account.

## What ran (scripts/floor_check.py, from the session traces)

| Phase | Sessions | Check from the traces |
|---|---|---|
| Try-out on known cases | 9 readers (loop 1, loop 2, worse copy, copy with content removed, no picture; sonnet and opus) | 5 of 5 parts pass |
| Prototype readers | 6 readers (G1, G2, G3 on sonnet and opus) and 2 no-picture sessions on the rewritten group N | 5 of 5 parts pass |
| First impression | 12 sessions (6 pictures under code names, one picture a session, sonnet and opus) | 6 of 7 parts pass; the part that fails is my own stricter one: the criteria version in force (C-3, 18:04) is younger than the first option (17:14) |
| Blind judge of missed points | 1 session (sonnet), saw 37 answers with the fact asked for and no picture names | opened the list, wrote the verdicts, nothing else |

Order kept: plan checked before the try-out; try-out read before any reader saw a prototype; prototypes frozen (sha256 88ef7d45…) before the try-out; readers before evaluators' scores were read; judge before totals.

## Try-out: could the instrument fail where it should?

| Known case | Expected | Result |
|---|---|---|
| Loop 2 against loop 1, first view (S1) | lower | Not told apart. Every reader earned every point, also on loop 2 at 677 x 1000 px. S1 dropped by the frame's rule; total out of 60. |
| Worse copy of loop 1, arrangement (S3) | lower | Not told apart. S3 counts repeats, places and crossings; it does not see alignment or detours. |
| Worse copy of loop 1, first impression (S4) | at least 1.0 lower | Told apart: 5.75 against 7.00. |
| Loop 2 against loop 1, first impression (S4) | at least 1.0 lower | Told apart: 4.50 against 7.00. S4 stays in force. |
| Copy with content removed, keep-list (group K) | at least 2 points lower | Not told apart (same reader: 4 of 11 on both after removal). Reported; M2 kept. |
| No picture, every group | under 25% on M and K | M 18% and 11%: passes. K 33% and 39%: does not. 40 guessable points removed from every sheet. |

So of four scores, one was dropped (S1), one has a stated blind spot (S3) and two behaved as planned (S2 is a word count; S4).

## Results for the prototypes

Must pass, both readers together, after removal of guessable points:

| | M1 method answers | M2 keep-list |
|---|---|---|
| G1 on the cards | 100% (46 of 46) | 100% (22 of 22) |
| G2 map and table | 100% (46 of 46) | 100% (22 of 22) |
| G3 one lane | 100% (46 of 46) | 100% (22 of 22) |
| loop 2 (baseline) | no layer | 100% |
| loop 1 | no layer | 22.7% |

Scored (S1 dropped; 2 x S2 + 2 x S3 + 2 x S4, at most 60):

| | words | height px | S2 size | S3 arrangement | S4 first impression | total |
|---|---|---|---|---|---|---|
| G1 | 521 | 1,520 | 10.00 | 9.00 | 6.75 | 51.50 |
| G2 | 510 | 1,572 | 10.00 | 8.50 | 6.75 | 50.50 |
| G3 | 772 | 1,698 | 8.74 | 8.50 | 5.75 | 45.98 |
| loop 2 (baseline) | 1,960 | 2,651 | 0.00 | 7.00 | 4.50 | 23.00 |
| loop 1 (no layer) | 601 | 1,506 | 10.00 | 10.00 | 7.00 | 54.00 |

The same totals under the other readings of S3 set in the plan:

| Reading of S3 | G1 | G2 | G3 | order |
|---|---|---|---|---|
| as fixed (C-3) | 51.50 | 50.50 | 45.98 | G1, G2, G3 |
| every repeat counted | 47.50 | 50.50 | 45.98 | G2, G1, G3 |
| a rule stated once is not a place | 51.50 | 53.50 | 48.98 | G2, G1, G3 |
| legend left out | 51.50 | 50.50 | 45.98 | G1, G2, G3 |
| list as in C-2 | 51.50 | 48.50 | 45.98 | G1, G2, G3 |

Gap between the two best: 1.0 point; 5% of the maximum is 3.0. By the plan this is a close call, and the order of G1 and G2 depends on the reading of S3. G3 is last in every reading.

## What the readers reported (recorded, not scored)

- Three of six readers found the check line unclear: it gives a time ("before fan-out") and a gate ("data gate") without saying how they relate, and steps 2 and 7 sit in the knowledge row while the gate named is the data gate.
- Three readers: which gate is which has to be worked out from position, ring colour or the legend.
- G1: the filled and hollow marks for measured and doctrine are hard to tell apart at that size; the fast path's start is faint; "reframe at 6" from Assess has no drawn line.
- G2: both loops back to step 6 carry the same label; the header says code checks while the knowledge gate is run by an agent; footnote marks and gate symbols are small.
- G3: gate names only in the legend; long loop lines; small print in the lane.
- No reader reported cut-off, overlapping or hidden text in any prototype.

Evaluators' reasons, in short: G1 "text-heavy plan sub-boxes", "dense legend and footer"; G2 "diamond area is busy with overlapping dashed loops", "dense table"; G3 "overlapping method-plan boxes at the bottom", "many small labels in the left margin"; loop 2 "nearly every region is packed with small text".

## Departures from the plan

1. Group V was not rewritten although fewer than half of its points were left after removal (17 of 38). Reason: S1 was the only score it fed and S1 was dropped.
2. The close-call rule was not run. It adds a third reader's points to S1, and S1 is dropped, so it cannot change a total. The frame had no other tie-break: its two rules were never checked against each other.
3. Criteria were made precise twice after the options existed (C-2, C-3). C-3 was made after I had seen arrangement numbers for unfinished prototypes. It moves G2's S3 from 7.5 to 8.5 and nothing else (my note at the time expected loop 2 to move as well; by code it stays at 7 because the deduction is capped). The list as in C-2 is reported beside it.
4. The two extra no-picture sessions guessed 4 further points of group M that the rule does not remove (their sheets count for group N only). Removing them changes no result: every prototype reader earned every point of group M.
5. The judge accepted 6 of 37 missed points, all on one question (K4) on two sheets of the try-out (loop 1 and its copy, sonnet). Effect: loop 1's M2 from 9.1% to 22.7%. No effect on any prototype.

## What these numbers cannot show

- Readers and evaluators are language models. They read small print a person would not; the try-out showed it.
- Every prototype reached 100% on both must-pass marks, so the readers do not separate the options. What separates them is one word count, one counting rule with a known blind spot, and two models' first impression.
- The evaluators' models (sonnet, opus) are the models that wrote the specs of G1 and G2; G3's spec came from haiku. All three pictures were built by the lead agent. A preference for familiar style cannot be ruled out for S4.
- One run, one seed per phase, two readers a picture.
