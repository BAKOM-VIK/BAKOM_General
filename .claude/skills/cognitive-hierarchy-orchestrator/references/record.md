# The record: run folder, files and commands

Look things up here. You do not need to read it from start to end.

Contents:
- The run folder
- The three stores
- Commands
- What the tool refuses
- Reading a report
- File formats
- What the checks cannot see

`loop` stands for `python3 -I <skill folder>/scripts/loop.py`. A file argument can be absolute, or relative to the run folder.

## The run folder

```
<run>/
  run.json                 the run's id, title, the two models, your model, the budget
  ledger.jsonl             one line per event. Only the tool writes it
  pinned-brief.md          the person's words in three parts. Only `pin` changes it
  handoff.md               the task brief for Execute and Assess. You write it at the end
  raw/                     THE RAW LOG
    01-direction/          request, answers, confirmation, gap analysis, brief draft, your task files
    02-search/             search-plan.json, your task files
    03-collect/            your notes on what came back, if you keep any
    05-analyse/            your task files
    06-frame/              frame.md, the person's words, your task files
    07-options/            options-plan.json
    08-test/               test-plan.json
    10-evaluate/           scoring-plan.json
      packets/<blind>/     what one evaluator sees of one option
    11-decide/             packet.md, decision.md, the person's words
    briefs/<label>.md      every agent's brief, exactly as it was given
    work/<label>/          every agent's own folder: all of its output, and nothing else
    pins/                  earlier versions of the pinned brief's parts, kept when replaced
  checked/                 THE CHECKED ENTRIES
    evidence.tsv           step 4: finds that passed the data gate
    claims.md              step 5: claims that passed the knowledge gate
    comparison.tsv         step 9: results that passed the data gate, set against the plan
    ranking.tsv            step 10: totals, spread and close calls
```

There are no folders for steps 4 and 9: code does them, and their output goes to `checked/`.

A label names one agent run. Plans give the labels: the task id for a collector (`T1`), the generator's id (`gen-1`), `screener`, the builder's id (`build-1`), and `<seat>--<blind label>` for an evaluator session. For agents with free tasks you choose it (`challenge-brief`, `analyst`, `verifier`). A label is used once. A second try gets a new one: `T1-r2`.

## The three stores

- **Pinned brief.** The person's words, and what the person confirmed. Short. Every agent's brief carries it word for word.
- **Raw log**, `raw/`. Everything as it was produced: plans, task files, briefs, the agents' output, stored sources. It is added to and never edited. A correction is a new file or a new label, so that the record shows both.
- **Checked entries**, `checked/`. Only the gates write here. If you find yourself editing a file in `checked/`, stop: the fix belongs upstream, and then the gate runs again.

Agents read the pinned brief (it is inside their brief) and whatever their task names. Tasks for analysis, readings and challenges should name files in `checked/`. Raw output of other agents is named only where the role needs it: the verifier gets the claims draft, the screener the options, a builder its option.

## Commands

