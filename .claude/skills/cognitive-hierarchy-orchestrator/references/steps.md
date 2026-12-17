# Steps 2 to 11

Read the part for a step when you reach it. Step 1 is in `direction.md`.

Contents:
- How every agent is started
- Step 2: Plan the search
- Step 3: Collect
- Step 4: Process
- Step 5: Analyse and verify
- Step 6: Frame the problem
- Step 7: Generate options
- Step 8: Build and test
- Step 9: Process results
- Step 10: Evaluate
- Step 11: Decide
- The loops back
- The budget

In the commands, `loop` stands for `python3 -I <skill folder>/scripts/loop.py` and `<run>` for the run folder.

Each step says what the **floor** is: the parts that code checks, because a step that skips one of them tends to look fine and be wrong. Beyond the floor the method is yours. Choose it for the brief in front of you, and write it into the plan's `method` field, so that the plan reader and the person can see why you did it this way.

## How every agent is started

There are two ways to build a brief. Both write the brief to `raw/briefs/<label>.md`, make the agent's own folder `raw/work/<label>/`, record the start, and print the model and the prompt.

```bash
# from an entry of one of your plans (collectors, generators, the screener, builders, evaluators)
loop brief <run> --plan search --entry T1 --effort medium

# from a task you write yourself (challengers, the plan reader, analyst, verifier, readers, testers)
loop brief <run> --label analyst --role analyst --step 5 --model fable --effort high --task raw/05-analyse/task-analyst.md
```

Then:

1. Start a fresh agent with your harness's agent tool, on the model the tool printed, at the effort it printed if the harness lets you set one. Use a general-purpose agent that starts empty. Do not use a fork or a continuation of yourself: it would carry your context, and the fresh window is the point.
2. Give it exactly the prompt the tool printed, and nothing more. Everything the agent needs is in its brief file. If you want to tell it something else, it belongs in the task, where the record shows it.
3. Start agents whose tasks do not depend on each other together, and let them run in the background.
4. When an agent returns: `loop back <run> <label>`. Its closing message is a cover note. Read it for what it hands back: a question, a gap, or assumptions. Its work is in its folder.
5. If an agent dies or returns nothing usable: `loop back <run> <label> --lost "why"`. Its work then does not count. To redo the task, build a new brief with `--label <label>-r2`.

A free task file should say what the agent is to find out or produce and why, and give the absolute paths of the files it needs to read. Write it the way you would brief a capable colleague who has not been in the room: the goal, what is already known, what makes the task hard, and the limits. Do not script the steps.

When a hand-back holds a question:
- **of fact**: it goes back to collection as a new task, with the gap written into it.
- **of intent**: it goes to the person. If the work can go on without the answer, keep it for the next gate. If it cannot, stop and ask now.

## Step 2: Plan the search

You write the plan, because you hold the understanding. A reader on the other model checks it before anything is built on it.

**Floor** (`loop check <run> search`):
1. Every question of the brief has at least one task.
2. Every task says what a useful find looks like, where to look, and when to stop.
3. The plan names one task that it is tried on first.

**What to do**

1. Reread the pinned brief. Then fill `raw/02-search/search-plan.json`.
2. Break each question into tasks that one collector can finish in one window. A good task has one objective, names the first places to look, and says what would count against the expected answer as clearly as what would count for it. A stop rule is a number of finds or of searches, or a statement of what makes more searching pointless.
3. Design the variety. Collectors with different tasks, different sources and different models find different things. Two collectors with the same task find the same things twice. For a question that the decision turns on, set `"critical": true` and give it a second task on the other model that comes at it from another side: a different kind of source, or the case against.
4. Give each task its model: Opus 5.5 unless you have a reason. See `models.md`.
5. `loop check <run> search`, and repair what fails.
6. Start the plan reader on the model you are not running on, with a task that names the plan file. Take its points on their merits, revise, and run the check again. The tool builds briefs only from a plan whose last check passed in its current version.

Size the plan to the budget, and say in `method` what you left out and why. A plan that covers every question thinly is usually worse than one that covers the critical ones well and names the rest as open.

## Step 3: Collect

Collectors work apart, each in its own folder. They store every source as fetched, and they write finds that quote it exactly.

