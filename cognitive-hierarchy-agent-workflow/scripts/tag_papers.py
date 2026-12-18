#!/usr/bin/env python3
"""Information step: turn the stored paper index into an evidence table.

Usage: python3 -I tag_papers.py <papers.jsonl> <out_dir>

Each paper is tagged to the questions of the direction brief by keyword rules,
its sentences that report a measurement are pulled out word for word, and one
table per question is written. Nothing is rephrased: every row points back to
the stored record by id.
"""
import csv
import json
import re
import sys
from pathlib import Path

QUESTIONS = {
    "Q1": ("How output changes as the context grows",
           r"long[- ]context|context length|input length|context rot|needle|haystack|distractor|"
           r"lost in the middle|positional|prior context|context window[s]? (stretch|of)|context degradation"),
    "Q2": ("Context practices that are reported to work",
           r"compaction|context compression|context management|context engineering|eviction|pruning|"
           r"pruned|context isolation|context folding|note-taking|working view|tool output compression"),
    "Q3": ("What is lost or corrupted at hand-offs and in memory",
           r"propagat|cascad|handoff|hand-off|snowball|false consensus|contagion|instruction decay|"
           r"memory (corruption|poison|write|record)|faulty|stale|consolidat|experience-following|"
           r"silently drops|erase"),
    "Q4": ("Drift inside a long run",
           r"\bdrift|multi-turn|lost[- ]in[- ]conversation|goal adherence|lose the thread|fade-out|"
           r"premature|commit(s|ted|ment)? too (soon|early)|early (incorrect|posterior|wrong)|"
           r"off-canonical|deviat"),
    "Q5": ("Change between runs without a change to the process",
           r"model update|version (change|update|bump)|silent(ly)? (update|model)|migration|"
           r"regression|backbone evolution|deprecat|longitudinal|weekly waves|supply chain"),
    "Q6": ("How large run-to-run variation is and where it comes from",
           r"nondeterminis|non-determinis|non deterministic|randomness|repeated (runs|requests|identical)|"
           r"reproducib|run-to-run|temperature (zero|0|T=0)|identical inputs|flip rate|same input"),
    "Q7": ("Ways to reduce variation or put it to use",
           r"majority vot|self-consistency|ensemble|repeated trials|pass@k|rejection sampling|"
           r"cross-model|model famil|decorrelat|error correlation|independen|idea diversity|"
           r"diversity of|homogen|persona"),
}

MEASURE = re.compile(r"\d+(\.\d+)?\s?(%|pp\b|percentage points?|points\b|x\b|×|times\b|-fold)|"
                     r"\b\d{1,3}(,\d{3})+\b|\bAUROC\b|\bF1\b", re.I)


def sentences(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", text) if s.strip()]


def url_for(pid):
    if pid.startswith("arxiv:"):
        return "https://arxiv.org/abs/" + pid.split(":", 1)[1]
    if pid.startswith("pmcid:"):
        return "https://pmc.ncbi.nlm.nih.gov/articles/" + pid.split(":", 1)[1] + "/"
    return pid


def main():
    src, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    papers = [json.loads(line) for line in open(src, encoding="utf-8")]
    rows, untagged = [], []
    for p in papers:
        hay = f"{p['title']} {p['abstract']}"
        tags = [q for q, (_, rx) in QUESTIONS.items() if re.search(rx, hay, re.I)]
        measured = [s for s in sentences(p["abstract"]) if MEASURE.search(s)][:3]
        if not tags:
            untagged.append(p)
            continue
        rows.append({
            "id": p["id"], "url": url_for(p["id"]), "first_posted": p["created"],
            "authors": len(p["authors"] or []), "first_author": (p["authors"] or ["?"])[0],
            "title": p["title"], "questions": " ".join(tags),
            "measured": measured,
        })

    with open(out / "evidence-table.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["question", "id", "first_posted", "n_authors", "first_author", "title", "reported_measurement", "url"])
        for r in rows:
            for q in r["questions"].split():
                for m in (r["measured"] or [""]):
                    w.writerow([q, r["id"], r["first_posted"], r["authors"], r["first_author"], r["title"], m, r["url"]])

    with open(out / "evidence-table.md", "w", encoding="utf-8") as fh:
        fh.write("# Evidence table (built by script from the stored paper index)\n\n")
        fh.write("Sentences are copied word for word from the abstracts; `1 author` marks single-author preprints.\n\n")
        for q, (label, _) in QUESTIONS.items():
            sel = sorted((r for r in rows if q in r["questions"].split()),
                         key=lambda r: r["first_posted"] or "", reverse=True)
            fh.write(f"## {q}. {label} ({len(sel)} papers)\n\n")
            for r in sel:
                who = f"{r['first_author']}" + ("" if r["authors"] == 1 else " et al.")
                flag = " · 1 author" if r["authors"] == 1 else ""
                fh.write(f"- **{r['title']}** ({who}, {r['first_posted']}{flag}) [{r['id']}]({r['url']})\n")
                for m in r["measured"]:
                    fh.write(f"  - {m}\n")
            fh.write("\n")
        fh.write(f"## Not tagged to any question ({len(untagged)} papers, left out)\n\n")
        for p in untagged:
            fh.write(f"- {p['title']} [{p['id']}]\n")

    print(f"papers in: {len(papers)}   tagged: {len(rows)}   left out: {len(untagged)}")
    for q, (label, _) in QUESTIONS.items():
        sel = [r for r in rows if q in r["questions"].split()]
        recent = sum(1 for r in sel if (r["first_posted"] or "") >= "2026-06-01")
        single = sum(1 for r in sel if r["authors"] == 1)
        withnum = sum(1 for r in sel if r["measured"])
        print(f"{q}: {len(sel):3d} papers | posted since June 2026: {recent:3d} | single-author: {single:2d} | with a reported measurement: {withnum:3d} | {label}")
    print("left out:", "; ".join(p["title"][:60] for p in untagged))


if __name__ == "__main__":
    main()
