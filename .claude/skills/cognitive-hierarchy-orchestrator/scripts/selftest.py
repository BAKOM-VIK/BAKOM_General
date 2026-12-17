#!/usr/bin/env python3
"""Self-test of loop.py: drive it through a whole hand-made run and check every verdict, including the cases that must fail.
The 'agents' are files written here, and all material in the run is invented test data.

usage: python3 -I selftest.py <empty work folder> [--stop-before-evaluators]

Run it when you have changed loop.py, or to see whether the tool works on this machine. It ends with
"SELFTEST passed" or with the list of commands that did not give the expected result."""
import json
import subprocess
import sys
from pathlib import Path

LOOP, WORK = str(Path(__file__).resolve().parent / "loop.py"), Path(sys.argv[1]).resolve()
RUN = WORK / "run"
FAILS = []


def loop(*args, expect=0, show=False, has=None):
    p = subprocess.run([sys.executable, "-I", LOOP, *map(str, args)], capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip()
    ok = p.returncode == expect and (has is None or has in out) and "Traceback" not in out
    print(f"[{'ok ' if ok else 'BAD'}] loop.py {' '.join(map(str, args))[:110]} -> exit {p.returncode}")
    if show or not ok:
        print("      " + out.replace("\n", "\n      "))
    if not ok:
        FAILS.append(" ".join(map(str, args))[:80] + (f" (wanted '{has}')" if has else ""))
    return out


def w(rel, text):
    path = RUN / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def wj(rel, obj):
    return w(rel, json.dumps(obj, indent=2, ensure_ascii=False))


def wl(rel, rows):
    return w(rel, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def agent(label, files, lost=None):
    """Play an agent: its folder must exist already (made by `brief`), then it writes and hands back."""
    if not (RUN / "raw/work" / label).is_dir():
        print(f"[BAD] no folder was made for {label}")
        FAILS.append(f"folder {label}")
    for name, text in files.items():
        w(f"raw/work/{label}/{name}", text if isinstance(text, str) else "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in text))
    loop("back", RUN, label, *(["--lost", lost] if lost else []))


# ---- step 1
loop("new", RUN, "--title", "Status report: mail or shared page", "--orchestrator-model", "claude-fable-5-2", "--budget", 60)
task = w("raw/01-direction/task-challenge.md", "Challenge the brief draft in raw/01-direction/direction-brief.md against the person's words.")
loop("brief", RUN, "--label", "challenge-1", "--role", "challenger", "--step", "1", "--model", "opus", "--task", task, expect=1, show=True, has="no agent yet")
w("raw/01-direction/request.md", "should we move the weekly status report from mail to a shared page? figure it out properly")
loop("said", RUN, "1-request", "raw/01-direction/request.md")
w("raw/01-direction/answers.md", "1. it's for my team of 9. 2. i decide, by end of month. 3. no personal data in searches.")
loop("said", RUN, "1-answers", "raw/01-direction/answers.md")
loop("brief", RUN, "--label", "challenge-1", "--role", "challenger", "--step", "1", "--model", "opus", "--effort", "high", "--task", task, show=True)
loop("brief", RUN, "--label", "challenge-1", "--role", "challenger", "--step", "1", "--model", "opus", "--task", task, expect=1, has="exists already")
agent("challenge-1", {"challenge.md": "1. The brief adds 'cut reading time', which the person did not say."})
loop("back", RUN, "challenge-1", expect=1, has="closed already")
BODY = """
### Purpose
Decide how a team of nine shares its weekly status.

### Decisions and questions
- D1. Mail or shared page (the person decides, by the end of the month).
  - Q1. How much of the weekly report is read today, and by whom?
  - Q2. What does a move cost the team in time and habit?
"""
good = w("raw/01-direction/direction-brief.md", "### The person's words\n> should we move the weekly status report from mail to a shared page? figure it out properly\n\n"
         "> 1. it's for my team of 9. 2. i decide, by end of month. 3. no personal data in searches.\n" + BODY)
loop("pin", RUN, "1", good, expect=1, show=True, has="nothing new to pin")
w("raw/01-direction/confirm.md", "go")
loop("said", RUN, "1-confirm", "raw/01-direction/confirm.md")
tidy = w("raw/01-direction/tidied.md", "### The person's words\n> Should we move the weekly status update from mail to a shared page?\n" + BODY)
loop("pin", RUN, "1", tidy, expect=1, show=True, has="not in the person's saved words")
loop("pin", RUN, "1", w("raw/01-direction/noquote.md", "### Purpose\nDecide." + BODY), expect=1, has="marked as the person's own words")
loop("pin", RUN, "1", good)
loop("pin", RUN, "1", good, expect=1, has="nothing new to pin")

# ---- step 2
plan = {"plan": "search", "method": "Each question gets one collector on the team's own records; Q1 gets a second on the other model.",
        "tasks": [
            {"id": "T1", "question": "Q1", "objective": "Find how many of the nine open the report.", "useful_find": "A count from the mail archive.",
             "where": "files/mail-stats.txt", "stop": "After the archive is read.", "limits": "No names.", "model": "opus", "critical": True},
            {"id": "T2", "question": "Q1", "objective": "Find what the team says it reads.", "useful_find": "Survey answers.",
             "where": "files/survey.txt", "stop": "After the survey is read.", "limits": "No names.", "model": "fable", "critical": True}],
        "tryout": {"task": "T1", "why": "smallest source"}}
wj("raw/02-search/search-plan.json", plan)
loop("brief", RUN, "--plan", "search", "--entry", "T1", expect=1, has="has not passed")
loop("check", RUN, "search", expect=1, show=True, has="no task for: Q2")
plan["tasks"].append({"id": "T3", "question": "Q2", "objective": "Find what a move costs.", "useful_find": "Time figures from a comparable move.",
                      "where": "files/vendor-note.txt", "stop": "Two finds.", "limits": "", "model": "opus", "critical": False})
wj("raw/02-search/search-plan.json", plan)
loop("check", RUN, "search", show=True)
loop("budget", RUN, 1)
rtask = w("raw/02-search/task-reader.md", "Read raw/02-search/search-plan.json against the pinned brief.")
loop("brief", RUN, "--label", "plan-read-1", "--role", "plan-reader", "--step", "2", "--model", "opus", "--task", rtask, expect=1, has="budget")
loop("budget", RUN, 60)
loop("brief", RUN, "--label", "plan-read-1", "--role", "plan-reader", "--step", "2", "--model", "opus", "--task", rtask)
agent("plan-read-1", {"reading.md": "T3 has no limit on spending."})

# ---- step 3
SRC = {"mail": "Mail archive, weeks 40 to 47. The weekly report was opened by 4 of 9 recipients on average. Replies: twelve in eight weeks.",
       "survey": "Team survey, November. Seven of nine say they read the report 'most weeks'. Two say they skim the first lines only.",
       "vendor": "A vendor note. Teams that moved a report to a shared page spent about 3 hours on set-up. No measurement of reading is given."}


def find(i, q, src, quote, reports, bearing="for", **more):
    return dict({"id": i, "question": q, "source": src, "where": "files/" + src, "source_date": "2026-11", "retrieved": "2026-12-17",
                 "kind": "data", "quote": quote, "reports": reports, "bearing": bearing}, **more)


loop("brief", RUN, "--plan", "search", "--entry", "T2", expect=1, show=True, has="tried on one task first")
loop("brief", RUN, "--plan", "search", "--entry", "T1", show=True)
agent("T1", {"sources/mail-stats.txt": SRC["mail"], "finds.jsonl": [
    find("T1-1", "Q1", "mail-stats.txt", "opened by 4 of 9 recipients on average", "On average 4 of 9 open the report."),
    find("T1-2", "Q1", "mail-stats.txt", "opened by 6 of 9 recipients", "6 of 9 open it.")]})
loop("brief", RUN, "--plan", "search", "--entry", "T2")
loop("brief", RUN, "--plan", "search", "--entry", "T3", "--label", "T3-a")
agent("T3-a", {}, lost="timed out")
loop("brief", RUN, "--plan", "search", "--entry", "T3")
agent("T2", {"sources/survey.txt": SRC["survey"], "finds.jsonl": [
    find("T2-1", "Q1", "survey.txt", "Seven of nine say they read the report 'most weeks'", "7 of 9 say they read it most weeks; 30% skim.", "against")]})
loop("process", RUN, "4", expect=1, show=True, has="no sheet from a collector that has handed back, for: T3")
agent("T3", {"sources/vendor-note.txt": SRC["vendor"], "finds.jsonl": [
    dict(find("T3-1", "Q2", "vendor-note.txt", "spent about 3 hours on set-up", "Set-up took about 3 hours.", "context"), source_date="undated", kind="practice")]})
loop("process", RUN, "4", show=True, has="SENT BACK")
loop("brief", RUN, "--plan", "search", "--entry", "T1", "--label", "T1-r2")
agent("T1-r2", {"sources/mail-stats.txt": SRC["mail"], "finds.jsonl": [
    find("T1-r2-1", "Q1", "mail-stats.txt", "opened by 4 of 9 recipients on average", "On average 4 of 9 open the report."),
    find("T1-r2-2", "Q1", "mail-stats.txt", "Replies: twelve in eight weeks", "12 replies in 8 weeks.", "context")]})
loop("process", RUN, "4", show=True, has="4 rows")
loop("trace", RUN, "3", "--transcripts", "none", show=True, has="T3-a was lost")

# ---- step 5
at = w("raw/05-analyse/task-analyst.md", "Write claims from checked/evidence.tsv.")
loop("brief", RUN, "--label", "analyst-1", "--role", "analyst", "--step", "5", "--model", "fable", "--task", at)
claims = """# Claims

## K1. About half of the team opens the weekly report, while most say they read it.
Grade: supported
- [T1-1] «opened by 4 of 9 recipients on average»
Against, or conditions:
- [T2-1] «Seven of nine say they read the report 'most weeks'»

## K2. A move costs about three hours of set-up.
Grade: thin
- [T3-1] «spent about 3 hours on set-up»

## Open gaps
- Q2: nothing on the cost in habit.
"""
agent("analyst-1", {"claims.md": claims})
loop("check", RUN, "claims", expect=1, show=True, has="graded 'supported' on 1 independent source")
loop("brief", RUN, "--label", "analyst-2", "--role", "analyst", "--step", "5", "--model", "fable", "--task", at)
agent("analyst-2", {"claims.md": claims.replace("Grade: supported", "Grade: thin")})
loop("check", RUN, "claims", show=True)
loop("gate", RUN, "knowledge", expect=1, show=True, has="FAIL  a separate agent has checked the claims")
vt = w("raw/05-analyse/task-verifier.md", "Check the claims in raw/work/analyst-2/claims.md against checked/evidence.tsv.")
loop("brief", RUN, "--label", "verifier-1", "--role", "verifier", "--step", "5", "--model", "opus", "--task", vt)
agent("verifier-1", {"verification.md": "K1: overstated\n'About half' holds; 'most say they read it' rests on one survey.\n\nK2: holds\nOpened vendor-note.txt.\n"})
loop("gate", RUN, "knowledge", expect=1, show=True, has="not taken up: K1")
loop("brief", RUN, "--label", "analyst-3", "--role", "analyst", "--step", "5", "--model", "fable", "--task", at)
agent("analyst-3", {"claims.md": claims.replace("Grade: supported", "Grade: thin").replace("while most say they read it", "while seven of nine say they read it most weeks")
                    + "\n## What the review changed\n- K1: the headline now gives the survey's own figure instead of 'most'.\n"})
loop("gate", RUN, "knowledge", show=True, has="entered: checked/claims.md")

# ---- step 6
loop("brief", RUN, "--label", "gen-x", "--role", "generator", "--step", "7", "--model", "fable", "--task", at, expect=1, show=True, has="Part 2")
frame = w("raw/06-frame/frame.md", """### The person's words
> the real problem is that nobody knows who read it. go with that.

### The problem
Nobody can tell who has read the weekly status.

### Criteria, version C-1
Must pass (an option that fails one is out):
- M1. No extra tool to install | how to tell: the option lists none.

Scored:
- C1 [weight 3]. Shows who has read the report | scale 0 to 10: 0 nothing, 5 a count, 10 per person.
- C2 [weight 2]. Time to write the report | scale 0 to 10: 0 is twice today's time or more, 10 is no more than today.
""")
w("raw/06-frame/person.md", "the real problem is that nobody knows who read it. go with that.")
loop("said", RUN, "6-frame", "raw/06-frame/person.md")
loop("pin", RUN, "2", frame)

# ---- step 7
oplan = {"plan": "options", "method": "Directions taken from the frame.", "spread": "From no change of tool to a full move.",
         "directions": [{"id": "A", "name": "Mail with read receipt", "idea": "Keep mail, add a one-click 'read' link."},
                        {"id": "B", "name": "Shared page", "idea": "Move the report to a page that records views."}],
         "generators": [{"id": "gen-1", "direction": "A", "model": "fable"}, {"id": "gen-2", "direction": "B", "model": "opus"}],
         "screener": {"model": "opus"},
         "rules": {"refinement_rounds_before_screen": 0, "keep_or_discard_before_screen": False},
         "screen": ["feasible", "acceptable", "suitable", "complete", "distinct"]}
wj("raw/07-options/options-plan.json", oplan)
loop("check", RUN, "options", show=True)
loop("brief", RUN, "--plan", "options", "--entry", "gen-1")
loop("brief", RUN, "--plan", "options", "--entry", "screener", expect=1, has="no option yet")
loop("brief", RUN, "--plan", "options", "--entry", "gen-2", show=True)
agent("gen-1", {"option.md": "Option by gen-1. Tools to install: none. A one-click 'I have read this' link in the mail; a page records each click."})
agent("gen-2", {"option.md": "Tools to install: none, the page is in the team's existing workspace. Claude drafted this: a shared page that records who viewed it."})
HEAD = "option\tgenerator\tname\tfeasible\tacceptable\tsuitable\tcomplete\tdistinct\tverdict\treason\n"
loop("brief", RUN, "--plan", "options", "--entry", "screener", show=True)
agent("screener", {"screen.tsv": HEAD + "O1\tgen-1\tRead link\tpass\tpass\tpass\tpass\tpass\tkeep\t\nO2\tgen-2\tShared page\tpass\tpass\tpass\tfail\tpass\tkeep\t\n"})
loop("check", RUN, "screen", expect=1, show=True, has="does not follow from the five tests")
loop("brief", RUN, "--plan", "options", "--entry", "screener", "--label", "screener-r2")
agent("screener-r2", {"screen.tsv": HEAD + "O1\tgen-1\tRead link\tpass\tpass\tpass\tpass\tpass\tkeep\t\nO2\tgen-2\tShared page\tpass\tpass\tpass\tpass\tpass\tkeep\t\n"})
loop("check", RUN, "screen", show=True)
loop("trace", RUN, "7", "--transcripts", "none", show=True)

# ---- step 8
tplan = {"plan": "test", "method": "One measure per scored criterion, counted by code from a mock-up.",
         "measures": [{"id": "T1", "criterion": "C1", "what": "Share of readers the mock-up can name", "how": "count in the mock-up log", "scale": "0 to 9 readers"},
                      {"id": "T2", "criterion": "C2", "what": "Minutes to write one report", "how": "timed once", "scale": "minutes"}],
         "not_measured": [{"criterion": "M1", "why": "read from the option's own list of tools"}],
         "analysis": "One row per option and measure; no weighting at this step.",
         "tryout": {"known_case": "today's plain mail", "must_fail_on": "T1"}, "runs": "Build a mock-up, send one report, read the log.",
         "builders": [{"id": "build-1", "option": "O1", "option_file": "raw/work/gen-1/option.md", "model": "opus"},
                      {"id": "build-2", "option": "O2", "option_file": "raw/work/gen-2/option.md", "model": "opus"}]}
wj("raw/08-test/test-plan.json", tplan)
loop("check", RUN, "test", show=True)
loop("brief", RUN, "--plan", "test", "--entry", "build-1", expect=1, show=True, has="`check tryout` has not passed")
tt = w("raw/08-test/task-tryout.md", "Try-out: run measure T1 on today's plain mail, which names no reader. Pass mark: at least 1 of 9 readers named.")
loop("brief", RUN, "--label", "tryout-1", "--role", "tester", "--step", "8", "--model", "fable", "--task", tt)
agent("tryout-1", {"tryout.jsonl": [{"case": "plain mail", "measure": "T1", "expected": "fail", "result": "fail", "value": "0 of 9 named"}]})
loop("check", RUN, "tryout", show=True)
loop("brief", RUN, "--plan", "test", "--entry", "build-1", show=True)
loop("brief", RUN, "--plan", "test", "--entry", "build-2")
agent("build-1", {"evidence/log.txt": "readers named: 9 of 9\nminutes to write: 11\n", "results.jsonl": [
    {"id": "R-O1-1", "option": "O1", "measure": "T1", "value": "9", "unit": "readers", "evidence": "log.txt", "quote": "readers named: 9 of 9", "note": "mock-up, not real use"},
    {"id": "R-O1-2", "option": "O1", "measure": "T2", "value": "11", "unit": "minutes", "evidence": "log.txt", "quote": "minutes to write: 11"}]})
agent("build-2", {"evidence/log.txt": "readers named: 7 of 9\n", "results.jsonl": [
    {"id": "R-O2-1", "option": "O2", "measure": "T1", "value": "7", "unit": "readers", "evidence": "log.txt", "quote": "readers named: 7 of 9"},
    {"id": "R-O2-2", "missing": True, "option": "O2", "measure": "T2", "why": "the page editor was not available to time the writing"}]})
loop("process", RUN, "9", show=True, has="departures from the test plan")
loop("trace", RUN, "8", "--transcripts", "none", show=True)

# ---- step 10
splan = {"plan": "scoring", "version": "C-1",
         "must_pass": [{"id": "M1", "text": "No extra tool to install", "how": "the option lists none"}],
         "criteria": [{"id": "C1", "text": "Shows who has read the report", "weight": 3, "max": 10, "scale": "0 nothing, 5 a count, 10 per person"},
                      {"id": "C2", "text": "Time to write the report", "weight": 2, "max": 10, "scale": "0 is twice today's time or more, 10 is no more than today"}],
         "evaluators": [{"id": "seat-1", "model": "fable"}, {"id": "seat-2", "model": "opus"}],
         "options": [{"id": "O1", "blind": "amber", "generator": "gen-1"}, {"id": "O2", "blind": "teal", "generator": "gen-2"}],
         "rules": {"one_option_per_session": True, "names_hidden": True}, "subject_words": [], "close_call_margin": 0.05}
wj("raw/10-evaluate/scoring-plan.json", splan)
loop("score", RUN, expect=1, has="has not passed")
loop("check", RUN, "scoring", show=True)
loop("pack", RUN, show=True, has="[name removed]")
loop("brief", RUN, "--plan", "scoring", "--entry", "seat-1", "--option", "amber", expect=1, has="`check packets` has not passed")
loop("check", RUN, "packets", expect=1, show=True, has="'Claude'")
teal = RUN / "raw/10-evaluate/packets/teal/option.md"
teal.write_text(teal.read_text().replace("Claude drafted this: a", "A"))
loop("check", RUN, "packets", show=True)
if "--stop-before-evaluators" in sys.argv:
    print("stopped before the evaluators; run folder:", RUN)
    print("\nSELFTEST " + ("FAILED: " + "; ".join(FAILS) if FAILS else "passed so far"))
    sys.exit(0)
for seat in ("seat-1", "seat-2"):
    for blind, c1, c2 in (("amber", 9, 8), ("teal", 7 if seat == "seat-1" else 9, 6)):
        loop("brief", RUN, "--plan", "scoring", "--entry", seat, "--option", blind, show=(seat == "seat-1" and blind == "amber"))
        agent(f"{seat}--{blind}", {"sheet.tsv": "evaluator\tversion\toption\tcriterion\tscore\treason\n"
              f"{seat}\tC-1\t{blind}\tM1\tpass\toption.md lists no tool\n{seat}\tC-1\t{blind}\tC1\t{c1}\toption.md\n{seat}\tC-1\t{blind}\tC2\t{c2}\toption.md\n"})
teal.write_text(teal.read_text() + "\n")
loop("trace", RUN, "10", "--transcripts", "none", expect=1, has="a packet changed after its last check")
teal.write_text(teal.read_text().rstrip("\n") + "\n" if False else teal.read_text()[:-1])
loop("trace", RUN, "all", "--transcripts", "none", show=True)
loop("score", RUN, show=True, has="ranking written by code")

# ---- step 11
w("raw/11-decide/person.md", "go with the read link. i accept that the page was only mocked up.")
loop("said", RUN, "11-decision", "raw/11-decide/person.md")
loop("pin", RUN, "3", w("raw/11-decide/decision.md", "### The person's words\n> go with the read link. i accept that the page was only mocked up.\n\n### Decision\nO1, the read link.\n"))
loop("brief", RUN, "--label", "exec-1", "--role", "builder", "--step", "12", "--model", "opus", "--task", at, expect=1, show=True, has="ends at Decide")

# ---- trace with transcripts, written here in the form the harness keeps them
RID = json.loads((RUN / "run.json").read_text())["id"]


def transcript(folder, label, model, opened=(), extra="", tool="Read"):
    brief = RUN / "raw/briefs" / f"{label}.md"
    prompt = f"TASK-ID: {RID}/{label}\nRead the file {brief} from start to end and carry out the task in it. That file is your whole brief." + extra
    calls = [{"type": "tool_use", "name": "Read", "input": {"file_path": str(brief)}}]
    calls += [{"type": "tool_use", "name": tool, "input": {"file_path": str(RUN / x)}} for x in opened]
    rows = [{"message": {"role": "user", "content": prompt}}, {"message": {"role": "assistant", "model": model, "content": calls}}]
    path = WORK / folder / f"agent-{label}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


transcript("ts-ok", "challenge-1", "claude-opus-5-5")
loop("trace", RUN, "1", "--transcripts", WORK / "ts-ok", show=True, has="was given the printed prompt and nothing more")
transcript("ts-bad", "challenge-1", "claude-fable-5-2", extra="\nBy the way, I expect the shared page to win.")
out = loop("trace", RUN, "1", "--transcripts", WORK / "ts-bad", expect=1, show=True, has="text beyond the printed prompt")
if "served claude-fable-5-2" not in out or "the checker is on a different model" not in out:
    FAILS.append("trace 1 with a wrong model")
PACKET = {b: [f"raw/10-evaluate/packets/{b}/option.md", f"raw/10-evaluate/packets/{b}/results.tsv"] for b in ("amber", "teal")}
for seat, model in (("seat-1", "claude-fable-5-2"), ("seat-2", "claude-opus-5-5")):
    for blind in ("amber", "teal"):
        transcript("ts-eval-ok", f"{seat}--{blind}", model, opened=PACKET[blind])
        peek = seat == "seat-1" and blind == "amber"
        transcript("ts-eval-bad", f"{seat}--{blind}", model, opened=PACKET[blind][:1] + (["raw/work/seat-2--amber/sheet.tsv"] if peek else PACKET[blind][1:]))
loop("trace", RUN, "10", "--transcripts", WORK / "ts-eval-ok", show=True, has="opened every file of its packet")
out = loop("trace", RUN, "10", "--transcripts", WORK / "ts-eval-bad", expect=1, show=True, has="raw/work/seat-2--amber/sheet.tsv (Read)")
if "1 of 2 not opened" not in out:
    FAILS.append("trace 10 with a packet file left unopened")
loop("trace", RUN, "5", "--transcripts", WORK / "ts-ok", expect=1, has="no transcript carries this TASK-ID")

wj("raw/02-search/search-plan.json", {"plan": "search", "tasks": ["not a task"]})
loop("check", RUN, "search", expect=1, show=True, has="could not read a file as its form expects")
loop("orchestrator", RUN, "claude-opus-5-5", has="claude-opus-5-5")
loop("status", RUN, show=True, has="orchestrator's model: opus")
print("\nSELFTEST " + ("FAILED: " + "; ".join(FAILS) if FAILS else "passed: every command gave the expected exit code and message"))
