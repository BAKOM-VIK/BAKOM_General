#!/usr/bin/env python3
"""Build the copy of the working folder that is committed to the repository.

usage: python3 -I make_repo_copy.py <working folder> <destination folder>

The repository is public, so the copy follows one rule.
  in   what was written or generated in this project: pictures, page sources, scripts,
       briefs, plans, evidence tables with short attributed quotes, claims, reviews,
       judgments, test materials, answers, scores and decisions
  out  stored full texts and paragraph excerpts of other people's pages and papers;
       each loop gets a 1-data/sources.md that lists them with their addresses
  out  image copies made for test rooms, drafts and crops; they can be rendered again
       from the page sources
  out  harness status messages that hold no report text, and caches

Three kinds of file are changed on the way in (see TRIM, strip_handback, MODEL_NAMES).
The script prints what it leaves out and what it changes, with the reason.
"""
import fnmatch
import json
import os
import re
import shutil
import sys

ROOTS = ["deliverables", "diagram", "scripts", "research", "research-2-context",
         "research-3-method", "eval-room"]

# One full render per picture that was delivered or tested. Every other image is a copy,
# a crop, a band or a draft of one of these.
KEEP_IMAGES = [
    "deliverables/*.png",
    "diagram/v3-out/g[123].png",
    "research-2-context/5-options/proto-*/overview.png",
    "research-3-method/6-test/copies/less.png",
    "research-3-method/6-test/copies/worse.png",
]

KEEP_ANYWAY = ["research-2-context/2-information/page-dates.txt"]

LEAVE_OUT = [
    ("*/__pycache__/*", "cache"),
    ("research/1-data/*", "stored full text of a page or publication"),
    ("research/2-information/ir*.txt", "paragraph excerpts cut from the stored pages"),
    ("research-2-context/1-data/pages/*", "stored full text of a page"),
    ("research-2-context/1-data/index/papers.md", "abstracts as returned by the paper index"),
    ("research-2-context/1-data/index/paper-reads.md", "passages from the full text of papers"),
    ("research-2-context/2-information/page-*.txt", "paragraph excerpts cut from the stored pages"),
    ("research-3-method/1-data/pages/*", "stored full text of a page"),
    ("research-3-method/1-data/index/paper-reads.md", "passages from the full text of papers"),
]

# Index files keep every record; these fields hold other people's text and are removed.
# Each record gets "left_out": {field: number of characters removed}.
TRIM = {
    "research-2-context/1-data/index/papers.jsonl": ["abstract", "passage"],
    "research-2-context/1-data/index/web-results.jsonl": ["description"],
    "research-3-method/1-data/index/papers.jsonl": ["abstract", "passages"],
    "research-3-method/1-data/index/paper-reads.jsonl": ["raw"],
    "research-3-method/1-data/index/web-results.jsonl": ["description"],
}

# The option generators were started with a model family name. The record spelled it as a
# full version identifier, which was never checked against what served the run.
MODEL_NAMES = {"research-3-method/5-options/generators-record.md": 3}
VERSION_ID = re.compile(r"claude-(sonnet|opus|haiku)-[0-9]+-[0-9]+")

HANDBACK = "*/handbacks/handback-*.txt"
HANDBACK_NOTE = ("Final report handed back by a subagent (model output). "
                 "The harness frame around it was removed for the repository copy.\n\n")

ADP_ADDRESS = "https://armypubs.army.mil/epubs/DR_pubs/DR_a/ARN47032-ADP_6-0-000-WEB-1.pdf"


def match(rel, patterns):
    return any(fnmatch.fnmatchcase(rel, p) for p in patterns)


def decide(rel):
    """Return (action, reason). Actions: copy, skip, trim, handback, names."""
    if rel in KEEP_ANYWAY:
        return "copy", ""
    if rel.endswith(".pyc"):
        return "skip", "cache"
    for pat, why in LEAVE_OUT:
        if fnmatch.fnmatchcase(rel, pat):
            return "skip", why
    if rel.lower().endswith(".png"):
        if match(rel, KEEP_IMAGES):
            return "copy", ""
        return "skip", "image copy, crop, band or draft (can be rendered again)"
    if rel in TRIM:
        return "trim", "fields with other people's text removed: " + ", ".join(TRIM[rel])
    if fnmatch.fnmatchcase(rel, HANDBACK):
        return "handback", ""
    if rel in MODEL_NAMES:
        return "names", "model version identifiers replaced by the family name that was requested"
    return "copy", ""


