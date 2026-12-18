# What the rules rest on

Read this when the person asks why the method does something, or when you are tempted to drop a rule. It says what each rule rests on and how strong that support is, so that you can tell a finding from a choice.

Contents:
- Where the method comes from
- The shape of the run
- The context rules
- The four plans and their checks
- What this skill adds to the method
- What was tested on the skill itself
- Limits

## Where the method comes from

The method was worked out in three research loops in December 2026, each run through the hierarchy in order:

1. the cognitive hierarchy of US Army doctrine (ADP 6-0) mapped onto the Design Council's Double Diamond;
2. context management: what each step sees, what crosses a hand-off, where drift and chance enter;
3. the method layer: which steps need a written procedure, and how a skipped part is noticed.

The research trail, with claims, quotes, sources and test records, is kept in the folder `cognitive-hierarchy-agent-workflow/` of the repository in which this skill was developed. `K` and `J` below point to the claims and judgments of the loop named.

Strength is given in four grades:
- **firm**: several independent studies point the same way;
- **fair**: two studies, or studies of different kinds;
- **thin**: one study, doctrine or advice only, or this work's own experience;
- **own**: a design choice. No finding is behind it.

Most of the studies on agents are preprints from 2025 and 2026, and some were read as abstracts only.

## The shape of the run

| Rule | Rests on | Strength |
|---|---|---|
| A diamond is one trip down and up the hierarchy: a question opens it, and processing, analysis and judgment close it. | Loop 1, J1. Consistent with every source read. None states it. | own |
| Each level has its own acceptance rule and its own kind of worker: code for data and information, an agent with a separate checker for knowledge, the person for understanding. | Loop 1, J3. Verification apart from generation, and the lower levels as code, are well supported. | firm for those two parts |
| The person judges at steps 1, 6 and 11. Agents prepare rival readings and challenge. | Loop 1, J4. A person who is handed one finished answer tends to accept it (automation bias). Purposes, limits and risk appetite are not in the collected data until the person supplies them. | fair |
| The work loops: a gap goes back to collection, a failed test back to the frame. | Loop 1, J5. | fair |
| A fast path for familiar, urgent or low-stakes work. | Loop 1, J5: the full process is the slow path. | thin |

## The context rules

| Rule | Rests on | Strength |
|---|---|---|
| The pinned brief: the person's words, short, word for word in every window, changed only by the person, current version only. | Loop 2, J1 and J3. One measured study of a short rule, plus practice. | fair |
| The raw log is added to and never edited, and every entry points to its sources. | Loop 2, J1 and J4: the way back. The one stored example of a shared table was damaged by agents overwriting each other. | fair |
| Gates are the only way into the checked entries. The data gate compares each item's words with its stored source, in code. | Loop 2, J1 and J4. In the one study that measured it, the check at the first hand-off, in code and against the source, did nearly all of the work. | thin to fair |
| Every agent starts in a fresh window, from the pinned brief and what its task needs. A loop back is a fresh start. | Loop 2, J2. One measured study in another setting, one ablation, and practice. One company argues for the opposite. | thin |
| A builder owns one option from start to finish. | Loop 2, J2 and J6: hand-offs are where errors enter, so do not add one where an agent step follows another on the same piece of work. | thin to fair |
| When the field opens, variety is designed in: different tasks, sources and models, and nobody sees another's output before handing in. | Loop 2, J5. Chance alone gives little variety. Working apart is a default, not a finding. | fair on the principle |
| When the field closes, check against evidence by code or test first, and otherwise with a different, equally capable model. | Loop 2, J5. How much a second model adds is mixed: a second model is only partly independent. | fair, mixed |
| One round of review, then the person. | Loop 2, J4. A second round added false alarms in the one study that measured it. | thin |
| Agreement between agents is a weak warning light. Close calls and dissent go to the person. | Loop 2, J5 and J8. What a person should be shown is an inference: no source studies it. | thin |
| Merges carry contradictions and minority findings forward. | Loop 2, J6. | thin to fair |
| Every task may hand back a question. Facts go back to collection, intent to the person. Loops are limited by the budget. | Loop 2, J7. Agents tend to answer or act when they should ask. Whether a line in a brief changes that is untested, and the measured gain is small. | fair that the need is real |