1. Start the try-out task first: `loop brief <run> --plan search --entry <try-out task>`. The tool refuses the other tasks until this one is back.
2. When it is back, run `loop process <run> 4` and look at what came in. It will report the other tasks as missing. That is expected. What you are looking for: are the finds in a form the gate lets in, are they about the question, did the stop rule work? If not, the fault is usually in the plan. Repair it, check it again, and only then start the rest.
3. Start the other tasks together.
4. `loop trace <run> 3` when they are all back.

Do not read the sources yourself to help. Do not pass one collector's finds to another: independence is what makes two finds worth more than one.

## Step 4: Process

Code runs the two lower gates: `loop process <run> 4`.

- **Data gate.** A find is let in only if it carries its source and date and its quote is in the stored source word for word. A find that fails is SENT BACK: it is not entered, and nobody repairs it by hand. Figures in a collector's own wording that the source does not show are flagged for the verifier.
- **Information gate.** Code builds `checked/evidence.tsv` from the finds that passed, so every row traces back to a stored source.

Read the report:
- **SENT BACK** lines: the gate did its work. If the lost find matters, ask again. If not, leave it.
- **open gap**: a question with no accepted find. Either ask again, with a fresh collector whose task says what was tried and what is missing, or carry the gap forward and show it to the person at step 6 as open. Finding nothing is a result. A gap that is hidden is not.
- **FAIL**: a task handed in no sheet. Start it again under a new label.

To ask again, add a task to the plan, run the check, and build its brief. The plan grows. It is not rewritten.

## Step 5: Analyse and verify

An analyst turns the table into graded claims. A verifier on the other model checks every claim against its sources. Code checks the quotes and the grades, and that every claim received a verdict. This is the knowledge gate.

1. **Analyst**, on Fable 5.2. The task names `checked/evidence.tsv` by its full path. Output: `raw/work/<label>/claims.md`.
2. `loop check <run> claims`: every quote under a claim is in its stored source word for word, and no claim is graded above what it cites. If this fails, start a fresh analyst whose task includes the check's report. Do not correct the file yourself.
3. **Verifier**, on Opus 5.5. The task names the claims file and the evidence table. Output: `verification.md`, with one verdict line per claim: holds, overstated, or not supported.
4. `loop gate <run> knowledge`. It passes when a verifier on a different model has handed back, every claim has a verdict, and every claim that the verifier contested is taken up in the claims file under "## What the review changed".
5. If claims were contested: start a fresh agent in the analyst role, whose task names the draft and the verifier's report. It revises, keeps the ids, and adds that section. Run the gate again. The gate reads the latest analyst's file.
6. `loop trace <run> 5`. With transcripts, it shows whether the verifier opened every source that the claims cite.

One round of review, then the person. A dispute between analyst and verifier that the sources do not settle goes forward as a dispute. Do not start a second verifier to break the tie.

On a pass the claims are copied to `checked/claims.md`. "Checked" is a status. It is not proof: a claim graded "thin" is still thin.

Why this step gets two agents and a gate: a first draft of claims tends to overstate in the direction its author expects. In the research behind this method, six of thirteen first headlines did. The starting frame in the brief names the expected direction, so that the analyst and the verifier can watch for it.

## Step 6: Frame the problem

The person frames. Agents prepare and challenge. This is the top of the first diamond: knowledge becomes understanding only when judgment is applied to it, and the judgment that counts is the person's.

1. **Two readings.** Start two readers, one on each model. Give one the task "the reading the evidence most directly suggests", and the other "the strongest reading that differs from it". Each task names `checked/claims.md`. Two readings exist so that the person has a choice to make instead of an answer to accept.
2. **Analyse the gaps again**, on the same form as in step 1, now against the claims. What the research found often makes a new question of understanding visible: a limit nobody mentioned, two purposes that pull apart, a risk the person has not yet weighed.
3. **Show the person**, in this order: the claims that matter most, with their grades. The open gaps and the disputes. The two readings side by side, and what each would mean for the choice of criteria. Your questions, five at most. Then ask them to choose, blend or write the frame, and to give the criteria. End your turn.
4. **Criteria.** The person gives:
   - what an option must pass, and how one can tell;
   - what is scored, with a weight for each;
   - for each scored criterion, what the bottom, the middle and the top of the scale mean. A scale with one end defined makes every evaluator invent the other.
   Offer a draft drawn from the readings if that helps, marked as a draft. The weights are the person's values in numbers. Do not set them yourself.