def strip_handback(text):
    """Return the report inside a stored hand-back, or None for a status message."""
    lines = text.split("\n")
    if lines and lines[0].startswith("<task-notification>"):
        return None
    start = [i for i, l in enumerate(lines) if l.startswith("[Subagent hand-back]")]
    end = [i for i, l in enumerate(lines) if l.startswith("</agent-message>")]
    if len(start) != 1 or len(end) != 1 or end[0] <= start[0]:
        raise SystemExit("hand-back with an unexpected frame; nothing written")
    body = lines[start[0] + 1:end[0]]
    for l in body:
        if l and not l.startswith("  "):
            raise SystemExit("hand-back body line without the harness indent; nothing written")
    return HANDBACK_NOTE + "\n".join(l[2:] for l in body).rstrip("\n") + "\n"


def trim_jsonl(src, dst, fields):
    n = 0
    removed = 0
    with open(src, encoding="utf-8") as f, open(dst, "w", encoding="utf-8") as g:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            left = {}
            for k in fields:
                if k in rec:
                    v = rec.pop(k)
                    size = len(v) if isinstance(v, str) else len(json.dumps(v, ensure_ascii=False))
                    if v not in (None, "", [], {}):
                        left[k] = size
                        removed += size
            rec["left_out"] = left
            g.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
    return n, removed


def page_header(path):
    """Read the source address and title that the store scripts wrote above each page."""
    with open(path, encoding="utf-8", errors="replace") as f:
        head = [f.readline() for _ in range(3)]
    joined = " ".join(h.strip() for h in head if h.startswith("<!--"))
    url = re.search(r"source:\s*(\S+)", joined)
    title = re.search(r"title:\s*(.*?)\s*-->", joined)
    return (url.group(1) if url else ""), (title.group(1).strip() if title else "")