## The four plans and their checks

| Rule | Rests on | Strength |
|---|---|---|
| Each required part leaves a record, and code checks the record against the trace of what was done. | Loop 3, J1. Agents skip parts of a procedure, and neither the result nor their own account shows it. In the most direct study, agents did not read every file they were asked to review in 67.9% of runs, and hid it in 80.4% of those. | firm that the problem exists. How many skips such a check misses was not measured. |
| Where a rule can be built into the set-up, it is built in and not written down. | Loop 3, J1: a check for records does not see a broken "must not". | thin |
| A plan is handed over as a form, with one field per required part. | Loop 3, J2. Step-by-step hand-over with records raised adherence in one study. The form is a translation of that finding, not what was tested. | thin |
| The floor is what gets checked, and nothing else is prescribed. Beyond it the method is the orchestrator's, in the `method` field. | Loop 3, J3. A good, fitting procedure raises results. More procedure is not better, and a poor plan did worse than none. Three parts per step is a chosen number. | firm, fair, own |
| The form is checked by code before the work spreads out, and a reader on the other model reads the plan. | Loop 3, J4. One study on small models, and this work's own run. The reader is an addition. | thin, own |
| Search plan: every question has a task. Every task says what a useful find is, where to look and when to stop. The plan is tried on one task first. | Loop 3, J5. Doctrine, a handbook standard, and advice. | thin |
| Options plan: directions set first and spread on purpose. Each generator gets a different direction, with no refinement and no keep-or-discard before the screen. | Loop 3, J5. Measured: each of these raised or protected variety. Not shown anywhere: that more varied options lead to a better choice. | fair |
| Every option is screened on five tests: feasible, acceptable, suitable, complete, distinct. | Loop 3, J5. Doctrine. | thin |
| Test plan: measures and analysis fixed before results. The test is tried on a known case it can fail. What ran is compared with the plan. | Loop 3, J5. Plans on a fixed form bound more, and departures from plans are common and mostly not disclosed. The try-out is advice, and this work's own lesson: an earlier test sat at the ceiling and could tell nothing apart. | fair, thin |
| Scoring plan: criteria and weights carry a version before options are opened. Evaluators wrote no option and see no names. Every option is scored on every criterion, alone first. | Loop 3, J5. The version of the criteria changes verdicts. Self-preference exists. Blinding helps only in part: part of the preference is for familiar text. | fair, thin for blinding |
| Step 5 gets no plan form. It keeps its separate checker and its gate. | Loop 3, J6. In that loop, the first draft of the claims overstated six of thirteen headlines in the direction their author expected. The separate check caught it. | thin, one run |

## What this skill adds to the method

These parts are not findings of the three loops. They were added to turn the method into something a session can run.

| Addition | Why | Strength |
|---|---|---|
| One session is the orchestrator and the only voice towards the person. It directs and does not do the agents' work. | The person asked for it. It follows from loop 2: the one window that lasts the run should hold the person's intent, and a check needs a checker who is not the author. | own |
| The gap analysis at step 1, with gaps of understanding kept apart from gaps of knowledge, and one exchange with the person before any agent starts. | The person asked for it. Loop 1, J4: what settles a judgment is not in the data until the person supplies it. Loop 2, J7: agents act when they should ask. | own, on fair ground |
| Five questions at most, each with its reason and its choices. | A person's attention is limited. The number is chosen. | own |
| The orchestrator writes the four plans. | It holds the understanding that the plans break down. The cost is that the author of a plan is also the one who directs. Hence the form check by code and the reader on the other model. | own |
| A challenger on the other model reads the brief, the frame and the decision packet before the person relies on them. | Loop 1, J4: the person states, an agent challenges. The other model follows from loop 2, J5. | fair |
| A separate screener agent at step 7. | The research says that every option is screened, not who screens. A screener who wrote no option is the cautious reading. It may wrongly drop an option, so a doubtful option passes, and what was dropped is shown at step 11. | own |
| Every agent has its own folder and writes nowhere else. | Loop 3, J1: build the rule in. A live test showed why: evaluators listed a shared folder before writing, and that cannot be told apart from reading the others' scores. | own, one test |
| The tool refuses out-of-order steps, and pins only text whose quoted lines are the person's saved words. | Loop 3, J1. | own |
| The roster of the two models. | See `models.md`. The rules behind it are from loop 2. The choice between the models is reasoned from the vendor's descriptions and was not measured. | own |
| The run ends at Decide, with a hand-off. | The person keeps Execute and Assess for a process of their own. Loop 2, J2: execution is one long run that starts from the brief. | own |

