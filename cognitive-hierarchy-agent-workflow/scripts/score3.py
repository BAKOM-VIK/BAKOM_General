#!/usr/bin/env python3
"""Score reader sheets of loop 3 against the keys. Fixed code: same input, same output.
usage: python3 -I score3.py <questions-first.json> <questions-full.json> <sheets_dir> [<sheets_dir> ...]
                            [--judged <judged.tsv>] [--misses <out.tsv>] [--json <out.json>] [--only-pictures a,b,c]

Sheets are named reader-<picture>-<reader>.first.md and reader-<picture>-<reader>.full.md, with lines "<id>: answer".
Sheets of the picture "nopicture" are the guessers: every point that either of them earns is removed from the
scoring of every sheet (both from the points hit and from the points possible). Raw and adjusted scores are printed.
--judged: tab-separated sheet, question id, point, verdict; a point with verdict "accept" counts as hit.
--misses: writes every point that counts and was missed, with the answer text, for a blind judge."""
import json, os, re, sys
from pathlib import Path

args = sys.argv[1:]
def opt(name):
    if name in args:
        i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return None
judged_path, misses_path, json_path, only = opt("--judged"), opt("--misses"), opt("--json"), opt("--only-pictures")
qfirst = json.loads(Path(args[0]).read_text(encoding="utf-8"))
qfull = json.loads(Path(args[1]).read_text(encoding="utf-8"))
sheet_dirs = args[2:]
PART = {"first": qfirst["questions"], "full": qfull["questions"]}
Q = {q["id"]: q for part in PART.values() for q in part}
BASE = ("loop1", "loop2", "loop1worse", "loop1less")
def asked(picture, part):
    return ("V" if part == "first" else "KL") if picture in BASE else ("VW" if part == "first" else "MKLN")
GROUPS = "VWMKLN"

def parse(path, ids):
    id_re = re.compile(r"^\W*(" + "|".join(sorted(ids, key=len, reverse=True)) + r")\s*[:.)\-]\s*(.*)$")
    ans, cur = {}, None
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        m = id_re.match(line.strip().lstrip("*#").strip())
        if m:
            cur = m.group(1); ans[cur] = m.group(2).strip().strip("*").strip()
        elif cur and line.strip():
            ans[cur] += " " + line.strip()
    return ans

def points_of(q):
    t = q.get("type", "points")
    if t == "report": return []
    if t == "points": return [f"p{i}" for i in range(len(q["points"]))]
    if t == "order": return ["s:" + s for s in q["steps"]] + ["order"]
    return ["x"]

def describe(q, pk):
    t = q.get("type", "points")
    if t == "points": return " | ".join(q["points"][int(pk[1:])])
    if t == "order": return "the main flow in order" if pk == "order" else "names the step " + pk[2:]
    return "expected: " + q["expect"]

def hits(q, a):
    t = q.get("type", "points")
    low = (a or "").lower().replace("’", "'")
    if not a or t == "report": return set()
    if t == "points":
        return {f"p{i}" for i, alts in enumerate(q["points"]) if any(re.search(p, low) for p in alts)}
    if t == "choice":
        pos = {w: low.find(w) for w in ("person", "agent", "code")}
        named = [w for w, p in sorted(pos.items(), key=lambda kv: kv[1]) if p >= 0]
        return {"x"} if named and named[0] == q["expect"] else set()
    if t == "yesno":
        m = re.match(r"\W*(not shown|yes|no)\b", low)
        return {"x"} if m and m.group(1) == q["expect"] else set()
    if t == "order":
        steps = q["steps"]
        items = [s.strip(" .*`") for s in re.split(r",|;|→|->|\n|\d+[.)]", low) if s.strip(" .*`")]
        seq = []
        for it in items:
            it = it.replace("analyze", "analyse")
            for s in sorted(steps, key=len, reverse=True):
                if s in it:
                    seq.append(s); break
        out = {"s:" + s for s in set(seq)}
        if seq == steps: out.add("order")
        return out

# ---- read every sheet
sheets = {}   # (picture, reader) -> {"ans": {id: text}, "hit": {(id, pk): 0/1}}
for d in sheet_dirs:
    for f in sorted(os.listdir(d)):
        m = re.match(r"reader-(.+)-([a-z0-9]+)\.(first|full)\.md$", f)
        if not m: continue
        pic, reader, part = m.groups()
        s = sheets.setdefault((pic, reader), {"ans": {}, "hit": {}, "missing": []})
        ids = [q["id"] for q in PART[part] if q["id"][0] in asked(pic, part) + "F"]
        ans = parse(os.path.join(d, f), ids)
        s["ans"].update(ans)
        for q in PART[part]:
            if q["id"][0] not in asked(pic, part): continue
            if q["id"] not in ans: s["missing"].append(q["id"])
            h = hits(q, ans.get(q["id"], ""))
            for pk in points_of(q):
                s["hit"][(q["id"], pk)] = 1 if pk in h else 0
if only:
    keep = set(only.split(",")) | {"nopicture", "nopicture2"}
    sheets = {k: v for k, v in sheets.items() if k[0] in keep}