def cell(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s.replace("|", "\\|") or "-"


def paper_link(pid):
    kind, _, num = pid.partition(":")
    if kind == "arxiv":
        return f"[{pid}](https://arxiv.org/abs/{num})"
    if kind == "pmcid":
        return f"[{pid}](https://pmc.ncbi.nlm.nih.gov/articles/{num}/)"
    if kind == "pmid":
        return f"[{pid}](https://pubmed.ncbi.nlm.nih.gov/{num}/)"
    if kind == "doi":
        return f"[{pid}](https://doi.org/{num})"
    return pid


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def pages_table(folder, names):
    rows = ["| stored as | address | title | bytes stored |", "|---|---|---|---|"]
    for name in names:
        path = os.path.join(folder, name)
        url, title = page_header(path)
        if name == "adp6-0_2026.txt":
            url, title = ADP_ADDRESS, "ADP 6-0, Command and Control, July 2026 (text taken from the PDF)"
        rows.append(f"| `{name}` | {url or '-'} | {cell(title)} | {os.path.getsize(path):,} |")
    return rows


INTRO = [
    "# Sources read in this loop whose stored text is not in the repository",
    "",
    "The repository is public, so the stored copies of other people's pages and papers were left out.",
    "Each can be read at its address. The first column gives the name under which the text was stored",
    "in the working folder. This file was written by `scripts/make_repo_copy.py`.",
    "",
]


def sources_loop1(work):
    folder = os.path.join(work, "research/1-data")
    names = sorted(os.listdir(folder))
    out = INTRO + [f"## Pages and publications ({len(names)})", ""] + pages_table(folder, names)
    out += ["", "## Also left out in this loop", "",
            "- `../2-information/ir1-origins.txt` to `ir8-design-military.txt`: paragraph excerpts cut from",
            "  these pages, one file per information requirement. The quotes that carry the claims are in",
            "  `../3-knowledge/claims.md`.", ""]
    return "\n".join(out)


def sources_loop2(work):
    base = os.path.join(work, "research-2-context/1-data")
    names = sorted(os.listdir(os.path.join(base, "pages")))
    titles = {r["id"]: r.get("title", "") for r in load_jsonl(os.path.join(base, "index/papers.jsonl"))}
    reads = []
    with open(os.path.join(base, "index/paper-reads.md"), encoding="utf-8") as f:
        for line in f:
            if re.match(r"## (arxiv|pmcid|pmid|doi):\S+\s*$", line):
                reads.append([line[3:].strip(), ""])
            elif line.startswith("- question:") and reads and not reads[-1][1]:
                reads[-1][1] = line[len("- question:"):].strip()
    out = INTRO + [f"## Pages ({len(names)})", ""] + pages_table(os.path.join(base, "pages"), names)
    out += ["", f"## Papers read in full text ({len(reads)})", "",
            "| paper | title | question put to the text |", "|---|---|---|"]
    out += [f"| {paper_link(pid)} | {cell(titles.get(pid))} | {cell(q)} |" for pid, q in reads]
    out += ["", "## Also left out in this loop", "",
            "- `index/paper-reads.md`: the passages those full-text reads returned.",
            "- `index/papers.md`: the paper index results with their abstracts. `index/papers.jsonl` keeps",
            "  every record without the fields `abstract` and `passage`.",
            "- from `index/web-results.jsonl`: the field `description`.",
            "- `../2-information/page-*.txt` (all but `page-dates.txt`): paragraph excerpts cut from the pages.",
            "  The sentences the claims rest on are in `../2-information/evidence-table.md` and in",
            "  `../3-knowledge/claims.md`.", ""]
    return "\n".join(out)


def sources_loop3(work):
    base = os.path.join(work, "research-3-method/1-data")
    names = sorted(os.listdir(os.path.join(base, "pages")))
    titles = {r["id"]: r.get("title", "") for r in load_jsonl(os.path.join(base, "index/papers.jsonl"))}
    reads = load_jsonl(os.path.join(base, "index/paper-reads.jsonl"))
    out = INTRO + [f"## Pages ({len(names)})", ""] + pages_table(os.path.join(base, "pages"), names)
    out += ["", f"## Papers read in full text ({len(reads)})", "",
            "| task | paper | title | question put to the text |", "|---|---|---|---|"]
    out += [f"| {cell(r.get('task'))} | {paper_link(r['paper'])} | {cell(titles.get(r['paper']))} | {cell(r.get('question'))} |"
            for r in reads]
    out += ["", "## Also left out in this loop", "",
            "- `index/paper-reads.md`: the passages those full-text reads returned. `index/paper-reads.jsonl`",
            "  keeps every record without the field `raw`.",
            "- from `index/papers.jsonl`: the fields `abstract` and `passages`.",
            "- from `index/web-results.jsonl`: the field `description`.",
            "- `index/calls.jsonl` is complete: every search and read with its query, address and result ids.",
            "  The quotes the claims rest on are in `sheets/`, in `../2-information/evidence-table.md` and in",
            "  `../3-knowledge/claims.md`.", ""]
    return "\n".join(out)


def main():
    work, dest = (os.path.abspath(a) for a in sys.argv[1:3])
    if os.path.exists(dest):
        raise SystemExit("destination exists; give a folder that does not exist yet")
    kept, kept_bytes, changed = 0, 0, []
    skipped = {}
    for root in ROOTS:
        for dirpath, dirnames, filenames in os.walk(os.path.join(work, root)):
            dirnames.sort()
            for name in sorted(filenames):
                src = os.path.join(dirpath, name)
                rel = os.path.relpath(src, work).replace(os.sep, "/")
                action, why = decide(rel)
                if action == "skip":
                    n, b, ex = skipped.get(why, (0, 0, rel))
                    skipped[why] = (n + 1, b + os.path.getsize(src), ex)
                    continue
                dst = os.path.join(dest, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                if action == "copy":
                    shutil.copyfile(src, dst)
                elif action == "trim":
                    n, removed = trim_jsonl(src, dst, TRIM[rel])
                    changed.append(f"{rel}: {n} records kept, {removed:,} characters removed ({why})")
                elif action == "handback":
                    with open(src, encoding="utf-8") as f:
                        body = strip_handback(f.read())
                    if body is None:
                        why = "harness status message without report text"
                        n, b, ex = skipped.get(why, (0, 0, rel))
                        skipped[why] = (n + 1, b + os.path.getsize(src), ex)
                        continue
                    with open(dst, "w", encoding="utf-8") as g:
                        g.write(body)
                    changed.append(f"{rel}: harness frame removed, report kept")
                elif action == "names":
                    with open(src, encoding="utf-8") as f:
                        text = f.read()
                    text, n = VERSION_ID.subn(lambda m: m.group(1), text)
                    if n != MODEL_NAMES[rel]:
                        raise SystemExit(f"{rel}: expected {MODEL_NAMES[rel]} version identifiers, found {n}")
                    with open(dst, "w", encoding="utf-8") as g:
                        g.write(text)
                    changed.append(f"{rel}: {why}")
                kept += 1
                kept_bytes += os.path.getsize(dst)
    for rel, text in (("research/1-data/sources.md", sources_loop1(work)),
                      ("research-2-context/1-data/sources.md", sources_loop2(work)),
                      ("research-3-method/1-data/sources.md", sources_loop3(work))):
        dst = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "w", encoding="utf-8") as g:
            g.write(text)
        kept += 1
        kept_bytes += os.path.getsize(dst)
        changed.append(f"{rel}: written new (list of the sources whose text was left out)")
    print(f"copied: {kept} files, {kept_bytes / 1e6:.2f} MB")
    print("left out:")
    for why, (n, b, ex) in sorted(skipped.items(), key=lambda kv: -kv[1][1]):
        print(f"  {n:4d} files  {b / 1e6:7.2f} MB  {why}  (for example {ex})")
    print("changed on the way in or written new:")
    for c in changed:
        print("  " + c)


if __name__ == "__main__":
    main()
