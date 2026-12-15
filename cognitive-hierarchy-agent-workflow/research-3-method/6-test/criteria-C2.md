# Criteria version C-2

Written by the lead agent after the three option specs existed and before any prototype was built, measured or shown to a reader or evaluator. No option has been scored under C-1, so nothing needs scoring again.

Unchanged from C-1 (problem-frame.md): the two must-pass criteria M1 and M2 with their 90% marks, the four scored criteria S1 to S4, their weights 3, 2, 2, 2, the total, the rule that drops S1, the close-call rule, the budget.

Made precise (C-1 left these open, and writing the test plan showed it):
1. S3, facts shown twice. A fixed list of 50 facts (test-plan.json, arrangement.fact_patterns). A fact counts when its pattern sits in two or more separate text blocks. It counts once however often it repeats. Legend blocks count like any other block; the count without them is reported beside it.
2. S3, places. A place is one container: a card with its panel, a table row, a table header, a lane cell, a lane title, a strip or a note. Counted for each of the four steps; the largest number is used. A picture without a method layer gets no place term.
3. S3, crossings. Points where two different arrowed lines cross.
4. Kinds of mark. Purple counts as one kind for everything that marks the method layer.
5. S1, "cannot tell apart". S1 counts as able to tell the loop 1 picture from the loop 2 picture when loop 1's score is at least 1.0 higher and each loop 1 reader is above each loop 2 reader.

Added:
6. S4 gets the same kind of rule as S1. If the evaluators' mean for the loop 2 picture is not at least 1.0 below their mean for the loop 1 picture, S4 is dropped and the maximum falls by 20. Reason: C-1 checked only S1 against the pair the person judged, and S4 is the criterion closest to "messy".
7. A known case for M1: a prototype with the layer's text hidden must stay under 50% on the method questions.

Why this is flagged: the floor for Evaluate says criteria are versioned before any option is opened. These rules were written after the lead agent had read the three specs, so they could lean towards one of them. Guards: weights and criteria did not change; rule 1 has its sensitivity reported; rule 2 follows what the specs themselves say about where the answers sit (G1 repeats its check line on each card, G2 and G3 state the rule once).
