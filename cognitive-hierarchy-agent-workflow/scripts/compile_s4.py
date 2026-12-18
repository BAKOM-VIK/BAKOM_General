#!/usr/bin/env python3
"""Collect the first-impression scores and work out S4 per picture.
usage: python3 -I compile_s4.py <eval_dir> [--json <out.json>]
Reads <eval_dir>/packets/<session>/scores.md, writes <eval_dir>/scores.tsv, decodes the code names and prints S4:
per model the mean of its two scores; S4 the mean of the two models; a gap of more than 3 between the models is flagged."""
import json, re, sys
from pathlib import Path
ev = Path(sys.argv[1])
plan = json.loads((ev / "eval-plan.json").read_text(encoding="utf-8"))
code = dict(l.rstrip("\n").split("\t") for l in open(ev / "code-names.tsv", encoding="utf-8") if l.strip())
rows, per, reasons = ["evaluator\toption\tcriterion\tscore"], {}, []
for s in plan["evaluators"]:
    f = ev / "packets" / s["id"] / "scores.md"
    txt = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""
    for c in plan["judged_criteria"]:
        m = re.search(rf"^\W*{c}\W*[:=]\s*(\d+(?:\.\d+)?)", txt, re.M | re.I)
        rows.append(f"{s['id']}\t{s['picture']}\t{c}\t{m.group(1) if m else ''}")
        if m:
            per.setdefault(code[s["picture"]], {}).setdefault(s["model"], {})[c] = float(m.group(1))
        r = re.search(rf"^\W*{c}-reason\W*[:=]\s*(.+)$", txt, re.M | re.I)
        reasons.append((code[s["picture"]], s["model"], c, r.group(1).strip() if r else ""))
(ev / "scores.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
out = {}
print(f"{'picture':<12}{'model':<8}{'order':>6}{'crowding':>9}{'mean':>6}")
for pic in sorted(per):
    means = {}
    for model, sc in sorted(per[pic].items()):
        if len(sc) == len(plan["judged_criteria"]):
            means[model] = sum(sc.values()) / len(sc)
        print(f"{pic:<12}{model:<8}{sc.get('order', ''):>6}{sc.get('crowding', ''):>9}{means.get(model, float('nan')):>6.1f}")
    s4 = sum(means.values()) / len(means) if means else None
    gap = (max(means.values()) - min(means.values())) if len(means) > 1 else 0
    out[pic] = {"per_model": per[pic], "model_means": means, "S4": s4, "models_disagree": gap > 3}
    print(f"{pic:<12}S4 = {s4:.2f}" + ("   <-- the two models differ by more than 3" if gap > 3 else ""))
print()
for pic, model, c, r in sorted(reasons):
    print(f"- {pic} {model} {c}: {r[:260]}")
if "--json" in sys.argv:
    Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(out, indent=1), encoding="utf-8")