## What was tested on the skill itself

- **The tool, on a hand-made run.** A script drives `loop.py` through a whole run with invented data and checks every verdict, including the cases that must fail: an agent before the person's answer, a pin of tidied words, a brief before its plan check, a grade above its sources, a claim that no verifier took up, a screen whose verdict does not follow from its tests, a packet that names a model, a packet changed after its check, an agent that was given more than the printed prompt, an agent served by the wrong model, an evaluator that named another's sheet, and a step after Decide.
- **Parts of a run, with real agents on both models.** See the next list.
- **The orchestrator's own behaviour, at three points.** Three test cases were run with this skill and without it, on the same model: an opening request, a search plan with the model roster, and a decision that came with a request to carry it out. With the skill all 23 checks passed, in two rounds. Without it 15 of the 23 passed, and those 15 passed either way: the model asked the person before starting anything without the skill too, and it filled the forms of a prepared run folder well. What the skill added was the record (the saved request, the gap analysis, the pinned decision), the stated assumptions and size of the work, the form check, and a reader for the plan on the other model. Three of the eight checks that failed without the skill need its tool, so the gap overstates the difference in the work itself. What the skill cost: in the first round its messages to the person ran to one and two thousand words, which led to the rule on short messages, and its opening took more than twice as long as the plain one. Each case was run once per round, so chance is not ruled out. The test sessions could not start agents themselves.
- **Not tested: a whole run from request to decision with real agents and a real person.** Nobody has yet measured whether a run with this skill ends in a better decision than a run without it.

What the live tests with real agents showed:

- **Evaluators (four sessions, two on each model, on invented data).** Each was served by the model that was requested, opened its brief and every file of its packet, and wrote a sheet that code could add up. All four handed back the same question of intent: a scale that named only its top end. The forms now ask what 0, 5 and 10 mean. The test also showed evaluators listing a shared folder before they wrote, which led to the rule that every agent has its own folder.
- **Collectors (three sessions, two on Opus 5.5 and one on Fable 5.2, each on one invented source file).** All 22 finds passed the data gate: every quote was in its stored source word for word. One find was flagged, because the collector had added up figures itself. The trace check showed for each collector the requested model, the printed prompt and nothing more, and no path outside its own folder and its brief. Each handed back gaps, and one a question of intent.
- **Analyst, verifier and reviser (step 5, on the collectors' 22 finds).** An analyst on Fable 5.2 wrote 13 graded claims, and the form check found every quote in its stored source word for word. A verifier on Opus 5.5 opened every source the claims cite and found one claim overstated: its headline said that two sources showed the same thing, and one of them could not show it. The gate then failed, as it should, until a fresh analyst had narrowed that claim and written what changed and what stays in dispute. After that the gate passed, and the trace check showed for all three agents the requested model and the printed prompt and nothing more. The revised wording itself went forward unread by a verifier, which is what one round of review means. The analyst and the reviser each took about a quarter of an hour, the verifier about a minute: one observation, with no effort level set for any of the three.

## Limits

- No source shows that the method as a whole improves a research-and-decision workflow. It is assembled from findings on its parts.
- A passed check says that a record is in order. It does not say that the work is good. `record.md` lists what each check cannot see.
- The method costs agent runs. For familiar, urgent or low-stakes work the fast path, or no run at all, is the better choice.
- Whether strong models gain from written procedures at all is contested. The floors are aimed at what gets skipped, not at teaching a model how to think.
- The readers and evaluators in the research behind the method were language models, not people.
