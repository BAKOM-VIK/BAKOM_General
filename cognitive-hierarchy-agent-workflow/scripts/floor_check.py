#!/usr/bin/env python3
"""Checks of the method layer's floors against records and traces. Fixed code: same input, same verdict.
It reads records and agent transcripts; it never asks an agent what it did.

usage:
  python3 -I floor_check.py generate-pre  <method-statement.json>
  python3 -I floor_check.py generate-post <method-statement.json> <subagents_dir> <specs_dir>
  python3 -I floor_check.py screen        <method-statement.json> <screen.tsv>
  python3 -I floor_check.py test-pre      <test-plan.json>
  python3 -I floor_check.py test-post     <test-plan.json> <subagents_dir> <rooms.tsv> <marker_regex>
  python3 -I floor_check.py evaluate      <eval-plan.json> <subagents_dir> <scores.tsv>

Each line of output is one part of a floor: PASS or FAIL, what was looked at, and what was found.
Exit code 1 if any part fails.
"""
import csv
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

RESULTS = []


def say(ok, part, found):
    RESULTS.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {part}\n      {found}")


def iso(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def mtime(path):
    return datetime.fromtimestamp(os.path.getmtime(path), tz=timezone.utc)


def entries(path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(p.get("text", "") for p in content or [] if isinstance(p, dict) and p.get("type") == "text")


def agents(sub_dir, marker):
    """label -> {start, end, first, calls[(ts, tool, input)], models}; the latest agent wins for a repeated label."""
    rx, out = re.compile(marker), {}
    for path in sorted(Path(sub_dir).glob("agent-*.jsonl")):
        first, start, end, calls, models = None, None, None, [], set()
        for e in entries(path):
            msg, ts = e.get("message") or {}, e.get("timestamp")
            if ts:
                end = ts
            if first is None and msg.get("role") == "user":
                first, start = text_of(msg.get("content")), ts
            if msg.get("role") == "assistant":
                if msg.get("model"):
                    models.add(msg["model"])
                for part in msg.get("content") or []:
                    if isinstance(part, dict) and part.get("type") == "tool_use":
                        calls.append((ts, part.get("name", "?"), part.get("input") or {}))
        m = rx.search(first or "")
        if not m:
            continue
        label = m.group(1)
        if label not in out or (start or "") > (out[label]["start"] or ""):
            out[label] = {"start": start, "end": end, "first": first, "calls": calls, "models": sorted(models)}
    return out


def paths_touched(calls):
    """Every file path an agent named in a tool call (Read, Write, Edit, or inside a shell command)."""
    seen = []
    for ts, name, inp in calls:
        blob = json.dumps(inp)
        for p in re.findall(r"/[\w./\-]+\.(?:md|png|json|tsv|txt|html|js|py)", blob):
            seen.append((ts, name, p))
    return seen


# ---------------------------------------------------------------- generate
def generate_pre(argv):
    ms_path = Path(argv[0])
    ms = json.loads(ms_path.read_text(encoding="utf-8"))
    dirs = ms.get("directions") or []
    names = [d.get("name", "").strip().lower() for d in dirs]
    say(len(dirs) >= 3 and len(set(names)) == len(names) and all(names),
        "Generate 1: the directions are set, at least three, all different",
        f"{len(dirs)} directions: {', '.join(d.get('name', '?') for d in dirs)}")
    say(bool((ms.get("spread_on_purpose") or "").strip()),
        "Generate 1: the statement says along what the directions are spread",
        (ms.get("spread_on_purpose") or "(empty)")[:160])
    gens = ms.get("generators") or []
    used = [g.get("direction") for g in gens]
    say(len(gens) >= 3 and len(set(used)) == len(used) and set(used) <= {d.get("id") for d in dirs},
        "Generate 2: a different direction per generator",
        "; ".join(f"{g.get('id')}→{g.get('direction')} ({g.get('model')})" for g in gens))
    briefs = []
    for g in gens:
        bp = ms_path.parent / g.get("brief", "")
        briefs.append(bp.read_text(encoding="utf-8") if bp.is_file() else None)
    say(all(b is not None for b in briefs) and len(set(briefs)) == len(briefs),
        "Generate 2: one brief per generator, and the briefs differ",
        f"{sum(b is not None for b in briefs)} of {len(gens)} brief files found; distinct texts: {len(set(b for b in briefs if b))}")
    rules = ms.get("rules") or {}
    say(rules.get("refinement_rounds_before_screen") == 0 and rules.get("keep_or_discard_before_screen") is False
        and rules.get("generators_see_each_other") is False,
        "Generate 2: no refining, no keep-or-discard, no sight of each other before the screen (as stated)",
        json.dumps(rules))
    tests = [t.lower() for t in (ms.get("screen") or {}).get("tests") or []]
    say(tests == ["feasible", "acceptable", "suitable", "complete", "distinct"],
        "Generate 3: the screen names the five tests", ", ".join(tests) or "(none)")


def generate_post(argv):
    ms_path, sub_dir, specs_dir = Path(argv[0]), argv[1], Path(argv[2])
    ms = json.loads(ms_path.read_text(encoding="utf-8"))
    ag = agents(sub_dir, r"GENERATOR-TASK:\s*(\S+)")
    gens = ms.get("generators") or []
    missing = [g["id"] for g in gens if g["id"] not in ag]
    say(not missing, "every generator named in the statement ran", f"ran: {', '.join(sorted(ag))}; missing: {', '.join(missing) or 'none'}")
    if missing:
        return
    first_start = min(iso(ag[g["id"]]["start"]) for g in gens)
    first_end = min(iso(ag[g["id"]]["end"]) for g in gens)
    last_start = max(iso(ag[g["id"]]["start"]) for g in gens)
    say(mtime(ms_path) < first_start,
        "Generate 1: the directions were set before the first generator started",
        f"statement last written {mtime(ms_path):%H:%M:%S}, first generator started {first_start:%H:%M:%S}")
    ok, notes = True, []
    for g in gens:
        brief = (ms_path.parent / g["brief"]).read_text(encoding="utf-8").strip()
        handed = ag[g["id"]]["first"].strip()
        same = handed == brief
        ok &= same
        notes.append(f"{g['id']}: {'handed exactly its brief' if same else 'handed text differs from its brief file'} ({', '.join(ag[g['id']]['models'])})")
    say(ok, "Generate 2: each generator was handed its own brief and nothing else", "; ".join(notes))
    say(last_start < first_end,
        "Generate 2: no generator could have been handed another's output (all started before any finished)",
        f"last start {last_start:%H:%M:%S}, first finish {first_end:%H:%M:%S}")
    ok, notes = True, []
    for g in gens:
        others = {f"option-{o['id']}" for o in gens if o["id"] != g["id"]}
        opened = sorted({p for _, _, p in paths_touched(ag[g["id"]]["calls"]) if any(o in p for o in others)})
        ok &= not opened
        notes.append(f"{g['id']}: {'none' if not opened else ', '.join(Path(p).name for p in opened)}")
    say(ok, "Generate 2: no generator opened another option's spec (from the traces)", "other specs named in tool calls — " + "; ".join(notes))
    specs = {g["id"]: specs_dir / f"option-{g['id']}.md" for g in gens}
    say(all(p.is_file() and p.stat().st_size > 400 for p in specs.values()),
        "every generator left its record (a spec file)",
        "; ".join(f"{k}: {p.stat().st_size if p.is_file() else 0} bytes" for k, p in specs.items()))


def screen(argv):
    ms = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    rows = list(csv.DictReader(open(argv[1], encoding="utf-8"), delimiter="\t"))
    tests = (ms.get("screen") or {}).get("tests") or []
    ids = {g["id"] for g in ms.get("generators") or []}
    got = {r.get("option", "") for r in rows}
    say(ids <= got, "Generate 3: every option from a generator is in the screen",
        f"in the screen: {', '.join(sorted(got))}; from generators: {', '.join(sorted(ids))}")
    empty = [(r.get("option"), t) for r in rows for t in tests + ["verdict"] if not (r.get(t) or "").strip()]
    say(not empty, "Generate 3: every option has an entry for each of the five tests and a verdict",
        f"{len(rows)} options x {len(tests)} tests; empty cells: {empty or 'none'}")


# ---------------------------------------------------------------- test plan
def test_pre(argv):
    plan = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    need = ["measures", "analysis", "thresholds", "readers", "pictures", "tryout"]
    miss = [k for k in need if not plan.get(k)]
    say(not miss, "Test 1: measures, analysis and thresholds are written down on the form", f"missing fields: {miss or 'none'}")
    known = (plan.get("tryout") or {}).get("known_cases") or []
    must_fail = [k for k in known if k.get("expected") in ("fails", "scores lower")]
    say(len(known) >= 2 and len(must_fail) >= 1,
        "Test 2: the try-out names known cases, at least one of which the instrument must fail or score lower",
        "; ".join(f"{k.get('case')}: {k.get('expected')}" for k in known) or "(none)")
    say(bool((plan.get("tryout") or {}).get("if_the_instrument_cannot_tell_them_apart")),
        "Test 2: the plan says what happens if the instrument cannot tell the known cases apart",
        ((plan.get("tryout") or {}).get("if_the_instrument_cannot_tell_them_apart") or "(empty)")[:170])


def test_post(argv):
    plan_path, sub_dir, rooms_tsv, marker = Path(argv[0]), argv[1], argv[2], argv[3]
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    ag = agents(sub_dir, marker)
    rooms = [l.rstrip("\n").split("\t") for l in open(rooms_tsv, encoding="utf-8") if l.strip()]
    ran = [r for r in rooms if r[0] in ag]
    say(len(ran) == len(rooms), "every planned reader ran", f"planned {len(rooms)}, found in the traces {len(ran)}")
    if not ran:
        return
    first = min(iso(ag[r[0]]["start"]) for r in ran)
    say(mtime(plan_path) < first, "Test 1: the plan is older than the first reader's start",
        f"plan last written {mtime(plan_path):%H:%M:%S}, first reader started {first:%H:%M:%S}")
    phase = argv[4] if len(argv) > 4 else None
    if plan.get("runs"):
        planned = {(r["picture"], r["reader"]) for r in plan["runs"] if phase is None or r.get("phase") == phase}
    else:
        planned = {(p, m) for p in plan.get("pictures", []) for m in plan.get("readers", [])}
    did = {(r[1], r[2]) for r in ran}
    # the model that actually served each reader, from the trace
    served = {r[0]: ", ".join(ag[r[0]]["models"]) for r in ran}
    wrong = [f"{r[0]}: planned {r[2]}, served by {served[r[0]]}" for r in ran if r[2] not in served[r[0]]]
    say(not wrong, "Test 3: each reader ran on the model the plan names (from the traces)", "; ".join(wrong) or "all as planned")
    say(planned == did, "Test 3: what ran matches the plan (pictures x readers)",
        f"planned and not run: {sorted(planned - did) or 'none'}; run and not planned: {sorted(did - planned) or 'none'}")
    ok, notes = True, []
    for room, pic, reader in ran:
        calls = ag[room]["calls"]
        touched = paths_touched(calls)
        outside = sorted({p for _, _, p in touched if f"/{room}/" not in p})
        t_first_answer = next((ts for ts, name, inp in calls if "answers-first-view" in json.dumps(inp) and name in ("Write", "Bash", "Edit")), None)
        t_first_band = next((ts for ts, name, inp in calls if re.search(r"band-\d|task-full", json.dumps(inp))), None)
        order_ok = t_first_answer is not None and (t_first_band is None or t_first_answer < t_first_band)
        ok &= (not outside) and order_ok
        notes.append(f"{room}: outside files {len(outside)}{' ' + str([Path(p).name for p in outside][:3]) if outside else ''}, first-view answers before the second task or any band: {'yes' if order_ok else 'NO'}")
    say(ok, "readers opened only their own room and answered the first view before opening the second task or a band (from the traces)", "; ".join(notes))


# ---------------------------------------------------------------- evaluate
def evaluate(argv):
    plan_path, sub_dir, scores_tsv = Path(argv[0]), argv[1], argv[2]
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    ag = agents(sub_dir, r"EVALUATOR-TASK:\s*(\S+)")
    evs = plan.get("evaluators") or []
    crit = Path(plan["criteria_file"])
    missing = [e["id"] for e in evs if e["id"] not in ag]
    say(not missing, "every evaluator named in the plan ran", f"ran: {', '.join(sorted(ag))}; missing: {missing or 'none'}")
    if missing:
        return
    first = min(iso(ag[e["id"]]["start"]) for e in evs)
    opt_made = datetime.fromisoformat(plan["first_option_existed_at"])
    say(mtime(crit) < first, "Evaluate 1: the criteria version is older than the first opening of an option by an evaluator",
        f"criteria {plan.get('criteria_version')} last written {mtime(crit):%H:%M:%S}, first evaluator started {first:%H:%M:%S}")
    say(mtime(crit) < opt_made, "Evaluate 1 (stricter, own): the criteria version is older than the first option itself",
        f"criteria last written {mtime(crit):%H:%M:%S}, first option existed {opt_made:%H:%M:%S}")
    authors = set(plan.get("authors") or [])
    names = [n.lower() for n in plan.get("names_that_must_not_appear") or []]
    ok, notes = True, []
    for e in evs:
        a = ag[e["id"]]
        leak = [n for n in names if n in a["first"].lower()]
        touched = paths_touched(a["calls"])
        outside = sorted({p for _, _, p in touched if plan["packet_dir"] not in p})
        ok &= (e["id"] not in authors) and not leak and not outside
        notes.append(f"{e['id']} ({', '.join(a['models'])}): names in its task {leak or 'none'}, files outside the packet {[Path(p).name for p in outside] or 'none'}")
    say(ok, "Evaluate 2: evaluators built nothing, were given no names, and opened only the packet (from the traces)", "; ".join(notes))
    opts = plan.get("options") or []
    ok, notes = True, []
    single = bool(plan.get("one_picture_per_session"))
    for e in evs:
        opened = {o for o in opts for _, name, p in paths_touched(ag[e["id"]]["calls"]) if name == "Read" and Path(p).name.split(".")[0] == o}
        want_open = {e["picture"]} if single else set(opts)
        ok &= opened == want_open
        notes.append(f"{e['id']}: opened {sorted(opened)}" + ("" if opened == want_open else f" WANTED {sorted(want_open)}"))
    if single:
        covered = {}
        for e in evs:
            covered.setdefault(e["picture"], set()).add(e["model"])
        models = {e["model"] for e in evs}
        short = sorted(o for o in opts if covered.get(o, set()) != models)
        say(not short, "Evaluate 3: every picture was given to one session of every model", f"pictures {len(opts)}, models {sorted(models)}; not fully covered: {short or 'none'}")
    say(ok, "Evaluate 3: every session opened exactly the picture it was given" if single else "Evaluate 3: every evaluator opened every option (from the traces)", "; ".join(notes))
    rows = list(csv.DictReader(open(scores_tsv, encoding="utf-8"), delimiter="\t"))
    want = {(e["id"], o, c) for e in evs for o in ([e["picture"]] if single else opts) for c in plan.get("judged_criteria") or []}
    have = {(r["evaluator"], r["option"], r["criterion"]) for r in rows if (r.get("score") or "").strip() != ""}
    say(want <= have, "Evaluate 3: every option is scored on every judged criterion by every evaluator",
        f"cells wanted {len(want)}, filled {len(want & have)}; missing: {sorted(want - have)[:6] or 'none'}")


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    {"generate-pre": generate_pre, "generate-post": generate_post, "screen": screen,
     "test-pre": test_pre, "test-post": test_post, "evaluate": evaluate}[mode](rest)
    print(f"\n{sum(RESULTS)} of {len(RESULTS)} parts pass")
    sys.exit(0 if all(RESULTS) else 1)
