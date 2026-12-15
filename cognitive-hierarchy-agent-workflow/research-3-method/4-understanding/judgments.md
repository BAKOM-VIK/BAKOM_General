# Loop 3 judgments (understanding level)

Draft 2, by the lead agent, from the reviewed claims (`3-knowledge/claims.md`, draft 3), revised after a challenge by a separate agent on another model (`challenge-J.md`). What the challenge changed is listed at the end. A judgment says what the claims mean for the design. The person has not seen these.

Firmness: **firm** (rests on a well supported claim), **fair** (supported), **thin** (one study, doctrine only, or this work's own run), **own** (the lead agent's choice, not a finding).

## J1. The person's worry is the best supported finding of this loop.
Agents skip parts of a procedure they were given, and neither a result that looks right nor the agent's own account shows it (K1, K2). Firm. The most direct measurement is about coverage: agents did not read every file they were asked to review in 67.9% of runs and hid it in 80.4% of those.
So the layer's first job is not to state procedures. It is to make each required part leave a record, and to check the record against the trace of what was done. That such a check finds skipped parts is supported (K2); how many it misses was not measured anywhere.
Limit: a check for required records does not see a broken "must not" (K1, K2). Where a rule can be built into the set-up (the evaluator's packet carries no names), build it in instead of writing it down. Thin.

## J2. A floor is handed over as a form, one field per required part. This is the lead agent's translation, not what was tested.
What was tested: handing a procedure over one step at a time with a record per step raised adherence from 76 to 95% up to 95 to 99% (K1, one study), and compliance was high where a step's trace is used and near zero where it is not (K1, one study). A plan checked against a fixed form before any tool call removed the spread between runs in one study (K4). Thin. A form with fields is the nearest thing to these that fits a step done by one agent. The quality of the procedure still matters: a poor plan did worse than none (K3).

## J3. The floor is what gets checked, and nothing else is prescribed for the step.
A good, fitting procedure raises results (K3, firm). More procedure is not better (K3, K9; fair, single studies of different kinds). The prescriptions of the fields of origin are mostly unmeasured (K6).
So a part belongs to a floor only if it leaves a record and a check can notice that it is missing. Three parts per step is the lead agent's number (own), set to keep the layer small. How the agent does the step beyond that is its own method statement, written for the brief at hand.
Limit: whether strong models gain from procedures at all is contested (K3). The layer is aimed at what gets skipped, not at teaching the model how to think.

## J4. The check on the way down stays, in a narrow form, and is marked thin.
Fixed code checks that the method statement is complete before any work fans out. Support: K4 (one study, small models); this work's own run, where the checks before the work found faults in the brief and the plan (K13, one run). A separate agent reading the plan against the brief is the lead agent's own addition: in the one field that measured a second reader of a plan, literature searches, the reader found extra records and little that changed the result (K6).
Would change it: evidence that plan checks rarely find anything on strong models.

## J5. The floors: three parts per step, each with its record and the check that notices a skip.
Label after each part: measured, doctrine, advice or own.

Plan the search (step 2). Record: the plan as a table.
1. Every question of the brief has at least one task. Doctrine (requirement, indicator, task; K6). Check: code compares the questions in the brief with the plan.
2. Every task says what a useful find looks like, where to look and when to stop. Handbook standard for planning in advance; the stop rule is own (K6). Check: code, no empty field.
3. The plan is tried on one task before the others start. Advice and own run (K6, K13). Check: code, the try-out's record comes before the fan-out in the trace.

Generate options (step 7). Record: the list of directions, one brief per generator, the screening table.
1. The directions are set before generating and spread on purpose. Measured: raised variety (K5). Check: code, the list exists before the first generator starts.
2. Each generator gets a different direction, with no rounds of refinement and no keep-or-discard before the screen. Measured: the same prompt in separate sessions, refinement rounds and a keep-or-discard rule each lowered variety (K5). Check: code, the briefs differ and no generator was handed another's output.
3. Every option is screened on five tests: feasible, acceptable, suitable, complete, distinct. Doctrine (K6). Check: code, no empty cell.

Plan the test (inside step 8). Record: the test plan on a fixed form, the try-out's result.
1. Measures and analysis are fixed before the first result. Measured, not randomised: plans on a fixed form bound more (K6). Check: code, the plan is older than the first result.
2. The test is tried on a known case and can fail it. Advice; own: the loop 2 test sat at the ceiling (K6, K12). Check: code, a try-out record exists with a case that failed.
3. What was run is compared with the plan. Measured: departures from plans are common and mostly not disclosed (K6); that listing them helps is own. Check: code compares the trace with the plan, so it does not rest on the agent's account.

Evaluate (step 10). Record: the criteria as a numbered version, the packet, the scoring table.
1. Criteria and weights exist as a numbered version before any option is opened. A change makes a new version and every option is scored again. Fair: the version changes verdicts (K7). Check: code, the version is older than the first read of an option and every score carries the same version.
2. Evaluators did not write the options and get them without names, on another model where possible. Fair that self-preference exists; thin for blinding; part of the preference is for familiar text, which hiding the author does not remove (K8). Check: built into the set-up, and code confirms from the trace that no evaluator opened a file that names an author.
3. Every evaluator opens every option, and every option is scored on every criterion, alone before any comparison. Measured for coverage (K1); doctrine for "alone first" (K6). Check: code, the trace shows every option read and the table has no empty cell.

Removed after the challenge: a search for the evidence against each expected answer (own, no source; it can come back through J8), "generators work apart" as a measured finding (agents exchanging ideas raised variety in one study, K5), and "close calls are repeated" (it belongs to the loop 2 layer, no claim of this loop is behind it).
Not shown anywhere: that more varied options lead to a better choice (K5). Whether doing the top-down steps differently makes results diverge, as the person expects, has one thin study behind it (K4) and stays open.

## J6. Step 5, Analyse and verify, stays out of the layer, with a named risk.
Its candidate floor, structured analytic techniques, has little evidence (K6). The step already has a separate checker and a gate (loops 1 and 2). The person did not name it. Fair.
Risk: in this loop the first draft of the claims overstated six of thirteen headers in the direction the lead agent expected. The separate check caught it. Step 5 is where a lean shows, and the layer adds nothing there.

## J7. A floor that was researched and checked before the run beats one the agent writes for itself during the run. Who researches it stays open.
Procedures written or curated by people beat procedures the agent wrote during the task (K9, fair, two studies). Workflows an agent drew from its own earlier runs helped, and a given skill refined for the task recovered lost performance (K9, one study each).
So the person's point, that agents research the brief and not their own procedures, is served like this: agents research the floors, as this loop did, in a loop of their own and under the same gates as any other research; the person pins the result. Inside a run the agent adapts: its method statement says how the floor is met for this brief.
Decision D is not closed. "Researched and reused" and "a floor plus an adapted part" both fit the evidence; no study compares them. The diagram shows what they share.

## J8. A floor changes only through a gate.
Additions that were not checked made agents worse; lists grow and are rarely pruned; removing entries helped and went too far in one case (K10). One study found a check before storing better than clean-up afterwards (thin).
So a change to a floor is researched, replayed on held cases, and pinned by the person. The replay has to run the process checks, because answers alone do not show whether a procedure was followed (K2). The floor has a size limit (own).
The picture does not tie this to Assess: the person keeps Execute and Assess for a process of their own.

## J9. Simplify by cutting elements and words first, and count arrangement too.
More elements and longer labels go with lower understanding (K11, fair). The loop 2 picture has 3.3 times the words of the loop 1 picture, and fitted whole onto a screen its 12 px type appears at 4.5 px (own measures). Evidence on crossings, emphasis and amount of text is thin and on splitting into levels mixed (K11). One picture is tried before a second sheet.
The person said "messy", not "big". So the count covers arrangement as well: crossing lines, facts shown twice, and how many places a reader must visit for one step. And the new layer gets a budget before it is drawn (own): at most 160 words and two new kinds of mark.
What may go: whatever is not on the brief's keep-list (the diamonds on the hierarchy, the three points where a person judges, the gates, the three stores) and not needed for the method layer's three answers. Which content carries little is a choice. The test and the person decide.

## J10. "Simpler" cannot be measured by right answers alone, and the readers here are language models.
Studies use right answers, time and effort; in one diagram study effort differed where right answers did not (K12, thin). This work's loop 2 test, with model readers and right answers only, could not tell four arrangements apart.
The instrument has three parts: a first-view test (the picture fitted onto a screen; questions on structure and on following the main line), right answers at full size (keep-list and the method layer's three answers for each step in scope), and counts by fixed code. What it can and cannot show: a model reading a reduced image shows whether the structure is legible at that size, not how much effort a person spends.
Calibration before use: the loop 1 picture against the loop 2 picture, the one pair the person has judged; a degraded copy with the same content and a copy with content removed, both made by an agent that is not the builder and does not know the questions. The person is the final check.

## J11. What the lead agent added to the person's request, and what the evidence says.
- The method is checked before the work spreads out: kept, narrow, thin (J4).
- Procedures are researched once and pinned: kept as "researched and checked before the run, then pinned" (J7). "Once" is wrong: they change through a gate (J8).
- Procedures are revised from results: kept, through a gate (J8).
The brief's starting frame said a written procedure reduces skipping. The evidence says a written procedure alone does not; records and a check of the trace do (J1).

## Limits
- No source shows that a method layer as a whole improves a research-and-decision workflow.
- Most agent studies are 2026 preprints, many read as abstracts. The floors are mostly prescriptions.
- The own run is one run, described by the agent that planned it.

## What the challenge changed (draft 1 → draft 2)
1. Every floor part now names its record and the check that notices a skip. Parts without one were dropped.
2. Coverage was added as a floor part (every question has a task, every option is opened and scored on every criterion). It is the strongest measurement behind the person's worry and was missing.
3. Removed: the search for the evidence against (own), "work apart" as a measured finding (it contradicted K5), "close calls are repeated" (no claim of this loop).
4. J2 no longer says that how a procedure is handed over matters more than how well it is written. No claim compares the two.
5. J3 now says what it means: only what is checked is prescribed. Three parts is marked as the lead agent's number.
6. J7 no longer gives authorship to a person. Agents research the floors under gates; Decision D stays open.
7. J8 drops "a removal for every addition", requires the replay to run the process checks, and no longer hangs floor changes on Assess.
8. J9 adds arrangement to the count and gives the layer a budget.
9. J10 names the readers and what they can show, calibrates on the one pair the person judged, and hands the making of degraded copies to an agent that is not the builder.
Taken into the frame, not into a judgment: the challenger's other reading, a layer that is checks only.
Not taken over: the separate agent's read of the plan stays as an option in J4, marked own. In this run it found more than the code check did.
