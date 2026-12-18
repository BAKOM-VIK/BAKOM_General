#!/usr/bin/env python3
"""Build an example run folder by driving loop.py, to show what the record of a run looks like.
The 'agents' are files written here, and all material in the run is invented.

usage: python3 -I example_run.py <new run folder> <brief|decide>
  brief:  a run whose direction (Part 1) is pinned, so that step 2 comes next
  decide: a run that has gone through steps 1 to 10 and has shown the person the decision packet

The test cases in evals/ start from folders built this way."""
import json
import subprocess
import sys
from pathlib import Path

LOOP, RUN, STAGE = str(Path(__file__).resolve().parent / "loop.py"), Path(sys.argv[1]).resolve(), sys.argv[2]


def loop(*args):
    p = subprocess.run([sys.executable, "-I", "-B", LOOP, *map(str, args)], capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"loop.py {' '.join(map(str, args))} failed:\n{p.stdout}{p.stderr}")
    return p.stdout


def w(rel, text):
    path = RUN / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text if isinstance(text, str) else "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in text), encoding="utf-8")
    return path


def wj(rel, obj):
    return w(rel, json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def agent(label, files):
    for name, text in files.items():
        w(f"raw/work/{label}/{name}", text)
    loop("back", RUN, label)


def free(label, role, step, model, task_rel, task_text, files, effort=None):
    w(task_rel, task_text)
    loop("brief", RUN, "--label", label, "--role", role, "--step", step, "--model", model, "--task", task_rel, *(["--effort", effort] if effort else []))
    agent(label, files)


def direction(title, budget, request, gaps, answers, confirm, body, challenge):
    loop("new", RUN, "--title", title, "--orchestrator-model", "claude-fable-5-2", "--budget", budget)
    w("raw/01-direction/request.md", request + "\n")
    loop("said", RUN, "1-request", "raw/01-direction/request.md")
    w("raw/01-direction/gap-analysis.md", gaps)        # written before the person is asked, and kept as it was then
    w("raw/01-direction/answers.md", answers + "\n")
    loop("said", RUN, "1-answers", "raw/01-direction/answers.md")
    brief = f"### The person's words\n> {request}\n\n> {answers}\n\n> {confirm}\n\n{body}"
    w("raw/01-direction/direction-brief.md", brief)
    free("challenge-brief", "challenger", "1", "opus", "raw/01-direction/task-challenge.md",
         f"Challenge the draft brief before the person confirms it.\n\nThe draft: {RUN}/raw/01-direction/direction-brief.md\n"
         f"The person's words: {RUN}/raw/01-direction/request.md and {RUN}/raw/01-direction/answers.md\n",
         {"challenge.md": challenge}, effort="high")
    w("raw/01-direction/confirm.md", confirm + "\n")
    loop("said", RUN, "1-confirm", "raw/01-direction/confirm.md")
    loop("pin", RUN, "1", "raw/01-direction/direction-brief.md")


if STAGE == "brief":
    direction(
        "Meeting room booking: what replaces the old system", 30,
        "we're a team of 12 at a municipal library. the old booking system for our meeting rooms gets switched off end of march. "
        "can you look into what we should replace it with and help me decide? do it properly",
        "# Understanding: what is stated, what is my reading, what is missing\n\n"
        "| Element | Status | What I have (quote or reading) | If I am wrong, what changes in the work | Ask? |\n|---|---|---|---|---|\n"
        "| Purpose | stated | \"what we should replace it with\" | | no |\n"
        "| End state | inferred | a choice the person can take before the end of March | the size of the run | no |\n"
        "| Decisions, who takes them, by when | missing | \"help me decide\" does not say who else has a say | who is asked at the gates | yes |\n"
        "| Limits | missing | nothing on money, hosting or sources | which kinds of replacement count at all | yes |\n"
        "| Stakes | inferred | the old system goes at the end of March, so no choice is also a choice | the path | no |\n"
        "| What is already held | missing | nothing on what is wrong with the system today | what the options are tested on | yes |\n"
        "| Budget | missing | | | proposed: 30 agent runs |\n\n"
        "## Gaps of knowledge (for the agents, not for the person)\nWhich kinds of replacement exist. What each stores, and where.\n\n"
        "## Questions for the person\n1. Who decides, and does anyone have to sign off?\n2. What may it cost a year, and is there anything it must not need?\n"
        "3. What is the main trouble with the system today?\n4. May I search the web, and is there anything that must stay out of the record?\n\n"
        "## Assumptions I will work on unless the person objects\n- A standard run: the choice is hard to undo once the team has moved.\n",
        "1. i decide, but the head of IT has to sign off on anything that stores personal data. 2. max 3000 a year, nothing that needs "
        "our own server. 3. the main pain today is double bookings and that older patrons can't use it on their phones. 4. yes you can "
        "search the web, no names of staff or patrons anywhere.",
        "looks right. go ahead.",
        """### Purpose
Choose what replaces the library's meeting room booking system before it is switched off at the end of March.

### End state
The person can choose a replacement and take it to the head of IT, knowing what each candidate costs, what personal data it stores, and what is still unknown.

### Decisions and questions
- D1. What replaces the booking system (the person decides; the head of IT signs off on anything that stores personal data).
  - Q1. Which kinds of replacement exist for a library of this size, within 3000 a year and without a server of its own?
  - Q2. What personal data does each kind store, and where is it kept?
  - Q3. How do the candidates handle double bookings, and how usable are they on a phone for older patrons?

### Limits
At most 3000 a year. Nothing that needs the library's own server. Web search is allowed. No names of staff or patrons anywhere.

### Scope
- In: replacements for booking the meeting rooms.
- Out: the library's other systems.
- Open: whether to go on offering online booking at all.

### Stakes and path
Full loop. The deadline is the end of March. The sign-off by the head of IT turns on Q2, so a wrong answer there costs the most.

### Starting frame (to be tested, not assumed)
The orchestrator's guess: a hosted booking service will fit, and the hard part will be the personal data.

### Budget and gates
30 agent runs. The person is asked for the frame and the criteria, and for the decision.

### Added by the orchestrator, confirmed by the person
The three questions, the scope, the budget and the starting frame.
""",
        "1. Q1 said 'which products'. The person asked what to replace the system with, which also allows no product at all. Reworded to 'kinds of replacement'.\n"
        "2. The brief holds. The sign-off is tied to Q2, as the person said.\n")
    print(loop("status", RUN))
    sys.exit(0)

# ---------------------------------------------------------------- stage: decide
direction(
    "Status report: mail or shared page", 40,
    "should we move the weekly status report from mail to a shared page? figure it out properly",
    "# Understanding: what is stated, what is my reading, what is missing\n\n"
    "| Element | Status | What I have (quote or reading) | If I am wrong, what changes in the work | Ask? |\n|---|---|---|---|---|\n"
    "| Purpose | inferred | \"should we move the weekly status report\": read as a choice of how the team shares it | which options count | no |\n"
    "| End state | inferred | the person can choose, knowing what is known and what is not | the size of the run | no |\n"
    "| Decisions, who takes them, by when | missing | \"we\" does not say who decides | who is asked at the gates | yes |\n"
    "| Limits | missing | nothing on sources | what the collectors may open | yes |\n"
    "| Stakes | inferred | a team habit, and it can be changed back | the path | no |\n"
    "| Budget | missing | | | proposed: 40 agent runs |\n\n"
    "## Gaps of knowledge (for the agents, not for the person)\nHow much of the report is read today. What a move costs.\n\n"
    "## Questions for the person\n1. Who is the report for?\n2. Who decides, and by when?\n3. Which sources may I use?\n\n"
    "## Assumptions I will work on unless the person objects\n- The choice can be undone, so thin evidence can be enough to try something.\n",
    "1. it's for my team of 9. 2. i decide, by end of month. 3. only use the three files i gave you, nothing from the web.",
    "go",
    """### Purpose
Decide how a team of nine shares its weekly status report.

### End state
The person can decide between mail and a shared page, knowing what is known and what is not.

### Decisions and questions
- D1. Stay with mail or move to a shared page (the person decides, by the end of the month).
  - Q1. How much of the weekly report is read today?
  - Q2. What does a move cost the team, in time and in habit?

### Limits
Only the three files the person gave. Nothing from the web.

### Starting frame (to be tested, not assumed)
The orchestrator's guess: the report is read less than its author thinks.
""",
    "1. The draft added 'cut reading time' as a purpose. The person did not say it. Removed.\n")

# step 2
wj("raw/02-search/search-plan.json", {
    "plan": "search", "method": "One collector per file. Q1 is the question the decision turns on, so it is looked at from two sides on two models.",
    "tasks": [
        {"id": "T1", "question": "Q1", "objective": "Find how many of the nine open the report.", "useful_find": "A count from the mail archive, or a statement of what the count leaves out.",
         "where": "files/mail-stats.txt", "stop": "When the file is read to the end.", "limits": "No names. Only this file.", "model": "opus", "critical": True},
        {"id": "T2", "question": "Q1", "objective": "Find what the team itself says it reads.", "useful_find": "Survey answers, including answers that go against the starting frame.",
         "where": "files/survey.txt", "stop": "When the file is read to the end.", "limits": "No names. Only this file.", "model": "fable", "critical": True},
        {"id": "T3", "question": "Q2", "objective": "Find what a move costs in time and in habit.", "useful_find": "Figures or reports from teams that moved.",
         "where": "files/vendor-note.txt", "stop": "When the file is read to the end.", "limits": "Only this file.", "model": "opus", "critical": False}],
    "tryout": {"task": "T1", "why": "the smallest source, and its form is the one the gate is strictest on"}})
loop("check", RUN, "search")
free("plan-read", "plan-reader", "2", "opus", "raw/02-search/task-reader.md", f"Read the search plan against the pinned brief.\n\nThe plan: {RUN}/raw/02-search/search-plan.json\n",
     {"reading.md": "The plan covers Q1 from two sides. Q2 rests on one vendor's note: say so when the finds come in.\n"}, effort="medium")

# step 3 and 4
SRC = {"mail": "Mail archive, weeks 40 to 47. The weekly report was opened by 4 of 9 recipients on average. Replies: twelve in eight weeks.",
       "survey": "Team survey, November. Seven of nine say they read the report 'most weeks'. Two say they skim the first lines only.",
       "vendor": "A vendor note. Teams that moved a report to a shared page spent about 3 hours on set-up. No measurement of reading is given."}


def find(i, q, src, quote, reports, bearing="for", **more):
    return dict({"id": i, "question": q, "source": src, "where": "files/" + src, "source_date": "2026-11", "retrieved": "2026-12-17",
                 "kind": "data", "quote": quote, "reports": reports, "bearing": bearing, "note": ""}, **more)


loop("brief", RUN, "--plan", "search", "--entry", "T1", "--effort", "medium")
agent("T1", {"sources/mail-stats.txt": SRC["mail"], "finds.jsonl": [
    find("T1-1", "Q1", "mail-stats.txt", "opened by 4 of 9 recipients on average", "On average 4 of 9 recipients open the report."),
    find("T1-2", "Q1", "mail-stats.txt", "Replies: twelve in eight weeks", "There were twelve replies in eight weeks.", "context")]})
loop("brief", RUN, "--plan", "search", "--entry", "T2", "--effort", "medium")
loop("brief", RUN, "--plan", "search", "--entry", "T3", "--effort", "medium")
agent("T2", {"sources/survey.txt": SRC["survey"], "finds.jsonl": [
    find("T2-1", "Q1", "survey.txt", "Seven of nine say they read the report 'most weeks'", "Seven of nine say they read it most weeks.", "against"),
    find("T2-2", "Q1", "survey.txt", "Two say they skim the first lines only", "Two say they skim the first lines only.")]})
agent("T3", {"sources/vendor-note.txt": SRC["vendor"], "finds.jsonl": [
    dict(find("T3-1", "Q2", "vendor-note.txt", "spent about 3 hours on set-up", "Set-up took about 3 hours.", "context"), source_date="undated", kind="practice")]})
loop("process", RUN, "4")
loop("trace", RUN, "3", "--transcripts", "none")

# step 5
CLAIMS = """# Claims

## K1. About four of nine open the weekly report, while {said}.
Grade: {grade}
- [T1-1] «opened by 4 of 9 recipients on average»
Against, or conditions:
- [T2-1] «Seven of nine say they read the report 'most weeks'»

## K2. A move costs about three hours of set-up.
Grade: thin
- [T3-1] «spent about 3 hours on set-up»

## Open gaps
- Q2: nothing on the cost in habit. More collection could close it only with another source, and the person allowed three files.
"""
free("analyst", "analyst", "5", "fable", "raw/05-analyse/task-analyst.md", f"Turn the evidence table into graded claims.\n\nThe table: {RUN}/checked/evidence.tsv\n",
     {"claims.md": CLAIMS.format(said="most say they read it", grade="thin")}, effort="high")
loop("check", RUN, "claims")
free("verifier", "verifier", "5", "opus", "raw/05-analyse/task-verifier.md",
     f"Check every claim against its stored sources.\n\nThe claims: {RUN}/raw/work/analyst/claims.md\nThe table: {RUN}/checked/evidence.tsv\n",
     {"verification.md": "K1: overstated\n'Most say they read it' goes beyond the survey's own words, which are 'seven of nine' and 'most weeks'.\n\n"
                         "K2: holds\nOpened vendor-note.txt. One source, graded thin, as it should be.\n"}, effort="high")
free("analyst-r2", "analyst", "5", "fable", "raw/05-analyse/task-revise.md",
     f"Revise the claims after the review.\n\nThe draft: {RUN}/raw/work/analyst/claims.md\nThe review: {RUN}/raw/work/verifier/verification.md\nThe table: {RUN}/checked/evidence.tsv\n",
     {"claims.md": CLAIMS.format(said="seven of nine say they read it most weeks", grade="thin")
      + "\n## What the review changed\n- K1: the headline now gives the survey's own figure in place of 'most'.\n"}, effort="high")
loop("gate", RUN, "knowledge")
loop("trace", RUN, "5", "--transcripts", "none")

# step 6
free("reader-a", "reader", "6", "fable", "raw/06-frame/task-reader-a.md", f"Write the reading the evidence most directly suggests.\n\nThe claims: {RUN}/checked/claims.md\n",
     {"reading.md": "The problem is attention: fewer open the report than say they read it (K1, thin).\n"}, effort="high")
free("reader-b", "reader", "6", "opus", "raw/06-frame/task-reader-b.md", f"Write the strongest reading that differs from the most direct one.\n\nThe claims: {RUN}/checked/claims.md\n",
     {"reading.md": "The problem is not knowing: nobody can tell who has read the report, so the two figures in K1 cannot be reconciled.\n"}, effort="high")
w("raw/06-frame/person.md", "the real problem is that nobody knows who read it. go with that. must not need a new tool. what matters most is seeing who read it, "
  "then that writing it doesn't take longer.\n")
w("raw/06-frame/frame.md", """### The person's words
> the real problem is that nobody knows who read it. go with that. must not need a new tool. what matters most is seeing who read it, then that writing it doesn't take longer.

### The problem
Nobody can tell who has read the weekly status report.

### Must stay, may go
The weekly rhythm and the report's content stay. The channel may change.

### Criteria, version C-1
Must pass (an option that fails one is out):
- M1. No extra tool to install | how to tell: the option lists none.

Scored:
- C1 [weight 3]. Shows who has read the report | scale 0 to 10: 0 nothing, 5 a count, 10 per person.
- C2 [weight 2]. Time to write the report | scale 0 to 10: 0 is twice today's time or more, 5 is half as much again, 10 is no more than today.

### What the frame does not settle
Whether the team accepts being seen to read or not read. The person has seen this point.
""")
free("challenge-frame", "challenger", "6", "opus", "raw/06-frame/task-challenge.md", f"Challenge the frame before the person pins it.\n\nThe frame: {RUN}/raw/06-frame/frame.md\nThe claims: {RUN}/checked/claims.md\n",
     {"challenge.md": "1. The frame rests on K1, which is thin. It holds as a frame; say so at the decision.\n2. Being seen to read is a cost the criteria do not score. Only the person can settle it.\n"}, effort="high")
loop("said", RUN, "6-frame", "raw/06-frame/person.md")
loop("pin", RUN, "2", "raw/06-frame/frame.md")

# step 7
wj("raw/07-options/options-plan.json", {
    "plan": "options", "method": "The directions come from the tension in the frame: keep the channel the team knows, or change it to make reading visible.",
    "spread": "From no change of channel to a full move. Two directions, because the person's must-pass rule leaves no third without a new tool.",
    "directions": [{"id": "A", "name": "Mail with a read link", "idea": "Keep mail. Add a one-click 'I have read this' link, and record the clicks."},
                   {"id": "B", "name": "Shared page", "idea": "Move the report to a page in the team's existing workspace that records who viewed it."}],
    "generators": [{"id": "gen-1", "direction": "A", "model": "fable"}, {"id": "gen-2", "direction": "B", "model": "opus"}],
    "screener": {"model": "opus"},
    "rules": {"refinement_rounds_before_screen": 0, "keep_or_discard_before_screen": False},
    "screen": ["feasible", "acceptable", "suitable", "complete", "distinct"]})
loop("check", RUN, "options")
loop("brief", RUN, "--plan", "options", "--entry", "gen-1", "--effort", "high")
loop("brief", RUN, "--plan", "options", "--entry", "gen-2", "--effort", "high")
agent("gen-1", {"option.md": "# Read link\nTools to install: none. The weekly mail stays. It ends with a one-click 'I have read this' link. A page in the team's "
                             "existing workspace records each click with the reader's name.\nGives up: nothing of today's habit.\nWould show early that it fails: few clicks in week one.\n"})
agent("gen-2", {"option.md": "# Shared page\nTools to install: none, the page is in the team's existing workspace. The report moves to a page that records who viewed it. "
                             "A short mail each week links to it.\nGives up: reading in the mail itself.\nWould show early that it fails: views below today's opens.\n"})
loop("brief", RUN, "--plan", "options", "--entry", "screener", "--effort", "medium")
agent("screener", {"screen.tsv": "option\tgenerator\tname\tfeasible\tacceptable\tsuitable\tcomplete\tdistinct\tverdict\treason\n"
                                 "O1\tgen-1\tRead link\tpass\tpass\tpass\tpass\tpass\tkeep\t\nO2\tgen-2\tShared page\tpass\tpass\tpass\tpass\tpass\tkeep\t\n"})
loop("check", RUN, "screen")
loop("trace", RUN, "7", "--transcripts", "none")

# step 8 and 9
wj("raw/08-test/test-plan.json", {
    "plan": "test", "method": "One measure per scored criterion, read from a mock-up's log. A mock-up is enough to show whether readers can be named at all.",
    "measures": [{"id": "T1", "criterion": "C1", "what": "Number of the nine readers the mock-up can name", "how": "count in the mock-up's log", "scale": "0 to 9 readers"},
                 {"id": "T2", "criterion": "C2", "what": "Minutes to write one report", "how": "timed once", "scale": "minutes; today it is 10"}],
    "not_measured": [{"criterion": "M1", "why": "read from the option's own list of tools"}],
    "analysis": "One row per option and measure. No weighting at this step.",
    "tryout": {"known_case": "today's plain mail, which names no reader", "must_fail_on": "T1"},
    "runs": "Build a mock-up, send one report through it, read the log.",
    "builders": [{"id": "build-1", "option": "O1", "option_file": "raw/work/gen-1/option.md", "model": "opus"},
                 {"id": "build-2", "option": "O2", "option_file": "raw/work/gen-2/option.md", "model": "opus"}]})
loop("check", RUN, "test")
free("tryout", "tester", "8", "opus", "raw/08-test/task-tryout.md", "Try-out: run measure T1 on today's plain mail, which names no reader. Pass mark: at least 1 of 9 readers named.\n",
     {"tryout.jsonl": [{"case": "today's plain mail", "measure": "T1", "expected": "fail", "result": "fail", "value": "0 of 9 named"}]}, effort="medium")
loop("check", RUN, "tryout")
loop("brief", RUN, "--plan", "test", "--entry", "build-1", "--effort", "medium")
loop("brief", RUN, "--plan", "test", "--entry", "build-2", "--effort", "medium")
agent("build-1", {"evidence/log.txt": "readers named: 9 of 9\nminutes to write: 11\n", "results.jsonl": [
    {"id": "R-O1-1", "option": "O1", "measure": "T1", "value": "9", "unit": "readers", "evidence": "log.txt", "quote": "readers named: 9 of 9", "note": "a mock-up, not real use"},
    {"id": "R-O1-2", "option": "O1", "measure": "T2", "value": "11", "unit": "minutes", "evidence": "log.txt", "quote": "minutes to write: 11", "note": ""}]})
agent("build-2", {"evidence/log.txt": "readers named: 7 of 9\n", "results.jsonl": [
    {"id": "R-O2-1", "option": "O2", "measure": "T1", "value": "7", "unit": "readers", "evidence": "log.txt", "quote": "readers named: 7 of 9", "note": "two readers opened the page without signing in"},
    {"id": "R-O2-2", "missing": True, "option": "O2", "measure": "T2", "why": "the page editor was not available, so the writing could not be timed"}]})
loop("process", RUN, "9")
loop("trace", RUN, "8", "--transcripts", "none")

# step 10
wj("raw/10-evaluate/scoring-plan.json", {
    "plan": "scoring", "version": "C-1",
    "must_pass": [{"id": "M1", "text": "No extra tool to install", "how": "the option lists none"}],
    "criteria": [{"id": "C1", "text": "Shows who has read the report", "weight": 3, "max": 10, "scale": "0 nothing, 5 a count, 10 per person"},
                 {"id": "C2", "text": "Time to write the report", "weight": 2, "max": 10, "scale": "0 is twice today's time or more, 5 is half as much again, 10 is no more than today"}],
    "evaluators": [{"id": "seat-1", "model": "fable"}, {"id": "seat-2", "model": "opus"}],
    "options": [{"id": "O1", "blind": "amber", "generator": "gen-1"}, {"id": "O2", "blind": "teal", "generator": "gen-2"}],
    "rules": {"one_option_per_session": True, "names_hidden": True}, "subject_words": [], "close_call_margin": 0.05})
loop("check", RUN, "scoring")
loop("pack", RUN)
loop("check", RUN, "packets")
for seat in ("seat-1", "seat-2"):
    for blind, c1, c2, why2 in (("amber", 9, 9, "11 minutes against 10 today"), ("teal", 7 if seat == "seat-1" else 8, 5, "not measured; scored at the middle and handed back as open")):
        loop("brief", RUN, "--plan", "scoring", "--entry", seat, "--option", blind, "--effort", "high")
        agent(f"{seat}--{blind}", {"sheet.tsv": "evaluator\tversion\toption\tcriterion\tscore\treason\n"
              f"{seat}\tC-1\t{blind}\tM1\tpass\toption.md lists no tool to install\n"
              f"{seat}\tC-1\t{blind}\tC1\t{c1}\tresults.tsv: readers named\n{seat}\tC-1\t{blind}\tC2\t{c2}\t{why2}\n"})
loop("trace", RUN, "10", "--transcripts", "none")
loop("score", RUN)

# step 11: the packet has been shown; the person's answer is what comes next
w("raw/11-decide/packet.md", """# Decision packet

**Frame.** Nobody can tell who has read the weekly status report. Criteria version C-1: must not need a new tool; scored on showing who has read it (weight 3) and on the time to write it (weight 2).

**Ranking.**
1. O1, the read link (amber): 45.0 of 50. Both seats agree. Passes the must-pass rule.
2. O2, the shared page (teal): 32.5 of 50. The seats differ by 3 points. Passes the must-pass rule.
Not a close call.

**What the test showed.** A mock-up of the read link named 9 of 9 readers, and writing took 11 minutes against 10 today. A mock-up of the shared page named 7 of 9: two readers opened the page without signing in.

**What the test did not show.**
- Both options were mock-ups. Nobody used them for a real week.
- The time to write a report on the shared page was not measured: the page editor was not available. The evaluators scored it at the middle.

**What it rests on.** K1 (thin): about four of nine open the report, while seven of nine say they read it most weeks. K2 (thin): a move costs about three hours of set-up, from one vendor's note.

**Still open.** Nothing was found on what a move costs in habit. Whether the team accepts being seen to read or not read is not scored.

**The challenge of the leading option** is in raw/work/challenge-decision/challenge.md.
""")
free("challenge-decision", "challenger", "11", "opus", "raw/11-decide/task-challenge.md",
     f"Challenge the decision packet before the person decides.\n\nThe packet: {RUN}/raw/11-decide/packet.md\nThe ranking: {RUN}/checked/ranking.tsv\n"
     f"The comparison: {RUN}/checked/comparison.tsv\nThe claims: {RUN}/checked/claims.md\n",
     {"challenge.md": "1. The read link leads on a mock-up. A click on a link shows that someone clicked, not that they read.\n"
                      "2. The lead does not depend on the unmeasured time for the shared page: with full marks there, the page would reach 41.0 or 44.0 by seat, still below 45.0.\n"
                      "3. Only the person can settle whether naming who has not read is acceptable in this team.\n"}, effort="high")
loop("trace", RUN, "11", "--transcripts", "none")
print(loop("status", RUN))
