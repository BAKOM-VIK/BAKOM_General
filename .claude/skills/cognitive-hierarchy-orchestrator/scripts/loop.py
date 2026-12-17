#!/usr/bin/env python3
"""loop.py: the fixed-code part of the cognitive hierarchy loop.

Same input, same verdict. It reads files and the ledger; it never asks an agent what it did.
Run it with `python3 -I`, because a run folder holds collected material, which is data and not code.

  new <run> --title T [--orchestrator-model M] [--budget N]   set up a run folder
  said <run> <gate> <file>         record that the person's words for a gate were saved in <file>
  pin <run> <part> <file>          put text the person has said or confirmed into the pinned brief
  brief <run> ...                  build one agent's brief by code and record its start
  back <run> <label> [--file F | --lost WHY]   record an agent's hand-back, or that the agent was lost
  budget <run> <n>                 set the number of agent runs the person allows
  orchestrator <run> <model>       record which model the orchestrating session runs on, if `new` did not, or if it changed
  check <run> <form>               form check: search, options, screen, test, tryout, scoring, packets, claims
  process <run> <4|9>              data gate, then build the table (information gate)
  gate <run> knowledge             the code part of the knowledge gate (step 5)
  pack <run>                       build the evaluators' packets under the blind labels
  trace <run> <step|all>           check what was done against the plans: 1, 2, 3, 5, 6, 7, 8, 10, 11
  score <run>                      totals, spread and ranking from the evaluators' sheets
  status <run>                     where the run stands

Lines: PASS, FAIL, NOT CHECKED (code could not see enough to tell), SENT BACK (an item the gate did not let in), NOTE.
Exit code 1 if anything fails.
"""
import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

MODELS = {"fable": "claude-fable-5-2", "opus": "claude-opus-5-5"}   # the two models of a run; copied into run.json
SKILL = Path(__file__).resolve().parent.parent
FIVE = ["feasible", "acceptable", "suitable", "complete", "distinct"]
CHECKERS = {"challenger", "plan-reader", "verifier"}
STEP_DIRS = {"01": "01-direction", "02": "02-search", "03": "03-collect", "05": "05-analyse", "06": "06-frame",
             "07": "07-options", "08": "08-test", "10": "10-evaluate", "11": "11-decide"}
PARTS = {"1": "Part 1. Direction", "2": "Part 2. Frame and criteria", "3": "Part 3. Decision"}
NOT_PINNED = "(not pinned yet)"
GATES_SAID = ["1-request", "1-answers", "1-confirm", "6-frame", "11-decision", "other"]
WORDS = dict(zip(map(str, range(0, 21)), "zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                         "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()))
NAME_WORDS = ["fable", "opus", "sonnet", "haiku", "claude", "gpt", "gemini"]
REPORT_TOOLS = re.compile(r"handback|message|todo|wrapup|task(create|update|list|get|stop)", re.I)   # tools an agent reports with
NEEDS = {"search": ["search"], "options": ["options"], "test": ["screen", "test", "tryout"], "scoring": ["scoring", "packets"]}
APART = {"collector", "generator", "screener", "builder", "tester", "evaluator"}      # roles that work apart, or blind
OUT = {   # what each role leaves in its own folder
    "collector": ["finds.jsonl: your finds, one line of JSON each", "sources/: every source you use, stored as fetched"],
    "analyst": ["claims.md: the claims"],
    "verifier": ["verification.md: your report"],
    "reader": ["reading.md: your reading"],
    "challenger": ["challenge.md: your challenge"],
    "plan-reader": ["reading.md: your reading of the plan"],
    "generator": ["option.md: the option"],
    "screener": ["screen.tsv: the screening table"],
    "builder": ["results.jsonl: one line of JSON per measure", "evidence/: the output that shows each result",
                "whatever you build for the test"],
    "tester": ["results.jsonl: one line of JSON per result, if your task asks for results",
               "tryout.jsonl: one line of JSON per known case, if your task is a try-out",
               "evidence/: the output that shows each result"],
    "evaluator": ["sheet.tsv: your rows"],
}


