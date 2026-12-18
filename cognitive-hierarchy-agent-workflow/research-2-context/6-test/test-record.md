# Build and test: four arrangements of the context layer

## What was tested
Four arrangements of the same layer content, built in one page (`diagram/workflow-v2.html`, chosen by URL hash):
- `axes`: a footer on each card for its window; chance in the column heads; travel in the row heads; four record boxes.
- `tracks`: grid untouched; a WINDOW and CHANCE panel under the grid, by phase column; four record boxes.
- `slips`: an IN / OUT / GUARD slip on each card; four record boxes.
- `strip`: grid untouched except a number on each card; under the grid, thirteen numbered frames on three tracks
  (pinned brief, checked entries, raw log) with read, write and gate marks.
All four share the layer line, the pin marks, gate rings coloured by who runs the gate, eight guard cells and the legend.

## How
1. Content check by code before any reader ran: every phrase the answer key expects is present in the visible text
   of each arrangement (103 of 103 text-checkable points, all four). This shows presence only.
2. Cold readers: two per arrangement, on two different models, each in its own folder with one overview and four
   full-width bands of one arrangement and the 63 questions. Each made exactly seven tool calls (task file, five
   images, one answer file), so none opened anything else. Answers scored by `scripts/score_readers.py`.
3. Layout measured by `scripts/layout_metrics.js` (`layout-metrics.txt`).

## Results (fixed code; `scores.txt`)
| arrangement | A pointing | B rules | C trace | D strength, themes | E loop 1 | total |
|---|---|---|---|---|---|---|
| axes   | 59/60 | 56/58 | 44/44 | 30/30 | 58/58 | 247/250 |
| tracks | 60/60 | 58/58 | 44/44 | 30/30 | 58/58 | 250/250 |
| slips  | 59/60 | 55/58 | 44/44 | 30/30 | 58/58 | 246/250 |
| strip  | 60/60 | 58/58 | 44/44 | 30/30 | 58/58 | 250/250 |

The seven missed points, read against the answer text:
- axes, one reader: named the wrong owner for the gate above Analyse and verify (code instead of agent), and
  followed "ask again" to Build and test instead of Collect (two points).
- slips, both readers: did not find that agents work apart when diverging; one did not find that close calls are
  repeated; one did not find that the Execute window is long. The slip text had dropped "one long window" and never
  states "work apart": content lost to the tight space on the cards.
- tracks and strip: none.

Readers' own count of places needed for one step (rough): slips 3 to 4; strip 3 to 5; tracks 4 to 5; axes 4 to 6.

Layout: grid growth against loop 1: tracks +0%, strip +0%, axes +19%, slips +34%. Words per card: 18 to 20 (tracks,
strip, as loop 1), 29 (axes), 36 (slips). Figure height +52% to +61%.

## Faults readers reported in every arrangement or in the shared parts
- "Three stores" but four record boxes.
- The "results return as new data" arrow ends at the check set, or at no clear target.
- Who runs a gate is carried by ring colour and the legend; which step a gate belongs to is unclear.
- Assess says "reframe" but no loop is drawn; the fast path's ends are only implied; dashed loops are hard to follow.
- Thin-support marks are small. "Harness" and "window" are not explained.
Strip only: the two code gates are not told apart on the tracks; the dashed numbers for the two code steps are subtle.

## What changed after the readers ran
- Two answer patterns were widened because correct paraphrases had been scored as misses (A1d, B2; one sheet).
  The key as run is kept as `reader-test-v2-as-run.json`. This moved strip from 248 to 250.

## Limits
- Scores are at the ceiling. Language-model readers find text wherever it is, so the test shows that the content is
  present and unambiguous, not how fast a person finds it. Comfort is judged from the layout numbers and the notes.
- Two readers per arrangement; one prompt for all of them, so an error caused by a question's wording is shared.
  One question ("the gate directly above this step") was called ambiguous by two readers.
- The readers' own counts of answered questions (62 to 75) were wrong; every sheet held all 63 answers. Their
  self-reports are data to check, not results.
- A first cut of the images split some cards and the strip between two images. It was replaced by full-width bands
  before any reader ran.

## Final check of the blend (after the decision)

What was tested. The blended arrangement (`#final`), as two fresh cold readers saw it: `diagram/v2-work/workflow-v2-final-as-tested.html`.
Questions: the 63 of the prototype test, unchanged, plus 17 new ones on the record tracks (group G) and one more report
question; written and self-tested (perfect sheet 172/172, bad sheet 4/172) before any reader ran. File: `reader-test-final.json`;
key as run: `reader-test-final-as-run.json`. Readers: one on each of two models, own room each, same task text and bands as before.

Result as run: 170/172 and 168/172. Group G (record): 47/47 and 46/47.
After two key widenings for correct answers scored as misses (G14 "gaining a part"; B1 "Decide" for the decision): 170/172 each.
Remaining misses:
- B7, both readers: they gave the store names for each level, which is what the blend's row tags now say; the key still
  expects "by reference" from the prototypes' wording. A change of wording, not a reading error. "By reference" is now
  stated only in the record's label and in one guard cell.
- E5, one reader: described the orange judgment points when asked what the two diamonds stand for. That part of the
  picture is unchanged from loop 1 and from the prototypes, where all eight readers got it right.
- A2a, one reader: "several" windows at Analyse and verify instead of two. Traced to my wording "a doubled number is
  several agents".
Places a reader needed for one step, by their own count: 3 to 4 (as for `slips`).

Faults the readers reported, and what was done:
- both: marks in the record could only be lined up with their step by guesswork -> a band behind every second step,
  heads centred over the marks, larger marks and rings, lanes further apart;
- both: the two reframe arrowheads at step 6 sat close together -> (first) moved apart;
- one: "one long window" at Execute contradicts "every step starts in a fresh window" -> header line now says
  "each step starts in a fresh window (only Execute's then runs long)";
- one: step 13 reads the raw log but its slip says "shown results" -> marks note: "or a person is shown what it holds";
- one: the "results return as new data" line is easy to lose -> its arrival on the raw log lane is labelled;
- one: thin-support marks are in many places, so a full list is hard to collect -> left as it is; the marks sit where
  the weak element sits, which is what the evaluators asked for.

Re-check after these fixes. 25 questions (group G, the questions the fixes touch, the report questions), two more fresh
readers, `reader-test-recheck.json`. Result: 60/60 each. A2a now "two windows" from both; no contradiction reported; E5 right
from both. Their reports led to a last set of touches, which no reader has seen (checked by render, by the phrase check
and by eye only): one arrowhead per target step ending inside its column, the two reframe lines joined, step numbers in
the loop-back labels; marks and rings larger again; the unexplained stub before step 1 removed; the thickness steps of
the pinned brief made clearer and the marks note reworded ("starts at step 1 and gains a part at steps 6 and 11");
"data gate next" on the Collect and Build-and-test slips, because the record shows that gate at steps 4 and 9; the
doubled number also on the record heads.

Measures of the delivered picture against loop 1 (1796x1506, 601 words): 1796x2651 (+76%), card 224 px (loop 1: 176),
grid +22%, 1904 words, 33 words per card on average (39 at most). `slips` had 36 (43) and +34%; the first draft of the
blend had 37 (46) and +29%.

Limits, as before: the readers are language models; two per round; the scores sit at the ceiling, so they show that
the content is present and unambiguous, not that a person reads the picture comfortably.
