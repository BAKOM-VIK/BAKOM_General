# Content and limits for every option (the same for all generators)

You are designing one static picture (a PNG, drawn from an HTML page). It shows a proposed workflow in which a person directs and judges, and agents and code do the work. Two earlier pictures exist. The second one added a "context layer" and the person who asked for it said it is "starting to get messy". The new picture must add a "method layer" and be simpler than the second picture.

Look at both earlier pictures first (the Read tool shows them reduced):
- first picture: /tmp/claude-0/s/126687256445/scratchpad/deliverables/cognitive-hierarchy-double-diamond-agent-workflow.png
- second picture: /tmp/claude-0/s/126687256445/scratchpad/deliverables/cognitive-hierarchy-double-diamond-context-layer.png
Read the frame: /tmp/claude-0/s/126687256445/scratchpad/research-3-method/4-understanding/problem-frame.md

## The process (must be shown)
Two diamonds (Design Council's Double Diamond: Discover, Define, Develop, Deliver) run left to right. Four levels (US Army cognitive hierarchy: data, information, knowledge, understanding) run bottom to top. Each diamond is one trip down the levels and back up.
| # | step | who | level | phase | hands on |
|---|---|---|---|---|---|
| 1 | Set direction | person | understanding | before the diamonds | direction brief, budget |
| 2 | Plan the search | lead agent | knowledge | Discover | tasks for collectors |
| 3 | Collect | collector agents | data | Discover | raw findings with sources |
| 4 | Process | code and tools | information | Define | evidence table |
| 5 | Analyse and verify | analyst + verifier agents | knowledge | Define | graded claims, open gaps |
| 6 | Frame the problem | person | understanding | Define | problem frame + criteria |
| 7 | Generate options | generator agents | knowledge | Develop | options to test |
| 8 | Build and test | builder agents | data | Develop | sourced test results |
| 9 | Process results | code and tools | information | Deliver | comparison table |
| 10 | Evaluate | evaluator agents | knowledge | Deliver | ranked options + risks |
| 11 | Decide | person | understanding | Deliver | decision and task brief |
| 12 | Execute | agents | after the diamonds | | delivered work |
| 13 | Assess | person, with agents | after the diamonds | | measured results |
- Gates on the way up: a data gate (fixed code) before steps 4 and 9; an information gate (fixed code) before 5 and 10; a knowledge gate (a separate agent) before 6 and 11. A person judges at 1, 6 and 11.
- Loops back: ask again (5 to 3), test again (10 to 8), reframe (11 to 6, and 13 to 6). Results of Execute return as new data. A fast path runs from 1 straight to 11 for familiar, urgent or low-stakes work.
- Three stores: the pinned brief (a person's words, word for word; written at 1, 6 and 11), the checked entries (information and knowledge; entered only through a gate), the raw log (data, as found). Every step starts in a fresh window: the pinned brief plus what its task needs from the stores.

## The method layer (new, must be shown)
It covers four steps: 2 Plan the search, 7 Generate options, the test plan inside 8 Build and test, and 10 Evaluate. For each, a reader must be able to say: which procedure applies, what it requires at the least, and how a skipped part is noticed. Execute and Assess stay in the picture and outside this layer.
Rule: the step starts with a method statement on a form. The form's required parts are the floor. Each part leaves a record. Fixed code checks the records against the trace of what was done, not against the agent's own account: before the work fans out, and again at the next gate.
The twelve parts (wording may be shortened, meaning may not change):
- Plan the search: every question has a task · each task says what a useful find is, where to look, when to stop · tried on one task before the rest
- Generate options: directions set first, spread on purpose · a different direction per generator, no refining before the screen · every option screened: feasible, acceptable, suitable, complete, distinct
- Plan the test: measures and analysis fixed before results · tried on a known case it can fail · what ran is compared with the plan
- Evaluate: criteria and weights versioned before options are opened · evaluators did not write the options and see no names · every option opened and scored on every criterion, alone first
Where a floor comes from: researched in a loop of its own, replayed on held cases, pinned by the person.
Parts that rest on measurement and parts that rest on doctrine or advice only should be told apart with the lightest possible means.

## Limits
- One picture, 1796 px wide, at most 1,714 px high. Inter font. Body type 12 px or more.
- At most 1,000 words in the whole picture, at most 160 for the method layer, at most ten kinds of mark (a colour code counts as one kind; each line style, symbol or box style that a reader must learn counts as one), of which at most two are new for the method layer.
- May be cut: everything not listed above. Say what you cut.

## What to hand in
Write your spec to the file named in your task, at most 700 words:
1. The idea in two sentences.
2. A wireframe: the regions of the picture with x, y, width, height in px, top to bottom.
3. What goes in each region. For the method layer give the exact words.
4. What you cut from the second picture and what you kept of its context layer.
5. The kinds of mark, counted. The word budget per region.
6. How a reader answers the three method questions for step 7, in the order their eye moves.
7. The two biggest risks of this option.
Work alone from these files. Do not open any other option's spec.