# ------------------------------------------------------------------ helpers
def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace("\u00a0", " ").replace("‐", "-").replace("‑", "-")
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)      # markdown links -> their text
    s = re.sub(r"[*_`\\#>|]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def quote_in(quote, text_norm):
    """True if every piece of the quote (pieces are joined by […]) is in the text word for word."""
    pieces = [norm(p) for p in re.split(r"\s*\[(?:…|\.\.\.)\]\s*", quote or "")]
    pieces = [p for p in pieces if p]
    return bool(pieces) and sum(map(len, pieces)) >= 12 and all(p in text_norm for p in pieces)


def figures_missing(reports, text_norm):
    """Figures in a collector's own wording that the stored source does not show."""
    plain = re.sub(r"(?<=\d),(?=\d)", "", text_norm)
    missing = []
    for tok in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", reports or ""):
        n = tok.replace(",", "").rstrip(".")
        hit = re.search(r"(?<![\d.])" + re.escape(n) + r"(?!\d|\.\d)", plain)
        if not hit and n in WORDS:
            hit = re.search(r"\b" + WORDS[n] + r"\b", plain)
        if not hit:
            missing.append(tok)
    return missing


def family(model):
    m = (model or "").lower()
    for fam in MODELS:
        if fam in m:
            return fam
    return m or "unknown"


def jsonl(path):
    rows, bad = [], []
    for i, line in enumerate(read(path).splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            rows.append(row) if isinstance(row, dict) else bad.append(i)
        except json.JSONDecodeError:
            bad.append(i)
    return rows, bad


def filled(value):
    if isinstance(value, str):
        return bool(value.strip()) and not value.strip().startswith("<")     # "<...>" is an unfilled form field
    if isinstance(value, (list, dict)):
        return bool(value)
    return value is not None


def quoted_blocks(text):
    """The passages a text marks as someone's own words: runs of lines that start with '>'."""
    blocks, cur = [], []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith(">"):
            cur.append(line.lstrip()[1:].strip())
        elif cur:
            blocks.append(" ".join(c for c in cur if c))
            cur = []
    return [b for b in blocks if b]


class Run:
    def __init__(self, root, must_exist=True):
        self.root = Path(root).resolve()
        if must_exist and not (self.root / "run.json").is_file():
            sys.exit(f"not a run folder (no run.json): {self.root}")
        self.cfg = json.loads(read(self.root / "run.json")) if (self.root / "run.json").is_file() else {}
        self.id = self.cfg.get("id", "")

    def p(self, *parts):
        return self.root.joinpath(*parts)

    def rel(self, path):
        try:
            return str(Path(path).resolve().relative_to(self.root))
        except ValueError:
            return str(path)

    def find(self, name):
        """A file argument: absolute, or relative to the run folder, or relative to where the command was called."""
        path = Path(name)
        if path.is_absolute():
            return path
        return self.p(name) if self.p(name).exists() else path

    def person_words(self):
        """Everything the person is on record as having said: the files named by `said`, as one normalised text."""
        return " \n ".join(norm(read(self.find(e["file"]))) for e in self.ledger()
                           if e["event"] == "said" and self.find(e["file"]).is_file())

    def backs(self):
        """label -> None for an agent that handed back, or the reason for one that was lost."""
        return {e["label"]: e.get("lost") for e in self.ledger() if e["event"] == "back"}

    def work(self, label, *parts):
        """An agent's own folder: everything it writes is there, and nowhere else."""
        return self.p("raw", "work", str(label), *parts)

    def live(self, role=None, entry=None):
        """The briefs whose agent has handed back and was not lost, in the order they were started. Only their work counts."""
        backs = self.backs()
        return [e for e in self.ledger() if e["event"] == "brief" and e["label"] in backs and not backs[e["label"]]
                and (role is None or e.get("role") == role) and (entry is None or e.get("entry") == entry)]

    def option_file(self, generator):
        got = self.live(role="generator", entry=generator)
        return self.work(got[-1]["label"], "option.md") if got else None

    def claims_file(self):
        got = self.live(role="analyst")
        return self.work(got[-1]["label"], "claims.md") if got else None

    def ledger(self):
        path = self.p("ledger.jsonl")
        return jsonl(path)[0] if path.is_file() else []

    def log(self, event, **fields):
        row = {"t": now(), "event": event}
        row.update(fields)
        with open(self.p("ledger.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    def plan(self, name):
        path = self.p("raw", {"search": "02-search", "options": "07-options", "test": "08-test",
                              "scoring": "10-evaluate"}[name], f"{name}-plan.json")
        if not path.is_file():
            return None, path
        try:
            return json.loads(read(path)), path
        except json.JSONDecodeError as err:
            sys.exit(f"{self.rel(path)} is not valid JSON: {err}")

    def pin_parts(self):
        text, out = read(self.p("pinned-brief.md")), {}
        for num, head in PARTS.items():
            m = re.search(r"^## " + re.escape(head) + r"\s*\n(.*?)(?=^## Part \d|\Z)", text, re.S | re.M)
            body = (m.group(1) if m else "").strip()
            out[num] = "" if body == NOT_PINNED else body
        return out

    def questions(self):
        return sorted(set(re.findall(r"^\s*[-*]\s*(Q\d+)[.:]", self.pin_parts()["1"], re.M)), key=lambda q: int(q[1:]))

    def criteria(self):
        part = self.pin_parts()["2"]
        crit = {c: float(w) for c, w in re.findall(r"^\s*[-*]\s*(C\d+)\s*\[weight\s*([\d.]+)\]", part, re.M)}
        must = sorted(set(re.findall(r"^\s*[-*]\s*(M\d+)[.:]", part, re.M)))
        return crit, must


class Report:
    def __init__(self, title):
        self.title, self.lines, self.fails, self.blind, self.returned = title, [], 0, 0, 0

    def ok(self, cond, part, found="", bad=""):
        """found is shown either way; bad is shown only when the part fails."""
        self.fails += 0 if cond else 1
        text = found if cond else (bad or found)
        self.lines.append(f"{'PASS' if cond else 'FAIL'}  {part}" + (f"\n      {text}" if text else ""))
        return bool(cond)

    def unchecked(self, part, why):
        self.blind += 1
        self.lines.append(f"NOT CHECKED  {part}\n      {why}")

    def note(self, text):
        self.lines.append(f"NOTE  {text}")

    def sent_back(self, text):
        """An item a gate did not let in. The gate did its work; what to do about the item is the orchestrator's call."""
        self.returned += 1
        self.lines.append(f"SENT BACK  {text}")

    def verdict(self):
        return "FAIL" if self.fails else "PASS"

    def done(self, run=None, event=None, **fields):
        extra = [f"{n} {what}" for n, what in ((self.blind, "not checked"), (self.returned, "sent back")) if n]
        print(f"== {self.title}: {self.verdict()}" + (f" ({', '.join(extra)})" if extra else ""))
        print("\n".join(self.lines))
        if run and event:
            run.log(event, verdict=self.verdict(), fails=self.fails, not_checked=self.blind, sent_back=self.returned, **fields)
        return 1 if self.fails else 0


def prompt_for(run, label):
    """The whole prompt an agent is started with. Everything else it needs is in its brief file."""
    return (f"TASK-ID: {run.id}/{label}\nRead the file {run.p('raw', 'briefs', label + '.md')} from start to end and carry out "
            f"the task in it. That file is your whole brief.")


def transcripts(run, where):
    """label -> {models, calls, prompt}; read from the agents' own transcripts when the harness keeps them. None if none found."""
    if where == "none":
        return None
    roots = [Path(where)] if where not in (None, "auto") else sorted(Path.home().glob(".claude/projects/*/*/subagents"))
    marker, out = re.compile(r"TASK-ID:\s*" + re.escape(run.id) + r"/(\S+)"), {}
    for root in roots:
        for path in sorted(root.glob("agent-*.jsonl")):
            label, models, calls, prompt = None, set(), [], ""
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        try:
                            e = json.loads(line)
                        except json.JSONDecodeError:
                            continue
                        msg = e.get("message") or {}
                        if label is None and msg.get("role") == "user":
                            content = msg.get("content")
                            text = content if isinstance(content, str) else "\n".join(
                                p.get("text", "") for p in content or [] if isinstance(p, dict))
                            m = marker.search(text)
                            if not m:
                                break
                            label, prompt = m.group(1), text
                        if msg.get("role") == "assistant":
                            if msg.get("model"):
                                models.add(msg["model"])
                            for part in msg.get("content") or []:
                                if isinstance(part, dict) and part.get("type") == "tool_use":
                                    calls.append((part.get("name", "?"), json.dumps(part.get("input") or {})))
            except OSError:
                continue
            if label:
                out.setdefault(label, []).append({"models": sorted(m for m in models if not m.startswith("<")), "calls": calls,
                                                  "prompt": prompt})
    return out or None


def touched(run, calls):
    """Paths inside the run folder that an agent named in a tool call, relative to the run folder -> the tools that named them.
    The tools an agent reports with are left out: naming a file in a report is not opening it."""
    seen, root = {}, str(run.root)
    for name, blob in calls:
        if REPORT_TOOLS.search(name):
            continue
        for m in re.finditer(re.escape(root) + r"(/[^\s\"'\\*?;|&<>)`,]*)?", blob):
            path = (m.group(1) or "/").strip("/").rstrip(".:") or "."
            seen.setdefault(path, set()).add(name)
    return seen


# ------------------------------------------------------------------ new, said, pin, brief, back
def cmd_new(a):
    root = Path(a.run).resolve()
    if root.exists() and any(root.iterdir()):
        sys.exit(f"refusing to set up a run in a folder that is not empty: {root}")
    for sub in ["raw/briefs", "raw/work", "raw/pins", "raw/10-evaluate/packets", "checked"] + [f"raw/{d}" for d in STEP_DIRS.values()]:
        (root / sub).mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")
    run_id = f"run-{stamp}-{hashlib.sha256(str(root).encode() + stamp.encode()).hexdigest()[:4]}"
    cfg = {"id": run_id, "title": a.title, "created": now(), "models": dict(MODELS),
           "orchestrator_model": family(a.orchestrator_model) if a.orchestrator_model else "unknown",
           "budget_agent_runs": a.budget}
    (root / "run.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    (root / "pinned-brief.md").write_text(
        "# Pinned brief\n\nThe person's words and what the person has confirmed. It changes only through `loop.py pin`, "
        "after the person has said or confirmed the text. Every agent's brief carries it word for word. Keep it short.\n\n"
        + "".join(f"## {head}\n{NOT_PINNED}\n\n" for head in PARTS.values()), encoding="utf-8")
    forms = SKILL / "assets" / "forms"
    for name, dest in [("gap-analysis.md", "raw/01-direction"), ("direction-brief.md", "raw/01-direction"),
                       ("search-plan.json", "raw/02-search"), ("frame.md", "raw/06-frame"),
                       ("options-plan.json", "raw/07-options"), ("test-plan.json", "raw/08-test"),
                       ("scoring-plan.json", "raw/10-evaluate"), ("decision.md", "raw/11-decide"),
                       ("handoff.md", "raw/11-decide")]:
        if (forms / name).is_file():
            shutil.copy(forms / name, root / dest / name)
    run = Run(root)
    run.log("run_new", id=run_id, title=a.title, orchestrator_model=cfg["orchestrator_model"], budget=a.budget)
    print(f"run folder ready: {root}\nrun id: {run_id}\nnext: save the person's request word for word in "
          f"raw/01-direction/request.md, then `said {a.run} 1-request raw/01-direction/request.md`")


def cmd_said(a):
    run = Run(a.run)
    path = run.find(a.file)
    if not path.is_file() or not read(path).strip():
        sys.exit(f"no words saved in {path}: write the person's words there first, word for word")
    run.log("said", gate=a.gate, file=run.rel(path), sha=sha_file(path))
    print(f"recorded: the person's words for {a.gate} are in {run.rel(path)}")


def cmd_pin(a):
    run = Run(a.run)
    events = run.ledger()
    need = {"1": "1-confirm", "2": "6-frame", "3": "11-decision"}[a.part]
    last_said = max([i for i, e in enumerate(events) if e["event"] == "said" and e.get("gate") == need], default=-1)
    last_pin = max([i for i, e in enumerate(events) if e["event"] == "pin" and e.get("part") == a.part], default=-1)
    if last_said <= last_pin:
        sys.exit(f"nothing new to pin: only the person changes the pinned brief. Save their words and run "
                 f"`said <run> {need} <file>` first.")
    new = read(run.find(a.file)).strip()
    if not new:
        sys.exit("the file to pin is empty")
    blocks, words = quoted_blocks(new), run.person_words()
    if not blocks:
        sys.exit("nothing in this text is marked as the person's own words. Quote them word for word on lines that start "
                 "with '>': what the person said is what gets pinned, and the rest is built around it.")
    stray = []
    for block in blocks:
        pieces = [x for x in (norm(x) for x in re.split(r"\s*\[(?:…|\.\.\.)\]\s*", block)) if x]
        if not pieces or not all(x in words for x in pieces):
            stray.append(block[:100])
    if stray:
        sys.exit("these quoted lines are not in the person's saved words, word for word (the files recorded with `said`). "
                 "Quote exactly, do not tidy, and join two passages with […]:\n  > " + "\n  > ".join(stray))
    path, head = run.p("pinned-brief.md"), PARTS[a.part]
    text, old = read(path), run.pin_parts()[a.part]
    version = 1 + sum(1 for e in run.ledger() if e["event"] == "pin" and e.get("part") == a.part)
    if old:
        run.p("raw", "pins", f"part{a.part}-v{version - 1}-replaced.md").write_text(old + "\n", encoding="utf-8")
    text = re.sub(r"(^## " + re.escape(head) + r"\s*\n)(.*?)(?=^## Part \d|\Z)", lambda m: m.group(1) + new + "\n\n",
                  text, flags=re.S | re.M)
    path.write_text(text, encoding="utf-8")
    run.log("pin", part=a.part, version=version, sha=sha_text(new))
    print(f"pinned: {head}, version {version}" + (" (the earlier version is kept in raw/pins as replaced)" if old else ""))


def render_entry(run, plan_name, entry_id, option=None, label=None):
    """The task of one plan entry, as text. Where the agent's work goes is added by `brief`, from its label."""
    plan, path = run.plan(plan_name)
    if plan is None:
        sys.exit(f"no {plan_name} plan at {run.rel(path)}")
    lines, label = [], label or entry_id

    def fields(obj, keys):
        return [f"- {k}: {obj[k]}" for k in keys if filled(obj.get(k))]
    if plan_name == "search":
        task = next((t for t in plan.get("tasks", []) if t.get("id") == entry_id), None) or sys.exit(f"no task {entry_id}")
        lines += ["Collection task " + entry_id] + fields(task, ["question", "objective", "useful_find", "where", "stop", "limits"])
        lines += [f"- give your finds the ids {label}-1, {label}-2 and so on"]
        model, role, step = task.get("model"), "collector", "03"
    elif plan_name == "options" and entry_id == "screener":
        files = [(g.get("id"), run.option_file(g.get("id"))) for g in plan.get("generators", [])]
        late = [str(g) for g, f in files if f is None or not f.is_file()]
        if late:
            sys.exit("no option yet from a generator that has handed back, for: " + ", ".join(late))
        lines += ["Screen these options:"] + [f"- O{i} (generator {g}): {f}" for i, (g, f) in enumerate(files, 1)]
        lines += ["- columns of the screening table, tab separated, with this header line: option, generator, name, feasible, "
                  "acceptable, suitable, complete, distinct, verdict, reason",
                  "- option and generator are the ids from the list above; name is a short name you give the option; each test is "
                  "pass or fail; verdict is keep or out"]
        model, role, step = (plan.get("screener") or {}).get("model"), "screener", "07"
    elif plan_name == "options":
        gen = next((g for g in plan.get("generators", []) if g.get("id") == entry_id), None) or sys.exit(f"no generator {entry_id}")
        d = next((d for d in plan.get("directions", []) if d.get("id") == gen.get("direction")), {})
        lines += [f"Your direction: {d.get('name', '?')}", f"- the idea of this direction: {d.get('idea', '?')}"]
        model, role, step = gen.get("model"), "generator", "07"
    elif plan_name == "test":
        b = next((b for b in plan.get("builders", []) if b.get("id") == entry_id), None) or sys.exit(f"no builder {entry_id}")
        lines += [f"The option you own: {b.get('option')}", f"- its description: {run.find(str(b.get('option_file')))}",
                  "- the measures, fixed before any result:"]
        lines += [f"  - {m.get('id')}: {m.get('what')} | how: {m.get('how')} | scale or pass mark: {m.get('scale')}"
                  for m in plan.get("measures", [])]
        lines += fields(plan, ["runs", "analysis"])
        model, role, step = b.get("model"), "builder", "08"
    elif plan_name == "scoring":
        seat = next((x for x in plan.get("evaluators", []) if x.get("id") == entry_id), None) or sys.exit(f"no evaluator seat {entry_id}")
        blind = next((o.get("blind") for o in plan.get("options", []) if o.get("blind") == option), None) or sys.exit(
            f"no option with the blind label {option}: pass --option <blind label>")
        label = label if label != entry_id else f"{entry_id}--{blind}"
        lines += [f"The option to score is in this folder, and nowhere else: {run.p('raw/10-evaluate/packets', blind)}",
                  f"- criteria version: {plan.get('version')}", "- must pass (answer pass or fail):"]
        lines += [f"  - {m.get('id')}: {m.get('text')} | how to tell: {m.get('how')}" for m in plan.get("must_pass", [])]
        lines += ["- scored criteria:"]
        lines += [f"  - {c.get('id')} (0 to {c.get('max')}): {c.get('text')} | scale: {c.get('scale')}" for c in plan.get("criteria", [])]
        lines += ["- columns of your sheet, tab separated, with this header line: evaluator, version, option, criterion, score, reason",
                  f"- evaluator is {entry_id}, version is {plan.get('version')}, option is {blind}"]
        model, role, step = seat.get("model"), "evaluator", "10"
    return "\n".join(lines), label, model, role, step, sha_file(path)


def cmd_brief(a):
    run = Run(a.run)
    events = run.ledger()
    said = [e["gate"] for e in events if e["event"] == "said"]
    if "1-answers" not in said:
        sys.exit("no agent yet: the person has not answered. Analyse the gaps, ask the person, save their answer word for "
                 "word and run `said <run> 1-answers <file>` first. If nothing needed asking, their go-ahead is the answer.")
    used, budget = sum(1 for e in events if e["event"] == "brief"), run.cfg.get("budget_agent_runs")
    if budget and used >= budget:
        sys.exit(f"the budget of {budget} agent runs is used up. What to do next is the person's call: show them what is "
                 f"open and ask. If they allow more, record it with `budget <run> <n>`.")
    task, label, model, role, step, plan_sha = "", a.label, a.model, a.role, a.step, None
    if a.plan:
        task, label, model2, role, step, plan_sha = render_entry(run, a.plan, a.entry, a.option, a.label)
        model = a.model or model2
        plan = run.plan(a.plan)[0]
        late = order_ok(events, NEEDS[a.plan], len(events), plan_sha, packets_digest(run, plan) if a.plan == "scoring" else None)
        if late:
            sys.exit("not yet: " + "; ".join(late) + ". The form is checked before the work spreads out: run the check, "
                     "repair what fails, then build the brief.")
        first = (plan.get("tryout") or {}).get("task")
        if a.plan == "search" and a.entry != first:
            backs = run.backs()
            tried = [e for e in events if e["event"] == "brief" and e.get("plan") == "search" and e.get("entry") == first
                     and e["label"] in backs and not backs[e["label"]]]
            if not tried:
                sys.exit(f"not yet: the plan is tried on one task first. Start {first}, wait for it to hand back, read what "
                         f"came back, repair the plan if it needs it, and only then start the others.")
    if a.task:
        task = (task + "\n\n" if task else "") + read(run.find(a.task)).strip()
    if not (label and role and step and model and task):
        sys.exit("a brief needs a label, a role, a step, a model and a task (from --task, or from --plan and --entry)")
    step = step.zfill(2)
    if step not in STEP_DIRS:
        sys.exit(f"step {step} is not a step of this skill: it runs steps 1 to 11 and ends at Decide")
    pins = run.pin_parts()
    if step >= "02" and not pins["1"]:
        sys.exit("Part 1 of the pinned brief is empty: the person confirms the direction before any work on it starts")
    if step >= "07" and not pins["2"]:
        sys.exit("Part 2 of the pinned brief is empty: the person sets the frame and the criteria before options are made")
    role_file = SKILL / "assets" / "roles" / f"{role}.md"
    if not role_file.is_file() or role not in OUT:
        sys.exit(f"no role '{role}'. Roles: " + ", ".join(sorted(OUT)))
    out = run.p("raw", "briefs", f"{label}.md")
    if out.exists():
        sys.exit(f"a brief for '{label}' exists already. The raw log is added to, never edited: use a new label, such as {label}-r2")
    folder = run.work(label)
    if folder.exists():
        sys.exit(f"a folder for '{label}' exists already: use a new label")
    folder.mkdir(parents=True)
    for sub in {"collector": ["sources"], "builder": ["evidence"], "tester": ["evidence"]}.get(role, []):
        (folder / sub).mkdir()
    wanted = [n for n in (a.pin_parts.split(",") if a.pin_parts else ["1", "2", "3"]) if pins.get(n)]
    pin_text = "\n\n".join(f"## {PARTS[n]}\n{pins[n]}" for n in wanted) or \
        "(Nothing is pinned yet. The person's words so far are in the task below.)"
    task_id = f"{run.id}/{label}"
    where = "\n".join([f"Your folder: {folder}", "It exists already, and it is yours alone. Put there:"] + [f"- {x}" for x in OUT[role]] +
                      ["Write nowhere else in the run folder, and open nothing in it that this brief does not name."])
    out.write_text(
        f"TASK-ID: {task_id}\nRole: {role}. Step {int(step)}.\n\n"
        f"# 1. The pinned brief\nThese are the person's words and what the person has confirmed. Read them first. "
        f"If anything below seems to conflict with them, they win, and you say so in your hand-back.\n\n{pin_text}\n\n"
        f"# 2. Your role\n{read(role_file).strip()}\n\n# 3. Your task\n{task}\n\n# 4. Where your work goes\n{where}\n\n"
        f"# 5. Handing back\n{read(SKILL / 'assets' / 'roles' / '_handback.md').strip()}\n", encoding="utf-8")
    run.log("brief", label=label, role=role, step=step, model=family(model), effort=a.effort, file=run.rel(out),
            pin_sha=sha_text(pin_text), plan=a.plan, entry=a.entry, option=a.option, plan_sha=plan_sha)
    cfg_model = run.cfg.get("models", {}).get(family(model), model)
    print(f"brief written: {out}\nstart the agent on: {cfg_model}" + (f", effort {a.effort}" if a.effort else "") +
          f"\ngive it exactly this prompt:\n\n{prompt_for(run, label)}")


def cmd_budget(a):
    run = Run(a.run)
    run.cfg["budget_agent_runs"] = a.runs
    run.p("run.json").write_text(json.dumps(run.cfg, indent=2) + "\n", encoding="utf-8")
    run.log("budget", runs=a.runs)
    print(f"budget: {a.runs} agent runs")


def cmd_orchestrator(a):
    run = Run(a.run)
    run.cfg["orchestrator_model"] = family(a.model)
    run.p("run.json").write_text(json.dumps(run.cfg, indent=2) + "\n", encoding="utf-8")
    run.log("orchestrator", model=family(a.model))
    print(f"recorded: the orchestrator runs on {run.cfg.get('models', {}).get(family(a.model), a.model)}. Checks of your own texts "
          f"go to the other model.")


def cmd_back(a):
    run = Run(a.run)
    if not any(e["event"] == "brief" and e.get("label") == a.label for e in run.ledger()):
        sys.exit(f"no brief was issued for '{a.label}'")
    if a.label in run.backs():
        sys.exit(f"'{a.label}' is closed already. The record is added to, never edited.")
    if a.lost:
        run.log("back", label=a.label, lost=a.lost)
        print(f"recorded: {a.label} was lost ({a.lost}). Its work does not count. To redo the task, build a new brief under a new label.")
        return
    dest = None
    if a.file:
        dest = run.work(a.label, "handback.md")
        shutil.copy(run.find(a.file), dest)
    run.log("back", label=a.label, file=run.rel(dest) if dest else None)
    print(f"recorded: {a.label} handed back" + (f" ({run.rel(dest)})" if dest else ""))


# ------------------------------------------------------------------ form checks
def check_search(run, r):
    plan, path = run.plan("search")
    if not r.ok(plan is not None, "the search plan exists", run.rel(path)):
        return path
    tasks, qs = plan.get("tasks") or [], run.questions()
    covered = set()
    for t in tasks:
        q = t.get("question")
        covered.update(q if isinstance(q, list) else [q])
    r.ok(bool(qs), "the pinned brief names its questions (lines that start with '- Q1.')", ", ".join(qs) or "none found in Part 1")
    r.ok(bool(qs) and not set(qs) - covered, "Search 1: every question of the brief has at least one task",
         "no task for: " + ", ".join(sorted(set(qs) - covered)) if set(qs) - covered else f"{len(tasks)} tasks cover {len(qs)} questions")
    strangers = sorted(str(c) for c in covered - set(qs))
    if strangers:
        r.note("tasks name questions that are not in the pinned brief: " + ", ".join(strangers))
    empty = [f"{t.get('id', '?')}.{k}" for t in tasks for k in ("id", "question", "objective", "useful_find", "where", "stop", "model")
             if not filled(t.get(k))]
    r.ok(bool(tasks) and not empty, "Search 2: every task says what a useful find looks like, where to look and when to stop",
         "empty: " + ", ".join(empty) if empty else "")
    ids = [t.get("id") for t in tasks]
    r.ok(len(ids) == len(set(ids)), "task ids are all different", ", ".join(map(str, ids)))
    try_task = (plan.get("tryout") or {}).get("task")
    r.ok(try_task in ids, "Search 3: the plan names the one task it is tried on first", str(try_task))
    r.ok(filled(plan.get("method")), "the plan carries its method statement: how the floor is met for this brief")
    for t in tasks:
        if family(t.get("model")) not in MODELS:
            r.note(f"task {t.get('id')} names a model outside the two of this run: {t.get('model')}")
        qs_t = t.get("question") if isinstance(t.get("question"), list) else [t.get("question")]
        if t.get("critical") and not any(o is not t and family(o.get("model")) != family(t.get("model")) and
                                         set(qs_t) & set(o.get("question") if isinstance(o.get("question"), list) else [o.get("question")])
                                         for o in tasks):
            r.note(f"task {t.get('id')} is marked critical and no second task on the other model looks at the same question from "
                   f"another side: finds for it will rest on one collector")
    return path


def check_options(run, r):
    plan, path = run.plan("options")
    if not r.ok(plan is not None, "the options plan exists", run.rel(path)):
        return path
    dirs, gens = plan.get("directions") or [], plan.get("generators") or []
    names = [norm(str(d.get("name", ""))) for d in dirs]
    r.ok(len(dirs) >= 2 and all(names) and len(set(names)) == len(names) and all(filled(d.get("idea")) for d in dirs),
         "Options 1: the directions are set before generating, and they differ",
         f"{len(dirs)} directions: " + ", ".join(str(d.get("name", "?")) for d in dirs))
    r.ok(filled(plan.get("spread")), "Options 1: the plan says along what the directions are spread on purpose")
    used = [g.get("direction") for g in gens]
    r.ok(bool(gens) and len(set(used)) == len(used) and set(used) <= {d.get("id") for d in dirs},
         "Options 2: each generator gets a different direction",
         "; ".join(f"{g.get('id')} -> {g.get('direction')} ({g.get('model')})" for g in gens))
    rules = plan.get("rules") or {}
    r.ok(rules.get("refinement_rounds_before_screen") == 0 and rules.get("keep_or_discard_before_screen") is False,
         "Options 2: no rounds of refinement and no keep-or-discard before the screen", json.dumps(rules))
    r.ok([str(t).lower() for t in plan.get("screen") or []] == FIVE, "Options 3: the screen names the five tests",
         ", ".join(map(str, plan.get("screen") or [])))
    r.ok(filled(plan.get("method")), "the plan carries its method statement")
    fams = {family(g.get("model")) for g in gens}
    if len(gens) >= 2 and len(fams) < 2:
        r.note("all generators are on one model. Variety is meant to be designed in: use both models unless one is unavailable")
    if len(dirs) < 3:
        r.note("fewer than three directions: say in the method statement why two are enough")
    if not filled((plan.get("screener") or {}).get("model")):
        r.note("the plan names no screener: the screen is then your own work. Say in the method statement why no separate agent does it")
    return path


def check_screen(run, r):
    screeners = run.live(role="screener")
    path = run.work(screeners[-1]["label"], "screen.tsv") if screeners else run.p("raw/07-options/screen.tsv")
    if not r.ok(path.is_file(), "the screening table exists", run.rel(path)):
        return path
    rows = list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))
    plan, _ = run.plan("options")
    gens = [g.get("id") for g in (plan or {}).get("generators") or []]
    have = [row.get("generator", "") for row in rows]
    r.ok(set(gens) <= set(have), "every option handed in has a row", "no row for the option of: " + ", ".join(sorted(set(gens) - set(have))) if set(gens) - set(have) else f"{len(rows)} rows")
    ids = [row.get("option", "") for row in rows]
    r.ok(all(map(filled, ids)) and len(set(ids)) == len(ids), "every option has its own id", ", ".join(ids))
    empty = [f"{row.get('option', '?')}.{k}" for row in rows for k in FIVE + ["verdict"] if not filled(row.get(k))]
    r.ok(bool(rows) and not empty, "Options 3: every option is screened on all five tests, with a verdict",
         "empty: " + ", ".join(empty) if empty else "")
    odd = []
    for row in rows:
        cells, verdict = [str(row.get(k) or "").strip().lower() for k in FIVE], str(row.get("verdict") or "").strip().lower()
        if any(c not in ("pass", "fail") for c in cells) or verdict not in ("keep", "out"):
            odd.append(f"{row.get('option')}: each test is pass or fail, and the verdict is keep or out")
        elif ("fail" in cells) != (verdict == "out"):
            odd.append(f"{row.get('option')}: the verdict does not follow from the five tests")
        elif "fail" in cells and not filled(row.get("reason")):
            odd.append(f"{row.get('option')}: a failed test needs its reason")
    if not empty:
        r.ok(not odd, "Options 3: an option is out when it fails a test, and only then, and the reason is given", bad="; ".join(odd))
        kept = [row.get("option") for row in rows if str(row.get("verdict") or "").strip().lower() == "keep"]
        if not odd and len(kept) < 2:
            r.note(f"{len(kept)} option(s) passed the screen. With fewer than two there is nothing to compare: generate again in "
                   f"new directions, or take it to the person as 'no option fits'")
    return path


def check_test(run, r):
    plan, path = run.plan("test")
    if not r.ok(plan is not None, "the test plan exists", run.rel(path)):
        return path
    measures, crit, must = plan.get("measures") or [], *run.criteria()
    empty = [f"{m.get('id', '?')}.{k}" for m in measures for k in ("id", "criterion", "what", "how", "scale") if not filled(m.get(k))]
    r.ok(bool(measures) and not empty, "Test 1: every measure says what is measured, how, and on what scale or pass mark",
         "empty: " + ", ".join(empty) if empty else f"{len(measures)} measures")
    r.ok(filled(plan.get("analysis")), "Test 1: the analysis is fixed before any result")
    wanted = set(crit) | set(must)
    measured = {m.get("criterion") for m in measures}
    excused = {n.get("criterion") for n in plan.get("not_measured") or [] if filled(n.get("why"))}
    gap = sorted(wanted - measured - excused)
    r.ok(bool(wanted) and not gap, "every criterion of the pinned frame has a measure, or the plan says why it has none",
         "no measure and no reason for: " + ", ".join(gap) if gap else ("no criteria found in Part 2" if not wanted else ""))
    t = plan.get("tryout") or {}
    r.ok(all(filled(t.get(k)) for k in ("known_case", "must_fail_on")),
         "Test 2: the plan names a known case and the measure that case must fail")
    builders = plan.get("builders") or []
    opts = [b.get("option") for b in builders]
    r.ok(bool(builders) and len(set(opts)) == len(opts) and all(filled(b.get(k)) for b in builders for k in ("id", "option", "option_file", "model")),
         "one owner per option", "; ".join(f"{b.get('id')} owns {b.get('option')} ({b.get('model')})" for b in builders))
    r.ok(filled(plan.get("runs")), "Test 3: the plan says what is run for each option, so that what ran can be compared with it")
    r.ok(filled(plan.get("method")), "the plan carries its method statement")
    if len({family(b.get("model")) for b in builders}) > 1:
        r.note("builders are on different models: a difference between results can then come from the builder, not the option")
    return path


def check_tryout(run, r):
    own = run.p("raw/08-test/tryout.jsonl")
    files = [f for f in [own] + [run.work(e["label"], "tryout.jsonl") for e in run.live(role="tester")] if f.is_file()]
    if not r.ok(bool(files), "a try-out record exists", ", ".join(run.rel(f) for f in files),
                "none in a tester's folder and none in raw/08-test/tryout.jsonl"):
        return own
    rows, bad = [], []
    for f in files:
        got, off = jsonl(f)
        rows += got
        bad += [f"{run.rel(f)}:{i}" for i in off]
    r.ok(not bad, "every line of the record is valid", f"{len(rows)} lines", "bad lines: " + ", ".join(bad))
    want = ((run.plan("test")[0] or {}).get("tryout") or {}).get("must_fail_on")
    could_fail = [x for x in rows if x.get("expected") == "fail" and x.get("result") == "fail" and (not filled(want) or x.get("measure") == want)]
    r.ok(bool(could_fail), "Test 2: the test was tried on a known case and failed it, as it should",
         "; ".join(f"{x.get('case')} on {x.get('measure')}" for x in could_fail),
         f"no line with expected fail and result fail" + (f" on measure {want}" if filled(want) else ""))
    off = [x for x in rows if x.get("expected") != x.get("result")]
    r.ok(not off, "on every known case the test gave the expected result",
         bad="; ".join(f"{x.get('case')}: expected {x.get('expected')}, got {x.get('result')}" for x in off))
    return files[-1]


def check_scoring(run, r):
    plan, path = run.plan("scoring")
    if not r.ok(plan is not None, "the scoring plan exists", run.rel(path)):
        return path
    crit, must = run.criteria()
    pc = {c.get("id"): c for c in plan.get("criteria") or []}
    r.ok(filled(plan.get("version")), "Scoring 1: the criteria carry a version number", str(plan.get("version")))
    same = set(pc) == set(crit) and all(float(pc[c].get("weight", -1)) == crit[c] for c in crit)
    r.ok(bool(crit) and same, "Scoring 1: criteria and weights are the ones the person pinned",
         f"pinned: {crit}; plan: " + str({c: pc[c].get("weight") for c in pc}))
    r.ok({m.get("id") for m in plan.get("must_pass") or []} == set(must), "the must-pass criteria are the ones the person pinned",
         f"pinned: {must}; plan: {[m.get('id') for m in plan.get('must_pass') or []]}")
    empty = [f"{c}.{k}" for c in pc for k in ("text", "scale", "max") if not filled(pc[c].get(k))]
    r.ok(not empty, "every criterion has its text, its scale and its highest score", "empty: " + ", ".join(empty) if empty else "")
    seats, opts = plan.get("evaluators") or [], plan.get("options") or []
    r.ok(len(seats) >= 2 and all(filled(s.get("id")) and filled(s.get("model")) for s in seats),
         "at least two evaluator seats, each with a model", "; ".join(f"{s.get('id')} ({s.get('model')})" for s in seats))
    makers = {e["label"] for e in run.ledger() if e["event"] == "brief" and e.get("role") in ("generator", "builder", "tester")}
    r.ok(not {s.get("id") for s in seats} & makers, "Scoring 2: no evaluator seat is a generator or a builder of this run")
    blinds = [o.get("blind") for o in opts]
    r.ok(bool(opts) and all(map(filled, blinds)) and len(set(blinds)) == len(blinds) and not set(blinds) & {o.get("id") for o in opts},
         "Scoring 2: every option has its own blind label", "; ".join(f"{o.get('id')} -> {o.get('blind')}" for o in opts))
    rules = plan.get("rules") or {}
    r.ok(rules.get("one_option_per_session") is True and rules.get("names_hidden") is True,
         "Scoring 2 and 3: one option per session, alone, and names hidden", json.dumps(rules))
    r.ok(isinstance(plan.get("close_call_margin"), (int, float)), "the plan fixes what counts as a close call", str(plan.get("close_call_margin")))
    if len(seats) >= 2 and len({family(s.get("model")) for s in seats}) < 2:
        r.note("all evaluator seats are on one model. Put a seat on each model, so that one model's taste does not decide")
    return path


def packets_digest(run, plan):
    """One fingerprint for all packet files, so that a change after the check shows."""
    root, parts = run.p("raw/10-evaluate/packets"), []
    for o in (plan or {}).get("options") or []:
        folder = root / str(o.get("blind"))
        parts += [run.rel(f) + ":" + sha_file(f) for f in (sorted(folder.rglob("*")) if folder.is_dir() else []) if f.is_file()]
    return sha_text("\n".join(parts))


def run_names(run):
    """Labels and ids that would tell an evaluator who made an option."""
    names = {e["label"] for e in run.ledger() if e["event"] == "brief" and e.get("role") in ("generator", "builder", "tester", "screener")}
    for plan_name, key in (("options", "generators"), ("test", "builders"), ("scoring", "options")):
        names |= {x.get("id") for x in (run.plan(plan_name)[0] or {}).get(key) or []}
    return {str(n) for n in names if n}


def name_rx(names):
    return re.compile(r"(?<![\w-])(" + "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r")(?![\w-])", re.I)


def check_packets(run, r):
    plan, path = run.plan("scoring")
    root = run.p("raw/10-evaluate/packets")
    if not r.ok(plan is not None, "the scoring plan exists"):
        return path
    allowed = {str(w).lower() for w in plan.get("subject_words") or []}
    names = {n for n in run_names(run) | set(NAME_WORDS) | set(run.cfg.get("models", {}).values()) if n.lower() not in allowed}
    rx = name_rx(names)
    hits, unread, missing = [], 0, []
    for o in plan.get("options") or []:
        folder = root / str(o.get("blind"))
        files = [f for f in folder.rglob("*") if f.is_file()] if folder.is_dir() else []
        if not files:
            missing.append(str(o.get("blind")))
        for f in files:
            if rx.search(f.name):
                hits.append(f"{run.rel(f)}: file name")
            try:
                for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                    m = rx.search(line)
                    if m:
                        hits.append(f"{run.rel(f)}:{i}: '{m.group(1)}'")
            except UnicodeDecodeError:
                unread += 1
    r.ok(not missing, "every option has a packet under its blind label", bad="no packet for: " + ", ".join(missing))
    r.ok(not hits, "Scoring 2: no packet names an author, a model or an option's working id", bad="\n      ".join(hits[:12]))
    if allowed:
        r.note("words let through because the scoring plan lists them as the subject of this run: " + ", ".join(sorted(allowed)))
    if unread:
        r.note(f"{unread} packet files are not text and were not scanned: look at them yourself")
    return path


def check_claims(run, r):
    path = run.claims_file()
    if r.ok(path is not None, "an analyst has handed back", bad="record the analyst's hand-back with `back` first"):
        claims_checks(run, r, path)
    return path or run.p("checked/claims.md")


FORMS = {"search": check_search, "options": check_options, "screen": check_screen, "test": check_test,
         "tryout": check_tryout, "scoring": check_scoring, "packets": check_packets, "claims": check_claims}


def cmd_check(a):
    run, r = Run(a.run), Report(f"form check: {a.form}")
    path = FORMS[a.form](run, r)
    more = {"packets_sha": packets_digest(run, run.plan("scoring")[0])} if a.form == "packets" else {}
    sys.exit(r.done(run, "check", what=a.form, file=run.rel(path), sha=sha_file(path) if Path(path).is_file() else None, **more))


# ------------------------------------------------------------------ gates
def find_source(folder, name):
    name = str(name or "")
    if not name:
        return None
    direct = folder / name
    if direct.is_file():
        return direct
    hits = [f for f in folder.rglob("*") if f.is_file() and (f.stem == name or f.name == name)]
    return hits[0] if hits else None


def cmd_process(a):
    run = Run(a.run)
    first = a.step == "4"
    r = Report("step 4, Process: data gate and evidence table" if first else "step 9, Process results: data gate and comparison table")
    sheet, store, roles = ("finds.jsonl", "sources", ("collector",)) if first else ("results.jsonl", "evidence", ("builder", "tester"))
    need = ["id", "question", "source", "where", "source_date", "retrieved", "quote", "reports"] if first else \
        ["id", "option", "measure", "value", "evidence", "quote"]
    backs = run.backs()
    still_out = [e["label"] for e in run.ledger() if e["event"] == "brief" and e.get("role") in roles and e["label"] not in backs]
    kept, sent_back, broken, gaps, seen, ids, handed, dupes = [], [], [], [], set(), set(), set(), 0
    for e in [x for x in run.live() if x.get("role") in roles]:
        path = run.work(e["label"], sheet)
        if not path.is_file():
            if e["role"] != "tester":
                broken.append(f"{e['label']}: handed back without {sheet} in its folder")
            continue
        handed.add(e.get("entry"))
        rows, bad = jsonl(path)
        if bad:
            broken.append(f"{run.rel(path)}: lines that are not valid JSON: {bad}")
        for row in rows:
            rid = str(row.get("id", "?"))
            if row.get("none") or row.get("missing"):
                gaps.append(row)
                continue
            lacking = [k for k in need if not filled(row.get(k))]
            if lacking:
                sent_back.append(f"{rid}: empty field {', '.join(lacking)}")
                continue
            if rid in ids:
                sent_back.append(f"{rid}: this id is used twice")
                continue
            ids.add(rid)
            named = row["source" if first else "evidence"]
            src = find_source(run.work(e["label"], store), named)
            if src is None:
                sent_back.append(f"{rid}: no stored file named '{named}' in {run.rel(run.work(e['label'], store))}")
                continue
            text = norm(read(src))
            if not quote_in(str(row["quote"]), text):
                sent_back.append(f"{rid}: the quote is not in {run.rel(src)} word for word")
                continue
            flags = []
            if first:
                miss = figures_missing(str(row["reports"]), text)
                if miss:
                    flags.append("figures not in the stored source: " + ", ".join(miss))
                key = (sha_file(src), norm(str(row["quote"])))
                if key in seen:
                    dupes += 1
                    continue
                seen.add(key)
            elif norm(str(row["value"])) not in norm(str(row["quote"])):
                flags.append("the value is not in the quoted line")
            row["_flags"], row["_source"] = "; ".join(flags), run.rel(src)
            kept.append(row)
    r.ok(not broken, "every agent that handed back left a sheet that can be read", bad="\n      ".join(broken))
    r.ok(True, "data gate: an item is let in only with its source and date, and with its quote in the stored source word for word",
         f"{len(kept)} let in, {len(sent_back)} sent back")
    for item in sent_back[:60]:
        r.sent_back(item)
    if still_out:
        r.note("not read, because they have not handed back: " + ", ".join(still_out))
    if first:
        plan, _ = run.plan("search")
        tasks = [t.get("id") for t in (plan or {}).get("tasks") or []]
        silent = [t for t in tasks if t not in handed]
        r.ok(not silent, "every task of the search plan handed in a sheet, even if it found nothing",
             bad="no sheet from a collector that has handed back, for: " + ", ".join(map(str, silent)))
        answered = {q for row in kept for q in (row["question"] if isinstance(row["question"], list) else [row["question"]])}
        open_q = [q for q in run.questions() if q not in answered]
        if open_q:
            r.note("open gap: no accepted find for " + ", ".join(open_q) + ". Ask again (a fresh collector with the gap written down) or show it to the person as open.")
        if dupes:
            r.note(f"{dupes} duplicate finds dropped (same source text, same quote)")
        cols = ["id", "question", "source", "source_date", "kind", "bearing", "reports", "quote", "flags"]
        out = run.p("checked/evidence.tsv")
        kept.sort(key=lambda x: (str(x["question"]), str(x["id"])))
        body = [[str({"flags": x["_flags"], "source": x["_source"]}.get(c, x.get(c, ""))).replace("\t", " ").replace("\n", " ") for c in cols] for x in kept]
    else:
        plan, _ = run.plan("test")
        want = {(b.get("option"), m.get("id")) for b in (plan or {}).get("builders") or [] for m in (plan or {}).get("measures") or []}
        have = {(x["option"], x["measure"]) for x in kept}
        excused = {(g.get("option"), g.get("measure")) for g in gaps if filled(g.get("why"))}
        lost = sorted(map(str, want - have - excused))
        r.ok(not lost, "Test 3: every planned measure was run on every option, or the result row says why not",
             f"{len(have)} of {len(want)} planned results are in", "planned and not reported: " + ", ".join(lost))
        extra = sorted(map(str, have - want))
        departures = [f"not run: {g.get('option')} / {g.get('measure')}: {g.get('why')}" for g in gaps if filled(g.get("why"))]
        departures += [f"run but not planned: {e}" for e in extra]
        if departures:
            r.note("departures from the test plan, found by comparing the results with the plan:\n      " + "\n      ".join(departures))
        crit = {m.get("id"): m.get("criterion") for m in (plan or {}).get("measures") or []}
        cols = ["option", "measure", "criterion", "value", "unit", "note", "id", "evidence", "flags"]
        out = run.p("checked/comparison.tsv")
        for g in gaps:
            if filled(g.get("why")) and filled(g.get("option")) and filled(g.get("measure")):
                kept.append({"option": g["option"], "measure": g["measure"], "value": "not run", "note": g["why"], "id": g.get("id", ""),
                             "_flags": "departure from the test plan", "_source": ""})
        kept.sort(key=lambda x: (str(x["option"]), str(x["measure"])))
        body = [[str({"criterion": crit.get(x["measure"], ""), "flags": x["_flags"], "evidence": x["_source"]}.get(c, x.get(c, "")))
                 .replace("\t", " ").replace("\n", " ") for c in cols] for x in kept]
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        w.writerows(body)
    flagged = sum(1 for x in kept if x["_flags"])
    r.ok(True, "information gate: the table is built by code from the items that passed, so every row traces back to raw data",
         f"{run.rel(out)}: {len(body)} rows" + (f", {flagged} flagged for the checker" if flagged else ""))
    sys.exit(r.done(run, "gate", gate="data+information", step=a.step, rows=len(body), file=run.rel(out)))


def parse_claims(text):
    claims, cur, against = [], None, False
    for line in text.splitlines():
        m = re.match(r"^##\s+(K\d+)\.\s*(.*)", line)
        if m:
            cur, against = {"id": m.group(1), "head": m.group(2), "grade": "", "for": [], "against": []}, False
            claims.append(cur)
            continue
        if cur is None:
            continue
        if line.startswith("## "):
            cur = None
            continue
        g = re.match(r"^\s*Grade:\s*(.+)", line, re.I)
        if g:
            cur["grade"] = g.group(1).strip().lower()
        if re.match(r"^\s*(Against|Conditions)", line, re.I):
            against = True
        for ref in re.finditer(r"\[([^\]\s]+)\]((?:\s*«[^»]*»)+)", line):
            for q in re.findall(r"«([^»]*)»", ref.group(2)):
                cur["against" if against else "for"].append((ref.group(1), q))
    return claims


def claims_checks(run, r, draft):
    """The part of the knowledge gate that needs no judgment: quotes word for word, and grades within what is cited."""
    table = run.p("checked/evidence.tsv")
    if not (r.ok(draft.is_file(), "the claims file exists", run.rel(draft)) and r.ok(table.is_file(), "the evidence table exists")):
        return None
    rows = {x["id"]: x for x in csv.DictReader(open(table, encoding="utf-8"), delimiter="\t")}
    texts, claims, wrong, grades = {}, parse_claims(read(draft)), [], []
    r.ok(bool(claims), "the file holds claims under headings such as '## K1. ...'", f"{len(claims)} claims")
    for c in claims:
        sources = set()
        for side in ("for", "against"):
            for ref, quote in c[side]:
                row = rows.get(ref)
                if row is None:
                    wrong.append(f"{c['id']}: [{ref}] is not a row of the evidence table")
                    continue
                src = run.p(row["source"]) if run.p(row["source"]).is_file() else None
                if src and src not in texts:
                    texts[src] = norm(read(src))
                if not src or not quote_in(quote, texts[src]):
                    wrong.append(f"{c['id']}: [{ref}] «{quote[:60]}...» is not in the stored source word for word")
                elif side == "for":
                    sources.add(sha_text(texts[src]))
        c["sources"] = sorted({rows[ref]["source"] for side in ("for", "against") for ref, _ in c[side] if ref in rows})
        grade = c["grade"]
        level = next((g for g in ("well supported", "supported", "thin", "mixed") if grade.startswith(g)), None)
        floor = {"well supported": 3, "supported": 2, "thin": 0, "mixed": 0}.get(level)
        if level is None:
            grades.append(f"{c['id']}: no grade line (well supported, supported, thin or mixed)")
        elif len(sources) < floor:
            grades.append(f"{c['id']}: graded '{level}' on {len(sources)} independent source(s); that grade needs {floor}")
        if level in ("well supported", "supported") and not c["for"]:
            grades.append(f"{c['id']}: no quoted finding")
    r.ok(not wrong, "every quote under a claim is in its stored source word for word", bad="\n      ".join(wrong[:30]))
    r.ok(not grades, "every claim is graded, and no grade claims more sources than the claim cites", bad="\n      ".join(grades))
    r.note("code counts sources by their text. Whether two sources are independent (not one study told twice) is the verifier's call.")
    return claims


def verdicts_in(text):
    """The verifier's verdict per claim: lines such as 'K1: holds'. The first line for a claim counts."""
    out = {}
    for m in re.finditer(r"^\W*(K\d+)\W+(holds|overstated|not supported)\b", text, re.M | re.I):
        out.setdefault(m.group(1), m.group(2).lower())
    return out


def cmd_gate(a):
    run, r = Run(a.run), Report("knowledge gate, code part (step 5)")
    draft = run.find(a.file) if a.file else run.claims_file()
    claims = claims_checks(run, r, draft) if r.ok(draft is not None, "an analyst has handed back") else None
    if claims is None:
        sys.exit(r.done(run, "gate", gate="knowledge", step="5"))
    backs = run.backs()
    briefs = [e for e in run.ledger() if e["event"] == "brief" and e.get("step") == "05" and not backs.get(e["label"])]
    analysts = [b for b in briefs if b["role"] == "analyst"]
    checkers = [b for b in briefs if b["role"] == "verifier" and b["label"] in backs]
    r.ok(bool(checkers), "a separate agent has checked the claims and handed back", ", ".join(b["label"] for b in checkers))
    if analysts and checkers:
        r.ok(not {b["model"] for b in analysts} & {b["model"] for b in checkers}, "the checker ran on a different model from the analyst",
             f"analyst: {sorted({b['model'] for b in analysts})}; verifier: {sorted({b['model'] for b in checkers})}")
    report = run.work(checkers[-1]["label"], "verification.md") if checkers else None
    if report is not None and r.ok(report.is_file(), "the verifier's report exists", run.rel(report)):
        verdicts, ids = verdicts_in(read(report)), [c["id"] for c in claims]
        blind = [i for i in ids if i not in verdicts]
        r.ok(not blind, "every claim in the file has the verifier's verdict: a claim that nobody checked does not enter",
             ", ".join(f"{i} {verdicts[i]}" for i in ids if i in verdicts),
             "no line such as 'K1: holds' in the report for: " + ", ".join(blind))
        contested = [i for i in ids if verdicts.get(i) in ("overstated", "not supported")]
        m = re.search(r"^##\s+What the (?:review|check) changed[^\n]*\n(.*?)(?=^## |\Z)", read(draft), re.S | re.M | re.I)
        silent = [i for i in contested if not re.search(r"\b" + i + r"\b", m.group(1) if m else "")]
        r.ok(not silent, "every claim the verifier found overstated or not supported is taken up under '## What the review changed'",
             f"{len(contested)} contested" if contested else "none contested",
             "not taken up: " + ", ".join(silent) + ". Have a fresh agent in the analyst role revise the file from the draft and the "
             "report, and say there what changed for each of them and what stays in dispute")
    if not r.fails:
        shutil.copy(draft, run.p("checked/claims.md"))
        r.note("entered: checked/claims.md. 'Checked' is a status, not proof.")
    sys.exit(r.done(run, "gate", gate="knowledge", step="5", file=run.rel(draft), sha=sha_file(draft)))


def cmd_pack(a):
    """Build each evaluator packet by code: the option's description and its test results, under the blind label."""
    run, r = Run(a.run), Report("step 10: packets built by code")
    plan, tplan, table = run.plan("scoring")[0], run.plan("test")[0] or {}, run.p("checked/comparison.tsv")
    if not (r.ok(plan is not None, "the scoring plan exists") and r.ok(table.is_file(), "the comparison table exists (step 9)")):
        sys.exit(r.done(run, "pack"))
    rows = list(csv.DictReader(open(table, encoding="utf-8"), delimiter="\t"))
    measures = {m.get("id"): m for m in tplan.get("measures") or []}
    where = {b.get("option"): b.get("option_file") for b in tplan.get("builders") or []}
    rx, swapped = name_rx(run_names(run)), 0

    def clean(text):
        nonlocal swapped
        text, n = rx.subn("[name removed]", str(text))
        swapped += n
        return text.replace("\t", " ").replace("\n", " ")
    for o in plan.get("options") or []:
        folder = run.p("raw/10-evaluate/packets", str(o.get("blind")))
        if folder.is_dir() and any(folder.iterdir()):
            r.note(f"{o.get('blind')}: a packet is there already and was left as it is")
            continue
        src = run.find(where[o.get("id")]) if filled(where.get(o.get("id"))) else run.option_file(o.get("generator"))
        if not r.ok(src is not None and src.is_file(), f"{o.get('id')}: its description was found", run.rel(src) if src else ""):
            continue
        folder.mkdir(parents=True, exist_ok=True)
        text, n = rx.subn("[name removed]", read(src))
        swapped += n
        (folder / "option.md").write_text(text, encoding="utf-8")
        lines = [["measure", "criterion", "what_was_measured", "how", "scale_or_pass_mark", "result", "unit", "note"]]
        for row in rows:
            if row.get("option") == o.get("id"):
                m = measures.get(row.get("measure"), {})
                lines.append([row.get("measure", ""), row.get("criterion", ""), m.get("what", ""), m.get("how", ""), m.get("scale", ""),
                              row.get("value", ""), row.get("unit", ""), "; ".join(x for x in (row.get("note"), row.get("flags")) if x)])
        for n_m in tplan.get("not_measured") or []:
            lines.append(["-", n_m.get("criterion", ""), "not measured by the test", "", "", "not measured", "", n_m.get("why", "")])
        (folder / "results.tsv").write_text("\n".join("\t".join(clean(c) for c in line) for line in lines) + "\n", encoding="utf-8")
        r.ok(len(lines) > 1, f"{o.get('id')}: packet built under its blind label", f"{run.rel(folder)}: option.md, results.tsv ({len(lines) - 1} rows)",
             "no test result for this option in the comparison table")
    if swapped:
        r.note(f"{swapped} mentions of a generator, a builder or an option's working id were replaced with [name removed]")
    r.note("add what else an evaluator needs to see, such as a picture of what was built, then run `check packets`")
    sys.exit(r.done(run, "pack"))


# ------------------------------------------------------------------ trace checks
def order_ok(events, check_names, before, sha=None, packets=None):
    """Was the last run of each named check, before position `before` in the ledger, a PASS on the version in use?"""
    out = []
    for name in check_names:
        runs = [e for e in events[:before] if e["event"] == "check" and e.get("what") == name]
        if not runs or runs[-1].get("verdict") != "PASS":
            out.append(f"`check {name}` has not passed")
        elif sha and name in ("search", "options", "test", "scoring") and runs[-1].get("sha") != sha:
            out.append(f"the {name} plan changed after its last check: run `check {name}` again")
        elif packets and name == "packets" and runs[-1].get("packets_sha") != packets:
            out.append("the packets changed after their last check: run `check packets` again")
    return out


def trace_step(run, step, r, ts):
    events, backs = run.ledger(), run.backs()
    briefs = [(i, e) for i, e in enumerate(events) if e["event"] == "brief" and e.get("step") == step]
    back_at = {e["label"]: i for i, e in enumerate(events) if e["event"] == "back"}
    name = {"01": "Set direction", "02": "Plan the search", "03": "Collect", "05": "Analyse and verify", "06": "Frame the problem",
            "07": "Generate options", "08": "Build and test", "10": "Evaluate", "11": "Decide"}[step]
    if step == "01":
        said = [i for i, e in enumerate(events) if e["event"] == "said" and e.get("gate") == "1-answers"]
        all_briefs = [i for i, e in enumerate(events) if e["event"] == "brief"]
        r.ok(bool(said) and (not all_briefs or said[0] < all_briefs[0]), "step 1: the person answered before any agent was started",
             bad="no answer of the person is on record" if not said else "the first agent came before the person's answer")
        pins = [e for e in events if e["event"] == "pin" and e.get("part") == "1"]
        later = [e for e in events if e["event"] == "brief" and e.get("step", "00") >= "02"]
        r.ok(bool(pins) or not later, "step 1: the direction was pinned before work on it started")
    if not briefs:
        if step != "01":
            r.note(f"step {int(step)}, {name}: no agent was started")
        return
    out = [e["label"] for _, e in briefs if e["label"] not in backs]
    r.ok(not out, f"step {int(step)}, {name}: every agent that was started has handed back", f"{len(briefs)} agents", "still out: " + ", ".join(out))
    for _, e in briefs:
        if backs.get(e["label"]):
            r.note(f"{e['label']} was lost ({backs[e['label']]}): its work does not count")
    live = [(i, e) for i, e in briefs if not backs.get(e["label"])]
    orch = run.cfg.get("orchestrator_model", "unknown")
    for _, e in live:
        if e["role"] in CHECKERS and e["role"] != "verifier":
            if orch == "unknown":
                r.unchecked(f"{e['label']}: the checker is on a different model from the author", "the orchestrator's model is not on record: `loop orchestrator <run> <model>` records it")
            else:
                r.ok(e["model"] != orch, f"{e['label']}: the checker is on a different model from the author", f"author (orchestrator): {orch}; checker: {e['model']}")
        if e["model"] not in MODELS:
            r.note(f"{e['label']} was requested on '{e['model']}', which is not one of the two models of this run")
    plan_name = {"03": "search", "07": "options", "08": "test", "10": "scoring"}.get(step)
    plan = run.plan(plan_name)[0] if plan_name else None
    if plan_name:
        planned = [(i, e) for i, e in live if e.get("plan") == plan_name]
        problems = []
        for i, e in planned:
            problems += [f"{e['label']}: {x}" for x in order_ok(events, NEEDS[plan_name], i, e.get("plan_sha"))]
        r.ok(bool(planned) and not problems, f"step {int(step)}: the plan passed its form check before the agents built on it started",
             bad="\n      ".join(sorted(set(problems))[:10]) if problems else "no agent was started from the plan")
        if step == "03":
            entries = [e.get("entry") for _, e in planned]
            want = [t.get("id") for t in (plan or {}).get("tasks") or []]
            r.ok(set(want) <= set(entries), "step 3: every task of the plan was given to a collector", f"{len(want)} tasks", "not started: " + ", ".join(sorted(set(want) - set(entries))))
            tr = ((plan or {}).get("tryout") or {}).get("task")
            if len(planned) > 1:
                first_e, second_i = planned[0][1], planned[1][0]
                r.ok(first_e.get("entry") == tr and back_at.get(first_e["label"], 10 ** 9) < second_i,
                     "Search 3: the plan was tried on one task, which handed back before the others started",
                     f"first started: {first_e.get('entry')}; try-out task: {tr}")
        if step == "07":
            gens = [(i, e) for i, e in planned if e["role"] == "generator"]
            texts = {e["label"]: read(run.p(e["file"])).split("# 3. Your task")[-1].split("# 4. Where your work goes")[0] for _, e in gens}
            r.ok(len(set(texts.values())) == len(texts), "Options 2: the generators' tasks differ")
            leaks = [f"{a} names {b}'s folder" for a in texts for b in texts if a != b and f"raw/work/{b}/" in texts[a] + "/"]
            r.ok(not leaks, "Options 2: no generator was handed another's output", bad="; ".join(leaks))
            lost = [e["label"] for _, e in gens if e["label"] in backs and not run.work(e["label"], "option.md").is_file()]
            r.ok(not lost, "every generator that handed back left an option", bad="no option.md from: " + ", ".join(lost))
        if step == "10":
            seats, opts = (plan or {}).get("evaluators") or [], (plan or {}).get("options") or []
            want = {f"{x.get('id')}--{o.get('blind')}" for x in seats for o in opts}
            have = {f"{e.get('entry')}--{e.get('option')}" for _, e in planned}
            r.ok(want <= have, "Scoring 3: every seat was given every option, one per session", f"{len(want)} sessions", "not started: " + ", ".join(sorted(want - have)))
            checks = [e for e in events if e["event"] == "check" and e.get("what") == "packets"]
            r.ok(bool(checks) and checks[-1].get("packets_sha") == packets_digest(run, plan), "the packets are the ones that were checked",
                 bad="a packet changed after its last check")
    if step == "05":
        roles = {e["role"] for _, e in live}
        r.ok({"analyst", "verifier"} <= roles, "step 5: an analyst wrote the claims and a separate verifier checked them", ", ".join(sorted(roles)))
    if ts is None:
        r.unchecked(f"step {int(step)}: which model served each agent, and which files each agent opened",
                    "no agent transcripts were found, so this rests on the ledger alone. Pass --transcripts <folder> if the harness keeps them.")
        return
    for at, e in live:
        runs = ts.get(e["label"]) or []
        if not runs:
            r.ok(False, f"{e['label']}: its transcript was found", bad="the ledger records a start, and no transcript carries this TASK-ID")
            continue
        if len(runs) > 1:
            r.note(f"{len(runs)} transcripts carry the TASK-ID of {e['label']}: if a second agent was started on the same brief, the ledger does not show it")
        models, seen = sorted({m for t in runs for m in t["models"]}), touched(run, [c for t in runs for c in t["calls"]])
        want_id = run.cfg.get("models", {}).get(e["model"], e["model"])
        r.ok(bool(models) and all(want_id in m for m in models), f"{e['label']}: served by the model that was requested",
             f"requested {want_id}; served {', '.join(models) or 'unknown'}")
        r.ok(e["file"] in seen, f"{e['label']}: opened its brief")
        extra = []
        for t in runs:
            given = re.sub(r"<system-reminder>.*?</system-reminder>", " ", t.get("prompt", ""), flags=re.S)
            rest = " ".join(given.split()).replace(" ".join(prompt_for(run, e["label"]).split()), " ", 1).strip()
            if rest:
                extra.append(rest[:160])
        r.ok(not extra, f"{e['label']}: was given the printed prompt and nothing more",
             bad="text beyond the printed prompt reached this agent: «" + "» «".join(extra) + "». If you added it, the record no "
                 "longer shows what the agent was told: start the task again under a new label. If the harness added it, say so "
                 "to the person.")
        if e["role"] in APART:
            allowed = set(touched(run, [("brief", read(run.p(e["file"])))])) | {e["file"], run.rel(run.work(e["label"]))}
            outside = [f"{x} ({', '.join(sorted(seen[x]))})" for x in sorted(seen) if x not in allowed and not any(x.startswith(k + "/") for k in allowed)]
            r.ok(not outside, f"{e['label']}: named nothing in the run folder beyond its own folder and what its brief names",
                 bad="named in a tool call: " + ", ".join(outside[:8]) + ". Look at what the call did before you rely on this agent's work")
        must, what = [], ""
        if e["role"] == "evaluator":
            must, what = [run.rel(f) for f in run.p("raw/10-evaluate/packets", str(e.get("option"))).rglob("*") if f.is_file()], "every file of its packet"
        if e["role"] == "screener":
            must, what = [run.rel(f) for g in (plan or {}).get("generators") or [] for f in [run.option_file(g.get("id"))] if f], "every option"
        if e["role"] == "verifier":
            drafts = [x for k, x in enumerate(events) if k < at and x["event"] == "brief" and x.get("role") == "analyst" and x["label"] in backs and not backs[x["label"]]]
            table = run.p("checked/evidence.tsv")
            if drafts and table.is_file() and run.work(drafts[-1]["label"], "claims.md").is_file():
                rows = {x["id"]: x for x in csv.DictReader(open(table, encoding="utf-8"), delimiter="\t")}
                claims = parse_claims(read(run.work(drafts[-1]["label"], "claims.md")))
                must = sorted({rows[ref]["source"] for c in claims for side in ("for", "against") for ref, _ in c[side] if ref in rows})
                what = "every source that the claims cite"
        if what:
            r.ok(all(f in seen for f in must), f"{e['label']}: opened {what}", f"{len(must)} files",
                 f"{sum(f not in seen for f in must)} of {len(must)} not opened: " + ", ".join([f for f in must if f not in seen][:8]))


def cmd_trace(a):
    run = Run(a.run)
    steps = ["01", "02", "03", "05", "06", "07", "08", "10", "11"] if a.step == "all" else [a.step.zfill(2)]
    r, ts = Report("trace check: " + ", ".join(str(int(s)) for s in steps)), transcripts(run, a.transcripts)
    for s in steps:
        if s not in STEP_DIRS:
            sys.exit(f"no step {s} in this skill")
        trace_step(run, s, r, ts)
    sys.exit(r.done(run, "trace", steps=steps, transcripts=bool(ts)))


# ------------------------------------------------------------------ score, status
def cmd_score(a):
    run, r = Run(a.run), Report("step 10, Evaluate: totals and ranking by code")
    plan, _ = run.plan("scoring")
    if not r.ok(plan is not None, "the scoring plan exists"):
        sys.exit(r.done(run, "score"))
    late = order_ok(run.ledger(), ["scoring"], 10 ** 9, sha_file(run.plan("scoring")[1]))
    if not r.ok(not late, "the scoring plan passed its form check, in the version in use", bad="; ".join(late)):
        sys.exit(r.done(run, "score"))
    crit = {c["id"]: c for c in plan.get("criteria") or []}
    must = [m["id"] for m in plan.get("must_pass") or []]
    seats = {s["id"]: family(s.get("model")) for s in plan.get("evaluators") or []}
    opts = {o["blind"]: o for o in plan.get("options") or []}
    cells, problems = {}, []
    for e in run.live(role="evaluator"):
        path = run.work(e["label"], "sheet.tsv")
        if not path.is_file():
            problems.append(f"{e['label']}: handed back without sheet.tsv in its folder")
            continue
        for row in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
            key = (row.get("evaluator"), row.get("option"), row.get("criterion"))
            if (row.get("evaluator"), row.get("option")) != (e.get("entry"), e.get("option")):
                problems.append(f"{run.rel(path)}: a row is for {key[0]} and {key[1]}; this session was {e.get('entry')} on {e.get('option')}")
                continue
            if row.get("version") != plan.get("version"):
                problems.append(f"{run.rel(path)}: a row carries version '{row.get('version')}', the plan is {plan.get('version')}")
            if not filled(row.get("reason")):
                problems.append(f"{key}: no reason")
            cells[key] = (row.get("score") or "").strip()
    for s in seats:
        for o in opts:
            for c in list(crit) + must:
                v = cells.get((s, o, c))
                if v is None or v == "":
                    problems.append(f"no score: seat {s}, option {o}, criterion {c}")
                elif c in crit:
                    try:
                        if not 0 <= float(v) <= float(crit[c]["max"]):
                            problems.append(f"out of range: seat {s}, option {o}, criterion {c}: {v}")
                    except ValueError:
                        problems.append(f"not a number: seat {s}, option {o}, criterion {c}: {v}")
                elif v.lower() not in ("pass", "fail"):
                    problems.append(f"must-pass needs pass or fail: seat {s}, option {o}, criterion {c}: {v}")
    r.ok(not problems, "Scoring 1 and 3: every seat scored every option on every criterion, on the same criteria version",
         "\n      ".join(problems[:30]) if problems else f"{len(seats)} seats, {len(opts)} options, {len(crit) + len(must)} criteria")
    if problems:
        sys.exit(r.done(run, "score"))
    top = sum(float(c["weight"]) * float(c["max"]) for c in crit.values())
    table = []
    for o, meta in opts.items():
        per_seat = {s: sum(float(crit[c]["weight"]) * float(cells[(s, o, c)]) for c in crit) for s in seats}
        fails = [f"{s}:{m}" for s in seats for m in must if cells[(s, o, m)].lower() == "fail"]
        mean = sum(per_seat.values()) / len(per_seat)
        table.append({"option": meta.get("id"), "blind": o, "must_pass": "pass" if not fails else ("fail" if len(fails) == len(seats) * len(must) else "split: " + " ".join(fails)),
                      "mean": mean, "spread": max(per_seat.values()) - min(per_seat.values()), "seats": per_seat, "gen": meta.get("generator")})
    table.sort(key=lambda x: (x["must_pass"] == "fail", -x["mean"]))
    margin = float(plan.get("close_call_margin") or 0) * top
    alive = [x for x in table if x["must_pass"] != "fail"]
    for i, x in enumerate(table):
        x["rank"] = i + 1
        x["close"] = bool(alive) and x in alive and x is not alive[0] and alive[0]["mean"] - x["mean"] <= margin
    out = run.p("checked/ranking.tsv")
    with open(out, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["rank", "option", "blind", "must_pass", "mean_total", "of", "spread_between_seats", "close_call_with_leader"] + [f"total_{s}" for s in seats])
        for x in table:
            w.writerow([x["rank"], x["option"], x["blind"], x["must_pass"], f"{x['mean']:.1f}", f"{top:.0f}", f"{x['spread']:.1f}",
                        "yes" if x["close"] else "no"] + [f"{x['seats'][s]:.1f}" for s in seats])
    r.ok(True, "ranking written by code", run.rel(out))
    for x in table:
        r.note(f"{x['rank']}. {x['option']} ({x['blind']}): {x['mean']:.1f} of {top:.0f}; must-pass {x['must_pass']}; "
               f"spread between seats {x['spread']:.1f}" + ("; CLOSE CALL with the leader" if x["close"] else ""))
    split = [x["option"] for x in table if x["must_pass"].startswith("split")]
    if split:
        r.note("seats disagree on a must-pass criterion for: " + ", ".join(map(str, split)) + ". Show this to the person as dissent.")
    oplan, _ = run.plan("options")
    gen_model = {g.get("id"): family(g.get("model")) for g in (oplan or {}).get("generators") or []}
    cross = {}
    for x in table:
        gm = gen_model.get(x["gen"])
        for s, total in x["seats"].items():
            if gm:
                cross.setdefault((seats[s], gm), []).append(total)
    if len(cross) >= 2:
        r.note("mean total by (evaluator's model, model that wrote the option): " + "; ".join(
            f"{k[0]} on {k[1]}: {sum(v) / len(v):.1f}" for k, v in sorted(cross.items())) +
            ". A seat that scores its own model's options higher than the other seat does is a warning sign, not proof.")
    sys.exit(r.done(run, "score", file=run.rel(out), version=plan.get("version")))


def cmd_status(a):
    run = Run(a.run)
    events, pins = run.ledger(), run.pin_parts()
    print(f"run {run.id}: {run.cfg.get('title')}\nfolder: {run.root}\norchestrator's model: {run.cfg.get('orchestrator_model', 'unknown')}")
    print("pinned brief: " + "; ".join(f"{PARTS[n]}: {'pinned' if pins[n] else 'empty'}" for n in PARTS))
    print("the person's words on record: " + (", ".join(e["gate"] for e in events if e["event"] == "said") or "none"))
    backs = {e["label"] for e in events if e["event"] == "back"}
    by_step = {}
    for e in events:
        if e["event"] == "brief":
            by_step.setdefault(e["step"], []).append(e)
    for step in sorted(by_step):
        es = by_step[step]
        out = [e["label"] for e in es if e["label"] not in backs]
        models = {}
        for e in es:
            models[e["model"]] = models.get(e["model"], 0) + 1
        print(f"step {int(step)}: {len(es)} agents ({', '.join(f'{k} {v}' for k, v in sorted(models.items()))})" +
              (f"; still out: {', '.join(out)}" if out else "; all back"))
    used, budget = sum(len(v) for v in by_step.values()), run.cfg.get("budget_agent_runs")
    print(f"agent runs so far: {used}" + (f" of a budget of {budget}" if budget else " (no budget set)"))
    last = {}
    for e in events:
        if e["event"] in ("check", "gate", "trace", "score", "pack"):
            what = e.get("what") or (f"{e['gate']}, step {e.get('step')}" if e.get("gate") else ",".join(str(int(x)) for x in e.get("steps", [])))
            last[(e["event"], what)] = e
    for (kind, what), e in last.items():
        print(f"last {(kind + ' ' + what).strip()}: {e.get('verdict')}" + (f", {e['not_checked']} not checked" if e.get("not_checked") else "") +
              (f", {e['sent_back']} sent back" if e.get("sent_back") else "") + f" at {e['t']}")
    print("last events:")
    for e in events[-8:]:
        print("  " + e["t"] + " " + e["event"] + " " + " ".join(f"{k}={v}" for k, v in e.items() if k not in ("t", "event") and v is not None))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new"); p.add_argument("run"); p.add_argument("--title", required=True)
    p.add_argument("--orchestrator-model"); p.add_argument("--budget", type=int); p.set_defaults(fn=cmd_new)
    p = sub.add_parser("said"); p.add_argument("run"); p.add_argument("gate", choices=GATES_SAID); p.add_argument("file"); p.set_defaults(fn=cmd_said)
    p = sub.add_parser("pin"); p.add_argument("run"); p.add_argument("part", choices=list(PARTS)); p.add_argument("file"); p.set_defaults(fn=cmd_pin)
    p = sub.add_parser("brief"); p.add_argument("run"); p.add_argument("--label"); p.add_argument("--role"); p.add_argument("--step")
    p.add_argument("--model"); p.add_argument("--effort"); p.add_argument("--task"); p.add_argument("--plan", choices=["search", "options", "test", "scoring"])
    p.add_argument("--entry"); p.add_argument("--option"); p.add_argument("--pin-parts"); p.set_defaults(fn=cmd_brief)
    p = sub.add_parser("back"); p.add_argument("run"); p.add_argument("label"); p.add_argument("--file"); p.add_argument("--lost")
    p.set_defaults(fn=cmd_back)
    p = sub.add_parser("budget"); p.add_argument("run"); p.add_argument("runs", type=int); p.set_defaults(fn=cmd_budget)
    p = sub.add_parser("orchestrator"); p.add_argument("run"); p.add_argument("model"); p.set_defaults(fn=cmd_orchestrator)
    p = sub.add_parser("check"); p.add_argument("run"); p.add_argument("form", choices=list(FORMS)); p.set_defaults(fn=cmd_check)
    p = sub.add_parser("process"); p.add_argument("run"); p.add_argument("step", choices=["4", "9"]); p.set_defaults(fn=cmd_process)
    p = sub.add_parser("gate"); p.add_argument("run"); p.add_argument("gate", choices=["knowledge"]); p.add_argument("--file"); p.set_defaults(fn=cmd_gate)
    p = sub.add_parser("trace"); p.add_argument("run"); p.add_argument("step"); p.add_argument("--transcripts", default="auto"); p.set_defaults(fn=cmd_trace)
    p = sub.add_parser("pack"); p.add_argument("run"); p.set_defaults(fn=cmd_pack)
    p = sub.add_parser("score"); p.add_argument("run"); p.set_defaults(fn=cmd_score)
    p = sub.add_parser("status"); p.add_argument("run"); p.set_defaults(fn=cmd_status)
    a = ap.parse_args()
    try:
        a.fn(a)
    except (KeyError, AttributeError, TypeError, ValueError) as err:
        import traceback
        line = traceback.extract_tb(err.__traceback__)[-1].lineno
        sys.exit(f"could not read a file as its form expects ({type(err).__name__}: {err}; loop.py line {line}). Compare the "
                 f"file with its form in assets/forms and with references/record.md. Nothing was entered.")


if __name__ == "__main__":
    main()