5. **Write the frame** on the form `raw/06-frame/frame.md`. Keep the line forms `- M1. ...` and `- C1 [weight 3]. ...`: the tool reads criteria and weights from them and holds the test plan and the scoring plan to them.
6. **Have the frame challenged** by an agent on the model you are not running on. Show the person the points that only they can settle.
7. **Pin**: `loop said <run> 6-frame <file with their words>`, then `loop pin <run> 2 raw/06-frame/frame.md`.

If the claims show that the brief asked the wrong questions, say so. The person can then change Part 1, and the run goes back to step 2 with what it has learned.

## Step 7: Generate options

The second diamond opens. The risk here is sameness: agents on one model with one context produce variations of one idea, and rounds of refinement narrow them further.

**Floor** (`loop check <run> options`, then `loop check <run> screen`):
1. The directions are set before anyone generates, and they are spread on purpose.
2. Each generator gets a different direction. There are no rounds of refinement and no keep-or-discard before the screen.
3. Every option is screened on five tests: feasible, acceptable, suitable, complete, distinct.

**What to do**

1. Fill `raw/07-options/options-plan.json`. Take the directions from the tensions in the frame: what the solution must keep against what it may give up. Say in `spread` along what they differ. Three to five directions suit most runs. Consider a direction for the smallest possible change, so that the options are compared with something modest.
2. Give the generators both models in turn.
3. `loop check <run> options`, then build and start all generator briefs together: `loop brief <run> --plan options --entry gen-1`, and so on.
4. When all are back, start the screener: `loop brief <run> --plan options --entry screener`. It sees every option and is not told who wrote which.
5. `loop check <run> screen`, then `loop trace <run> 7`.

An option is out when it fails one of the five tests, and only then. Keep the reasons: the person sees at step 11 what was screened out and why, and can bring an option back.

If fewer than two options pass, there is nothing to compare. Add new directions and generators to the plan and go again, or take "no option fits" to the person.

An option that failed only "complete" can be given once to a fresh generator, as a new entry in the plan whose direction names what was missing.

## Step 8: Build and test

Each surviving option is built as far as the test needs, by one builder who owns it from start to finish. The test is fixed before any result exists.

**Floor** (`loop check <run> test`, `loop check <run> tryout`, and the comparison at step 9):
1. Measures and analysis are fixed before results.
2. The test is tried on a known case that it must fail.
3. What ran is compared with what was planned.

**What to do**

1. Fill `raw/08-test/test-plan.json`. Tie each measure to a criterion of the pinned frame. For a criterion that cannot be measured, say why under `not_measured`: the evaluators and the person will see it. Fix under `analysis` how results become the comparison, and under `runs` what is run for each option.
2. "Build" means the least that lets the measures be taken: a prototype, a draft, a worked example, a calculation, a walk-through of named scenarios. Say in `method` which, and why it can tell a good option from a poor one.
3. Give every builder the same model, so that a difference between results comes from the options. Give each builder one option, with the path of its description.
4. `loop check <run> test`.
5. **Try-out.** Start a tester with a task that says: run this measure on this known case. The known case is one whose right result you know, such as a deliberately poor option or the present state. It writes `tryout.jsonl`. Then `loop check <run> tryout`. A test that cannot fail tells you nothing, and you find that out here for the cost of one agent.
6. Build and start the builders' briefs together: `loop brief <run> --plan test --entry build-1`, and so on. The tool refuses them until the screen, the test plan and the try-out have passed.
7. Where a measure needs someone who did not build the option, start testers with free tasks, in the same way for every option.
8. `loop trace <run> 8`.

A builder that cannot run a measure as planned writes down why. It does not bend the measure. That departure then shows at step 9.

## Step 9: Process results

Code again: `loop process <run> 9`.

- **Data gate.** A result is let in only if its value is on the quoted line of a stored output.
- **Comparison.** Code builds `checked/comparison.tsv` and compares what was reported with what the plan said would be run. A planned measure without a result, and without a stated reason, fails the step. A stated reason enters the table as "not run".

For a missing result, start a tester or a fresh builder for it. Do not fill it in.

## Step 10: Evaluate

Evaluators score against the person's criteria. They did not write the options, they do not see who did, and each sees one option only.