| Command | What it does |
|---|---|
| `loop new <run> --title T [--orchestrator-model M] [--budget N]` | Sets up the run folder and copies the forms into it. The folder must be new or empty. `M` is `fable`, `opus` or a full model id such as `claude-fable-5-2`. `N` is the number of agent runs allowed. Both can be set or changed later. |
| `loop said <run> <gate> <file>` | Records that the person's words for a gate are saved in the file. Gates: `1-request`, `1-answers`, `1-confirm`, `6-frame`, `11-decision`, `other`. |
| `loop pin <run> <1\|2\|3> <file>` | Puts the file's text into that part of the pinned brief. Needs new words from the person: `1-confirm` for part 1, `6-frame` for part 2, `11-decision` for part 3. |
| `loop brief <run> --plan P --entry ID [--option BLIND] [--effort E] [--label L]` | Builds one agent's brief from a plan entry. `P` is `search`, `options`, `test` or `scoring`. `--entry screener` builds the screener's brief from the options plan. `--option` is needed for `scoring`. |
| `loop brief <run> --label L --role R --step N --model M --task FILE [--effort E] [--pin-parts 1,2]` | Builds one agent's brief from a task you wrote. Roles: analyst, builder, challenger, collector, evaluator, generator, plan-reader, reader, screener, tester, verifier. |
| `loop back <run> <label> [--file F]` | Records that the agent handed back. With `--file`, a copy of its closing message is kept as `handback.md` in its folder. |
| `loop back <run> <label> --lost "why"` | Records that the agent was lost. Its work is not read by anything. |
| `loop budget <run> <n>` | Sets the number of agent runs the person allows. |
| `loop orchestrator <run> <model>` | Records which model your session runs on, if `new` did not, or if it changed. |
| `loop check <run> <form>` | Form check. Forms: `search`, `options`, `screen`, `test`, `tryout`, `scoring`, `packets`, `claims`. |
| `loop process <run> 4` | Data gate on the collectors' finds, then builds `checked/evidence.tsv`. |
| `loop process <run> 9` | Data gate on the builders' and testers' results, then builds `checked/comparison.tsv` and compares it with the test plan. |
| `loop gate <run> knowledge` | The code part of the knowledge gate. On a pass it copies the claims to `checked/claims.md`. |
| `loop pack <run>` | Builds the evaluators' packets under the blind labels. It leaves a packet that is already there as it is. |
| `loop trace <run> <step\|all> [--transcripts auto\|none\|DIR]` | Checks what was done against the plans and the ledger, and against the agents' transcripts where it finds them. |
| `loop score <run>` | Adds up the evaluators' sheets and writes `checked/ranking.tsv`. |
| `loop status <run>` | Where the run stands: pins, the person's words on record, agents per step, budget, the last verdict of every check. |

Every check, gate, trace and score writes its verdict to the ledger, so `status` shows the state of the run after a reset of your context.

Two more scripts sit beside the tool:

- `python3 -I <skill folder>/scripts/selftest.py <empty folder>` drives the tool through a whole hand-made run and checks every verdict, including the cases that must fail. Run it if the tool behaves oddly, or after a change to it.
- `python3 -I <skill folder>/scripts/example_run.py <new folder> decide` builds an example run with invented data, through steps 1 to 10. With `brief` in place of `decide` it stops after step 1. Use it to see what a filled plan, a finds sheet or a claims file looks like. Do not copy its content into a real run.

## What the tool refuses

These rules are built into the commands, so that they cannot be skipped by accident or under pressure. A refusal says what is missing.

| The tool refuses | Until |
|---|---|
| any brief | the person's answer is on record (`said <run> 1-answers`) |
| a brief for step 2 or later | part 1 is pinned |
| a brief for step 7 or later | part 2 is pinned |
| a brief for a step after 11 | never: the run ends at Decide |
| any brief, when the budget is used up | the person allows more (`budget`) |
| a brief from the search plan | `check search` has passed on the plan as it stands |
| a search task other than the try-out task | the try-out task has handed back |
| a brief from the options plan | `check options` has passed on the plan as it stands |
| the screener's brief | every generator's option is there |
| a brief from the test plan | `check screen`, `check test` and `check tryout` have passed |
| a brief from the scoring plan | `check scoring` and `check packets` have passed, on the plan and the packets as they stand |
| a label that was used before | never: use a new label |
| a second `back` for one label | never: the record is added to |
| `pin` | new words of the person for that gate are on record |
| `pin` of a text with no line marked `>` | the person's words are quoted in it |
| `pin` of a text whose `>` lines are not in the person's saved words | they are quoted exactly. Join two passages with `[…]` |
| `score` | `check scoring` has passed on the plan as it stands |

A plan that you change after its check has to be checked again. That is intended: the check belongs to a version.

## What the trace checks

`trace` compares what was done with what the plans and the ledger say should have been done. Run it at the end of every step that started agents, and `trace <run> all` before step 11.

From the ledger, for the step:

- the person answered before any agent was started, and the direction was pinned before work on it began (step 1)
- every agent that was started has handed back, or is recorded as lost
- a challenger or plan reader is on a different model from yours, since you wrote what it checks (NOT CHECKED while your model is not on record). The verifier's model is compared with the analyst's by `gate knowledge`
- the plan passed its form check before the agents built on it started
- every task of the search plan went to a collector, and the try-out task came back before the others started (step 3)
- the generators' tasks differ, no generator was handed another's output, and each left an option (step 7)
- every seat was given every option, one per session, on the packets that were checked (step 10)
- an analyst wrote the claims and a separate verifier checked them (step 5)

From each agent's transcript, where one is found:

- it was served by the model that was requested
- it was given the printed prompt and nothing more
- it opened its brief
- if its role works apart from the others, it named nothing in the run folder beyond its own folder and what its brief names
- it opened every file its role has to read: every file of its packet for an evaluator, every option for the screener, every source that the claims cite for the verifier

A step with no transcripts gets NOT CHECKED for these five. A step where the ledger records a start and no transcript carries the task's ID fails.

## Reading a report

Every check prints one line per part:

- **PASS**: the part is there.
- **FAIL**: it is not. Repair the cause, then run the check again. The command exits with code 1.
- **NOT CHECKED**: code could not see enough to tell. This is not a pass. Say so when you report.
- **SENT BACK**: an item that a gate did not let in. The gate did its work, and the step does not fail for it. Decide whether the item matters enough to ask again.
- **NOTE**: something to know or to pass on, such as an open gap, a duplicate that was dropped, or a departure from the test plan.

If the tool prints "could not read a file as its form expects", a file does not have the form the tool needs. Compare it with its form in `assets/forms/` and with the formats below. Nothing was entered.

## File formats

### The pinned brief, and what code reads from it

Code reads three kinds of line, so keep their form:

- questions in part 1: `  - Q1. How much of the report is read today?`
- must-pass criteria in part 2: `- M1. No new tool to install | how to tell: ...`
- scored criteria in part 2: `- C1 [weight 3]. Reach | scale 0 to 10: ...`

The person's own words go on lines that start with `>`. `pin` compares every such block with the files recorded by `said`, ignoring case, spacing and the style of quotation marks. Do not tidy the person's words, and do not put your own words on a `>` line.

### Plans

The four plans are JSON, on the forms in `assets/forms/`. A field that still holds `<...>` counts as empty. Each plan has a `method` field: how the floor is met for this brief, and what you chose beyond it.

### A collector's finds: `raw/work/<label>/finds.jsonl`

One line of JSON per find:

```json
{"id": "T1-1", "question": "Q1", "source": "survey.txt", "where": "https://... or a path", "source_date": "2026-11-03", "retrieved": "2026-12-17", "kind": "data", "quote": "words copied exactly […] from the stored source", "reports": "what the source reports, in the collector's words", "bearing": "against", "note": ""}
```

`source` names a file in the collector's `sources/` folder. The data gate needs id, question, source, where, source_date, retrieved, quote and reports. A collector that found nothing writes `{"id": "T1-0", "question": "Q1", "none": true, "searched": "..."}`.

### The evidence table: `checked/evidence.tsv`

Columns: id, question, source (the path of the stored file, from the run folder), source_date, kind, bearing, reports, quote, flags.

### Claims: `raw/work/<analyst>/claims.md`, then `checked/claims.md`

```
## K1. The claim, in one or two sentences.
Grade: supported
- [T1-2] «words copied exactly from that find's stored source»
- [T2-4] «...» (a note)
Against, or conditions:
- [T2-2] «...»

## Open gaps
...
```

Grades and what code holds them to: well supported needs three sources under the claim, supported needs two, thin and mixed need none. Code counts sources by their text, so one source stored by two collectors counts once.

A revised file ends with `## What the review changed`, naming every claim the verifier contested.

### The verifier's report: `raw/work/<verifier>/verification.md`

