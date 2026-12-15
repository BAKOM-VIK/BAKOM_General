# Evaluate and decide: which arrangement of the context layer

## Evaluation (two independent evaluators, different models, different label order and wording)
Neither built an option. Each saw the fixed-code comparison (scores, missed points with answer text, readers' notes,
layout measurements) and the images under neutral labels. Neither saw the build notes.

| | evaluator one | evaluator two |
|---|---|---|
| pointing (criterion 1) | slips best, tracks worst | slips best, axes close, tracks and strip weakest |
| tracing (criterion 2) | strip best: the only one that draws the path | strip has the only drawn tracks; tracks weakest |
| strength of support (3) | no difference; marks only on the eight guard cells | no difference; step-level guards carry no mark |
| themes (4) | tracks best, slips worst (chance heads removed) | axes best, tracks strong |
| base diagram intact | tracks and strip best (+0%), slips worst (+34%) | strip and tracks best, slips weakest |
| ranking | slips, strip, axes, tracks | slips (or axes), axes, strip, tracks |
| blend named | slip on the card + strip's tracks and drawn loop-backs; bring back the per-phase chance statements | slip on the card + strip's track strip and loop-back; only if the slip stays short |

Both said the reader scores are at the ceiling and separate nothing; the ranking rests on the layout measurements,
the readers' rough self-counts and what the evaluators saw. Evaluator two looked only at the reduced overviews and
called two real reader errors "near-misses", so its reading of the misses carries less weight.
Close call: second place (strip or axes). It does not affect the blend.

## Decision (a person's gate; filled by the assistant, to be confirmed by the person)
Blend, not one of the four:
- from `slips`: an IN / OUT / GUARD slip on every card, shortened, with the two lost items restored
  ("one long window"; agents work apart);
- from `axes`: how each phase handles chance in the column heads; how each level's output travels in the row heads,
  now naming the store; the gate notes on the level lines;
- from `strip`: the record as three tracks under the grid, with numbered steps, read, write and gate marks and the
  loop-backs drawn; without the window frames, so the window text is not said twice;
- shared faults fixed: three stores and a separate between-runs row instead of four boxes; the results arrow ends on
  the raw log track; gates named on the level lines; thin support marked where the weak element sits, not only in
  the guard cells; the Assess reframe loop drawn in the strip; "window" explained once.

Not taken: `tracks` as a whole (weakest for pointing in both evaluations); the strip's window frames; proposal 2's
route overlay and traced-failures table (not built; the "still gets through" lines cover the need more lightly).

Risk accepted: the blend is a fifth arrangement that no reader has seen, the cards grow (the base diagram is less
intact than in `tracks` or `strip`), and the figure gets taller. Mitigation: slips of five lines at most; a final
cold-reader check of the finished picture with the same questions plus questions that need the tracks.

## Execution of the decision

Built as `#final` in `diagram/workflow-v2.html` (`scripts/patch_final.py`, then `patch_final2.py` and `patch_final3.py`
after the two reader rounds). The slips were cut from five lines to four and name the store in OUT; the row tags only
name the store ("Then kept in ..."); the two number styles are explained in the marks note. The four prototypes render
pixel-identical before and after these changes. Delivered: `deliverables/cognitive-hierarchy-double-diamond-context-layer.png`.
The risk accepted in the decision was checked: see "Final check of the blend" in `6-test/test-record.md`.