judged = {}
if judged_path and os.path.isfile(judged_path):
    for line in open(judged_path, encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        if len(c) >= 4 and c[3].strip().lower() == "accept":
            judged[(c[0], c[1], c[2])] = 1
accepted = 0
for (pic, reader), s in sheets.items():
    for (qid, pk), v in list(s["hit"].items()):
        if not v and (f"{pic}-{reader}", qid, pk) in judged:
            s["hit"][(qid, pk)] = 1; accepted += 1

guessed = set()
for (pic, reader), s in sheets.items():
    # the try-out's no-picture sessions count for every group but N; the sessions run on the rewritten group N count for N only
    if pic == "nopicture":
        guessed |= {k for k, v in s["hit"].items() if v and k[0][0] != "N"}
    if pic == "nopicture2":
        guessed |= {k for k, v in s["hit"].items() if v and k[0][0] == "N"}

def tally(hitmaps, group, adjusted):
    h = n = 0
    for hm in hitmaps:
        for (qid, pk), v in hm.items():
            if qid[0] != group: continue
            if adjusted and (qid, pk) in guessed: continue
            h += v; n += 1
    return h, n
def share(h, n): return (h / n) if n else None
def fmt(h, n): return f"{h}/{n}" if n else "-"

out = {"guessed": sorted(f"{q}.{p}" for q, p in guessed), "sheets": {}, "pictures": {}, "judge_accepted": accepted}
print(f"POINTS A NO-PICTURE SESSION EARNED (removed from every sheet): {len(guessed)}")
by_q = {}
for q, p in sorted(guessed): by_q.setdefault(q, []).append(p)
print("  " + "; ".join(f"{q}: {','.join(ps)}" for q, ps in by_q.items()))
for g in GROUPS:
    allp = [(q["id"], pk) for part in PART.values() for q in part if q["id"][0] == g for pk in points_of(q)]
    left = [k for k in allp if k not in guessed]
    print(f"  group {g}: {len(allp)} points a reader, {len(left)} left after removal" + ("   <-- fewer than half left" if len(left) * 2 < len(allp) else ""))
    out.setdefault("groups", {})[g] = {"points": len(allp), "left": len(left)}
print()
print("PER SHEET  raw | after removal")
print(f"{'sheet':<22}" + "".join(f"{g + ' raw':>9}{g + ' adj':>9}" for g in GROUPS) + "   not answered")
for (pic, reader), s in sorted(sheets.items()):
    row = f"{pic + '-' + reader:<22}"
    rec = {}
    for g in GROUPS:
        r, a = tally([s["hit"]], g, False), tally([s["hit"]], g, True)
        row += f"{fmt(*r):>9}{fmt(*a):>9}"
        rec[g] = {"raw": r, "adj": a}
    print(row + "   " + (",".join(s["missing"]) or "-"))
    out["sheets"][f"{pic}-{reader}"] = rec
print()
print("PER PICTURE (its readers together), after removal; S1 = 10 x share of V; M1 = share of M; M2 = share of K")
pics = sorted({p for p, _ in sheets if not p.startswith("nopicture")})
for pic in pics:
    hms = [s["hit"] for (p, r), s in sheets.items() if p == pic]
    readers = sorted(r for (p, r) in sheets if p == pic)
    rec = {"readers": readers}
    line = f"{pic:<12} readers {','.join(readers):<14}"
    for g in GROUPS:
        r, a = tally(hms, g, False), tally(hms, g, True)
        rec[g] = {"raw": r, "adj": a, "raw_share": share(*r), "adj_share": share(*a)}
    v = rec["V"]
    rec["S1"] = None if v["adj_share"] is None else round(10 * v["adj_share"], 2)
    rec["S1_raw"] = None if v["raw_share"] is None else round(10 * v["raw_share"], 2)
    rec["S1_per_reader"] = {r: (lambda t: None if not t[1] else round(10 * t[0] / t[1], 2))(tally([sheets[(pic, r)]["hit"]], "V", True)) for r in readers}
    pct = lambda x: "-" if x is None else f"{100 * x:.1f}%"
    line += f" S1 {rec['S1']} (raw {rec['S1_raw']}; per reader {rec['S1_per_reader']})  M1 {pct(rec['M']['adj_share'])} (raw {pct(rec['M']['raw_share'])})  M2 {pct(rec['K']['adj_share'])} (raw {pct(rec['K']['raw_share'])})"
    line += f"  | recorded: W {fmt(*rec['W']['adj'])}  L {fmt(*rec['L']['adj'])}  N {fmt(*rec['N']['adj'])}"
    print(line)
    out["pictures"][pic] = rec
if judged_path:
    print(f"\npoints counted on the judge's word: {accepted}")

if misses_path:
    import random
    rows = []
    for (pic, reader), s in sorted(sheets.items()):
        if pic.startswith("nopicture"): continue
        for (qid, pk), v in s["hit"].items():
            if v or (qid, pk) in guessed or pk.startswith("s:") or pk == "order": continue
            a = s["ans"].get(qid, "")
            if not a.strip() or re.match(r"\W*not shown\W*$", a.strip().lower()): continue
            rows.append((f"{pic}-{reader}", qid, pk, describe(Q[qid], pk), Q[qid]["q"], a))
    random.Random(2718).shuffle(rows)
    with open(misses_path, "w", encoding="utf-8") as fh, open(misses_path + ".private", "w", encoding="utf-8") as pv:
        for i, (sheet, qid, pk, desc, qtext, a) in enumerate(rows, 1):
            fh.write(f"m{i:03d}\t{qid}\t{pk}\t{qtext}\t{desc}\t{a}\n")
            pv.write(f"m{i:03d}\t{sheet}\t{qid}\t{pk}\n")
    print(f"\n{len(rows)} missed points with an answer written to {misses_path} (sheet names kept apart in {misses_path}.private)")
if json_path:
    Path(json_path).write_text(json.dumps(out, indent=1, default=list), encoding="utf-8")