One verdict line per claim, at the start of its part: `K1: holds`, `K2: overstated` or `K3: not supported`. The gate needs a verdict for every claim in the file.

### The screening table: `raw/work/<screener>/screen.tsv`

Tab separated, with this header: option, generator, name, feasible, acceptable, suitable, complete, distinct, verdict, reason. Each test is `pass` or `fail`. The verdict is `keep` or `out`, and it is `out` exactly when a test fails. A fail needs its reason.

If you screen yourself because the plan names no screener, write the same table to `raw/07-options/screen.tsv`.

### Results: `raw/work/<builder or tester>/results.jsonl`

```json
{"id": "build-1-1", "option": "O1", "measure": "T1", "value": "7", "unit": "of 9", "evidence": "walkthrough.txt", "quote": "the exact line of the stored output that shows the value", "note": ""}
```

`evidence` names a file in the agent's `evidence/` folder. A measure that could not be run: `{"id": "build-2-2", "option": "O2", "measure": "T2", "missing": true, "why": "..."}`.

### The try-out: `raw/work/<tester>/tryout.jsonl`

```json
{"case": "the present mail, as it is", "measure": "T1", "expected": "fail", "result": "fail", "value": "3 of 9"}
```

The check needs one line where a known case was expected to fail and did, on the measure the plan names, and no line where the result differs from what was expected. Where the measure is a script that you can run yourself, you may write the same lines to `raw/08-test/tryout.jsonl`.

### The comparison table: `checked/comparison.tsv`

Columns: option, measure, criterion, value, unit, note, id, evidence, flags. A planned measure that was not run, with a stated reason, appears with the value `not run`.

### An evaluator's sheet: `raw/work/<seat>--<blind>/sheet.tsv`

Tab separated, with this header: evaluator, version, option, criterion, score, reason. One row per criterion: `pass` or `fail` for a must-pass criterion, a number on the scale for a scored one. Every row needs a reason.

### The ranking: `checked/ranking.tsv`

Columns: rank, option, blind, must_pass, mean_total, of, spread_between_seats, close_call_with_leader, and one total per seat. An option that every seat fails on every must-pass criterion ranks last. Where seats disagree, the must_pass column says `split`, with the seats.

## What the checks cannot see

Pass these limits on when they matter. A check that passes says that a record is in order. It does not say that the work is good.

- **Opening is not reading.** The trace check knows that an agent named a file in a tool call. It cannot know what the agent took from it.
- **The trace sees full paths only.** It finds a file in an agent's tool calls by the run folder's full path. A file reached by a relative path or a wildcard can be missed, and a path that is named without being opened is counted. That is why a FAIL there says "look at what the call did".
- **Transcripts.** By default the trace looks where Claude Code keeps the transcripts of its subagents. In another harness, pass `--transcripts <folder>` if it keeps them, and expect NOT CHECKED if it does not. Without transcripts, the served model, the prompt and the files opened all rest on the ledger alone.
- **Quotes.** A quote passes when its words are in the stored source, ignoring case, spacing, the style of quotation marks and dashes, and formatting marks. Whether the quote is fair to its context is the verifier's question.
- **Figures.** The data gate flags a figure in a collector's own wording that the stored source does not show. A sum the collector worked out is flagged too. A flag asks the verifier to look. It is not a fault.
- **Independence.** Code counts sources by their text. Whether two sources are one study told twice is the verifier's call.
- **Blindness.** The packets check scans text for the run's labels and for model names. It cannot see an author who shows in the style or the content, and it does not scan pictures. Look at those yourself.
- **The pinned brief.** `pin` makes sure that the quoted lines are the person's words. It cannot tell whether the rest of the text says what the person meant. That is what the challenge and the person's confirmation are for.
- **Effort.** The ledger records the effort you asked for. Nothing shows what ran.
- **You.** The tool records what you tell it. It cannot see a message to the person that it was never told about, or work you did yourself instead of an agent. The record is only as honest as its keeper.
