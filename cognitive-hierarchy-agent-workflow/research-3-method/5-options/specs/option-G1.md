# Option G1: on the cards

## 1. Idea
The loop 1 grid stays the main form, with each card cut to who, title and hands-on. The four in-scope cards (2, 7, 8, 10) each grow a floor panel under their head, so a step's procedure, floor and check sit where the step is. The diamonds shrink to two outlines that show the two trips, and the context layer shrinks to one strip of three stores.

## 2. Wireframe (1796 x 1400)
| Region | x, y, w, h |
|---|---|
| Header: title, one-line subtitle | 0, 0, 1796, 80 |
| Diamonds: two outlines, nodes only at the five column centres; left note | 0, 80, 1796, 130 |
| Phase heads, one per column | 0, 210, 1796, 35 |
| Grid, four level rows. Label column x 16-140; five card columns at x 150, 425, 700, 975, 1250, each 255 wide; Act column 1520-1790 | 0, 245, 1796, 775 |
| Understanding row (cards 100 high) | y 262-362 |
| Knowledge row (floor cards 240 high: head 90 + panel 150) | y 385-625 |
| Information row (cards 100 high) | y 648-748 |
| Data row (Build and test 240 high; Collect 100 high) | y 768-1008 |
| Stores strip: one fresh-window sentence, then three boxes of 440 x 90 | 150, 1040, 1355, 130 |
| Legend | 0, 1200, 1796, 60 |
| Source line | 0, 1270, 1796, 50 |

Columns map to phases: c1 Direct, c2 Discover, c3 Define, c4 Develop, c5 Deliver, Act column after. Steps sit as in picture 1, one card per step.

## 3. Content
- Header: title kept. Subtitle ("Each diamond is one trip down and back up the hierarchy. A person directs and judges; agents and code work.").
- Cards: who tag, bold "n Title", "-> hands-on". No description sentences. Person cards orange, agent cards blue, code cards green.
- Floor panel, directly under the card head. First line is the procedure name, then three parts, each led by a mark. The last line is the check line: "Checked against the trace before fan-out and at the gate." Each panel has these exact parts.
  - 2 Plan the search. Procedure: "Search plan on a form". Parts:
    - "every question has a task"
    - "each task: a useful find, where to look, when to stop"
    - "tried on one task first"
  - 7 Generate options. Procedure: "Directions first, then screen". Parts:
    - "directions set first, spread on purpose"
    - "one direction per generator; no refining before the screen"
    - "every option screened: feasible, acceptable, suitable, complete, distinct"
  - 8 Build and test. Procedure: "Test plan on a form". Parts:
    - "measures and analysis fixed before results"
    - "tried on a known case it can fail"
    - "what ran compared with the plan"
  - 10 Evaluate. Procedure: "Blind scoring on fixed criteria". Parts:
    - "criteria and weights versioned before options open"
    - "writers do not evaluate; no names shown"
    - "every option scored on every criterion, alone first"
- Marks on parts: a filled dot means it rests on measurement; a hollow dot means doctrine or advice only. My split is provisional and must be checked against the claims file. The split I used: 2 hollow, 7 hollow on the middle part, 10 hollow on the middle part.
- Gates: diamonds on the rising arrows before 4, 9 (data), 5, 10 (information) and 6, 11 (knowledge). Green ring = fixed code, blue ring = agent. No gate labels in the grid.
- Loops: dashed, 5 to 3 in the gap x 690, 10 to 8 in the gap x 1240, 11 to 6 above row 1. 13 to 6 is not drawn as a line: Assess's output line ends "reframe at 6 if frame broken".
- Fast path: dotted along y 252 from card 1 to card 11.
- Execute returns as new data: a solid line down x 1650 from Assess to the raw log box.
- Stores strip: "Every step starts in a fresh window: the pinned brief plus what its task needs." Then three boxes. Pinned brief: "a person's words, word for word; written at 1, 6, 11". Checked entries: "information and knowledge; entered only through a gate". Raw log: "data, as found".
- Floor sources line, under the stores: "A floor is researched in a loop of its own, replayed on held cases, pinned by the person."

## 4. Cuts and keeps
Cut from picture 2:
- purple slips (IN, OUT, GUARD)
- the record timeline
- the eight risk cells
- chance lines under the phase heads
- both reading notes and the marks note
- between-runs text
- thin-support rings
- number badges and doubled or dashed number styles
- level-rule descriptions ("Accepted when...")
- the "how to read" block
Kept:
- the three stores
- the fresh-window rule
- pinned brief written at 1, 6, 11
- who runs each gate

## 5. Marks (ten) and word budget
Marks:
1. colour code
2. solid line
3. dashed loop
4. dotted fast path
5. gate diamond with ring
6. diamond nodes
7. card box
8. store box
9. floor panel (new)
10. filled/hollow dot (new)

Words:

| Region | Words |
|---|---|
| Header | 35 |
| Diamonds | 40 |
| Phase heads | 25 |
| Level labels | 12 |
| Cards (13, non-method parts only) | 115 |
| Loop and fast-path labels | 30 |
| Stores | 60 |
| Legend | 40 |
| Source | 40 |
| Method layer | 158 |
| Whole picture | about 555 |

Method layer split:
- parts about 92
- procedure names 16
- check lines 36
- floor sources 14

## 6. Step 7 for a reader, in eye order
1. The eye lands on the tall Generate options card in the knowledge row. Procedure: the first line of its panel, "Directions first, then screen".
2. It drops to the three dotted parts. Floor: directions set first; one per generator; all five screens.
3. It reads the last line of the panel and the ringed diamond on the arrow above Frame. Noticing: the check line says fixed code checks the trace before fan-out and at the gate. All three answers are in one place.

## 7. Risks
1. Word budget. The method layer sits at the 160-word ceiling, and the four tall cards push the knowledge and data rows to 240 px. If type is cut to fit, M1 and the 12 px minimum fail.
2. Four near-identical panels repeat the check line, and the ten marks sit at the limit. A reader may take the panels for decoration, and the repeated line may count as a fact shown twice in S3.