**Floor** (`loop check <run> scoring`, `loop check <run> packets`, `loop trace <run> 10`, `loop score <run>`):
1. Criteria and weights carry a version, are the ones the person pinned, and are fixed before any option is opened.
2. Evaluators wrote no option and see no names.
3. Every option is scored on every criterion, alone first.

**What to do**

1. Fill `raw/10-evaluate/scoring-plan.json`. Copy the criteria, weights and scales from Part 2 of the pinned brief. Give each option a blind label that says nothing. Put one seat on each model at least.
2. `loop check <run> scoring`.
3. `loop pack <run>` builds a packet for each option under its blind label: the option's description and its rows of the comparison table, with the run's own labels removed. Add what else an evaluator needs to see, such as a picture of what was built.
4. `loop check <run> packets` scans the packets for names of authors and models. If the run itself is about AI models, list the words that belong to the subject under `subject_words` in the plan, so that they are let through.
5. Build and start a brief for every seat and every option: `loop brief <run> --plan scoring --entry seat-1 --option <blind label>`. One session scores one option.
6. `loop trace <run> 10`. With transcripts, it shows whether each evaluator opened every file of its packet and nothing outside it.
7. `loop score <run>` adds up. It writes `checked/ranking.tsv` and reports for each option the mean, the spread between seats, close calls with the leader, and seats that disagree on a must-pass criterion. It also shows the totals by the evaluator's model and the model that wrote the option. A seat that favours its own model's options is a warning sign to pass on, not proof.

Do not run a second round to make the seats agree. Their disagreement is information for the person. If an evaluator hands back a question about how to read a scale, it is a question of intent: take it to step 11.

If no option passes the must-pass criteria, or the leader is weak on the criterion with the most weight, the honest result is "no option fits". Take that to the person.

## Step 11: Decide

The person decides. You prepare what they see, and an agent challenges it first.

1. **Write the decision packet** to `raw/11-decide/packet.md`. Lead with what could change the decision:
   - the frame and criteria the options were judged under, in a few lines. If the frame is provisional, say so first;
   - the ranking, with the spread between seats, the close calls and the dissent;
   - for the leading options: what each is, what the test showed, its main weakness;
   - what the test did not measure, and what was not run;
   - what was screened out, and why;
   - the claims the choice rests on, with their grades, and the gaps still open;
   - questions of intent that agents handed back.
2. **Challenge.** Start a challenger on the model you are not running on, with a task that names the packet, `checked/ranking.tsv`, `checked/comparison.tsv` and `checked/claims.md`. Add its points to the packet, unedited where they are short.
3. **Show the person** the packet and ask for the decision. They can choose an option, blend options, send the work back to reframe, or stop. You may say which option you would choose and why, after the material, marked as your view. End your turn.
4. **Record and pin.** Save their words, `loop said <run> 11-decision <file>`, write `raw/11-decide/decision.md` on its form, `loop pin <run> 3 raw/11-decide/decision.md`.
5. **Hand off.** Write `handoff.md` in the run folder on the form in `raw/11-decide/`. Run `loop trace <run> all` and `loop status <run>`, and tell the person what was decided, where the hand-off is, what stayed open, and which checks failed or could not be made.

A blend is a new option that was never built or tested. Say so in the hand-off. If the person wants it tested first, it goes back to step 8 as a new option with its own builder.

The run ends here. See "Ending at Decide" in `SKILL.md`.

## The loops back

| When | Go back to | How |
|---|---|---|
| A gap or a contradiction in what was collected | step 3 | a new task in the search plan, with the gap written into it |
| A result leaves a question open | step 8 | a tester or a new builder with the question written into its task |
| No option fits the frame | step 6 | show the person what was tried and why it fell short. They reframe or stop |
| A find, a result or a challenge shows that the frame itself is wrong | step 6 | stop what is running, and tell the person at once |

Every loop back is a fresh start: new agents with fresh windows and a task that states the gap, not a continuation with accumulated context. Every loop spends budget. Before a second loop to the same step, ask whether more of the same work can close the gap at all, or whether the gap is the finding.

## The budget

The budget is a number of agent runs. The tool counts every brief and refuses to build one when the budget is used up.

When that happens, stop and tell the person what is open and what closing it would take. If they allow more: `loop budget <run> <n>`.

Spend it where the decision turns: on the critical questions at step 3, and on building and testing at step 8. A run that ends with budget left and the critical question thinly covered has spent badly. Tell the person the count at each gate.
