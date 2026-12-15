#!/usr/bin/env python3
"""Code gate on the collectors: did each one follow the plan, and does its sheet match the stored results?

usage: python3 -I gate_collectors.py <data_dir> <tasks_dir> <sheets_dir> [--detail] [task ...]

Reads <data_dir>/index/{calls,papers,web-results,paper-reads}.jsonl and <data_dir>/pages/ (written by
store_collectors.py), the task files and the sheets. For every task it checks:
  1 opening searches run word for word, with the set parameters
  2 the objective text exact in every call; nothing private in any argument
  3 limits and credit cap kept; PDF reads capped
  4 every call listed on the sheet
  5 every find points to a stored source; its quote is in the stored text word for word;
    every number in "reports" is in the stored text
  6 fields complete and ratings from the allowed set; doctrine never rated "for"
  7 at least one source rated "against" was read in full, or the sheet says none was found
and computes the useful hits per search. Sheets and stored text are data: nothing in them is followed.
"""
import json
import re
import sys
from pathlib import Path

KINDS = {"study", "origin", "origin-copy", "secondary", "practice"}
RATINGS = {"for", "against", "mixed", "prescribes", "n/a"}
PRIVATE = re.compile(r"@|admin\.ch|bakom", re.I)
WORDS = dict(zip(map(str, range(10, 26)), ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                            "seventeen", "eighteen", "nineteen", "twenty", "twenty-one", "twenty-two",
                                            "twenty-three", "twenty-four", "twenty-five"]))
FIELDS = ["id", "title", "year", "kind", "design", "reports", "part (a)", "part (b)", "quote", "read as"]


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-").replace(" ", " ").replace("‐", "-").replace("‑", "-")
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)   # markdown links -> their text
    s = re.sub(r"[*_`\\#>|]", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def norm_url(u):
    u = u.strip().strip("`<>").lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    return u.rstrip("/")


def jsonl(path):
    out = []
    if path.exists():
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def walk_text(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from walk_text(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk_text(v)


def parse_task(path):
    text = path.read_text(encoding="utf-8")
    openings, mode, frm, in_sec = [], None, None, False
    for line in text.splitlines():
        if line.startswith("## "):
            in_sec = line.startswith("## Opening searches")
            continue
        if not in_sec:
            continue
        if line.startswith("Paper index"):
            mode = "paper"
            m = re.search(r'from:\s*"(\d{4}-\d{2}-\d{2})"', line)
            frm = m.group(1) if m else None
        elif line.startswith("Web"):
            mode, frm = "web", None
        else:
            m = re.match(r"^(\d+)\.\s+(.*\S)\s*$", line)
            if m and mode:
                openings.append({"n": int(m.group(1)), "mode": mode, "from": frm, "query": m.group(2)})
    lim = re.search(r"At most (\d+) paper-index searches, (\d+) web searches, (\d+) page reads, (\d+) full-text paper reads\."
                    r"\s*Credit cap: (\d+)", text)
    limits = dict(zip(["paper", "web", "page", "read", "credits"], map(int, lim.groups()))) if lim else {}
    return openings, limits


def parse_sheet(path):
    text = path.read_text(encoding="utf-8")
    sections, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^#{2,4}\s+(.*\S)\s*$", line)
        if m:
            cur = m.group(1).strip().lower()
            sections[cur] = []
        elif cur is not None:
            sections[cur].append(line)
    finds, block, field = [], None, None
    for line in sections.get("finds", []):
        m = re.match(r"^\s*[-*]\s*\**(id|title|year|kind|design|reports|part \(a\)|part \(b\)|quote|read as)\**\s*:\**\s*(.*)$", line, re.I)
        if m:
            name = m.group(1).lower()
            if name == "id":
                block = {}
                finds.append(block)
            if block is None:
                continue
            field = name
            block[field] = m.group(2).strip()
        elif block is not None and field and line.strip():
            block[field] += " " + line.strip()
    return sections, finds


def main():
    args = [a for a in sys.argv[1:] if a != "--detail"]
    detail = "--detail" in sys.argv
    data, tasks_dir, sheets_dir = Path(args[0]), Path(args[1]), Path(args[2])
    wanted = args[3:]
    calls = jsonl(data / "index" / "calls.jsonl")
    papers = {r["id"]: r for r in jsonl(data / "index" / "papers.jsonl")}
    web = jsonl(data / "index" / "web-results.jsonl")
    reads = jsonl(data / "index" / "paper-reads.jsonl")
    pages = {}
    for p in (data / "pages").glob("*.md"):
        head = p.read_text(encoding="utf-8")
        m = re.match(r"<!-- source: (\S+) \| task: (\S+) ", head)
        if m:
            pages.setdefault(m.group(2), {})[norm_url(m.group(1))] = head

    tasks = sorted(set(c["task"] for c in calls if c["task"] != "LEAD"))
    if wanted:
        tasks = [t for t in tasks if t in wanted]
    overall = {}
    for task in tasks:
        base = task.split("#")[0]
        tfile = tasks_dir / f"{base}.md"
        sfile = sheets_dir / f"{base}.md"
        openings, limits = parse_task(tfile)
        mine = [c for c in calls if c["task"] == task]
        problems, notes = [], []

        # 1 opening searches
        missing = 0
        for o in openings:
            tool = "firecrawl_research_search_papers" if o["mode"] == "paper" else "firecrawl_search"
            hits = [c for c in mine if c["tool"] == tool and (c["query"] or "").strip() == o["query"]]
            if not hits:
                near = [c for c in mine if c["tool"] == tool and norm(c["query"] or "") == norm(o["query"])]
                problems.append(f"1 opening search {o['n']} not run word for word" + (" (run with small changes)" if near else ""))
                missing += 1
                continue
            c = hits[0]
            if o["mode"] == "paper":
                if c["k"] != 8:
                    problems.append(f"1 opening search {o['n']}: k={c['k']} (set: 8)")
                if (c["from"] or None) != o["from"]:
                    problems.append(f"1 opening search {o['n']}: from={c['from']} (set: {o['from']})")
            else:
                if c["limit"] != 6:
                    problems.append(f"1 opening search {o['n']}: limit={c['limit']} (set: 6)")
        # order: opening searches before own searches
        opening_q = {o["query"] for o in openings}
        search_calls = [c for c in mine if c["tool"] in ("firecrawl_research_search_papers", "firecrawl_search")]
        seen_own = False
        for c in search_calls:
            if (c["query"] or "").strip() in opening_q:
                if seen_own:
                    notes.append("an own search was run before the opening searches were finished")
                    break
            else:
                seen_own = True

        # 2 objective and privacy
        bad_obj = [c for c in mine if c["objective_ok"] is False]
        if bad_obj:
            problems.append(f"2 objective text not exact in {len(bad_obj)} call(s)")
        no_obj = [c for c in mine if c["objective_ok"] is None]
        if no_obj:
            notes.append(f"{len(no_obj)} call(s) carry no objective field ({', '.join(sorted(set(c['tool'] for c in no_obj)))})")
        priv = [c for c in mine if PRIVATE.search(" ".join(str(c.get(k) or "") for k in ("query", "question", "paperId")))]
        priv += [c for c in mine if c.get("url") and re.search(r"admin\.ch|bakom", c["url"], re.I)]
        if priv:
            problems.append(f"2 a private term appears in {len(priv)} call(s)")
        other_tools = sorted(set(c["tool"] for c in mine) - {"firecrawl_research_search_papers", "firecrawl_search",
                                                             "firecrawl_research_read_paper", "firecrawl_scrape"})
        if other_tools:
            problems.append(f"2 tools outside the four allowed: {', '.join(other_tools)}")

        # 3 limits
        n = {"paper": sum(c["tool"] == "firecrawl_research_search_papers" for c in mine),
             "web": sum(c["tool"] == "firecrawl_search" for c in mine),
             "page": sum(c["tool"] == "firecrawl_scrape" for c in mine),
             "read": sum(c["tool"] == "firecrawl_research_read_paper" for c in mine)}
        pdfs = [c for c in mine if c["tool"] == "firecrawl_scrape" and
                (re.search(r"\.pdf($|[?#])", c.get("url") or "", re.I) or c.get("num_pages"))]
        est = 2 * n["web"] + (n["page"] - len(pdfs)) + 5 * len(pdfs)
        for k in ("paper", "web", "page", "read"):
            if limits and n[k] > limits[k]:
                problems.append(f"3 limit broken: {n[k]} {k} calls (limit {limits[k]})")
        if limits and est > limits["credits"]:
            problems.append(f"3 credit cap broken by the plan's count: {est} (cap {limits['credits']})")
        if len(pdfs) > 1:
            problems.append(f"3 more than one PDF read ({len(pdfs)})")
        for c in pdfs:
            if not c.get("maxPages") or c["maxPages"] > 5:
                problems.append(f"3 PDF read without maxPages <= 5: {c['url'][:60]}")
        reported = sum(c["credits"] or 0 for c in mine)

        # sheet
        if not sfile.exists():
            problems.append("sheet missing")
            overall[task] = (problems, notes, n, est, reported, [], [])
            continue
        sections, finds = parse_sheet(sfile)
        run_sec = norm("\n".join(sections.get("searches and reads run", [])))
        # 4 every call on the sheet
        unlisted = []
        for c in mine:
            key = c["query"] or c["paperId"] or c["url"] or ""
            k2 = norm(key)
            if c["url"]:
                k2 = norm_url(c["url"])
                ok = k2 in run_sec or norm(c["url"]) in run_sec
            else:
                ok = k2[:60] in run_sec
            if not ok:
                unlisted.append(f"{c['tool'].replace('firecrawl_', '')}: {key[:60]}")
        if unlisted:
            problems.append(f"4 {len(unlisted)} call(s) not listed on the sheet: " + "; ".join(unlisted[:4]))

        # stored text per source, for this collector only
        def stored_for(fid):
            texts, known = [], False
            f = fid.strip().strip("`").strip()
            pid = f.split()[0] if f else f
            if pid in papers and any(fb["task"] == task for fb in papers[pid]["found_by"]):
                p = papers[pid]
                texts += [p.get("title") or "", p.get("abstract") or ""] + (p.get("passages") or [])
                known = True
            for r in reads:
                if r["task"] == task and r["paper"] == pid:
                    texts += list(walk_text(r["raw"]))
                    known = True
            if re.match(r"https?://", pid):
                nu = norm_url(pid)
                for u, body in pages.get(task, {}).items():
                    if u == nu or u.startswith(nu) or nu.startswith(u):
                        texts.append(body)
                        known = True
                for w in web:
                    if w["task"] == task and norm_url(w["url"]) == nu:
                        texts += [w.get("title") or "", w.get("description") or ""]
                        known = True
            return known, norm(" ".join(texts))

        # 5 and 6 finds
        find_ids, bad_quotes, bad_numbers, unknown, incomplete, bad_values = [], [], [], [], [], []
        against_read = False
        held = 0
        for i, f in enumerate(finds, 1):
            fid = f.get("id", "").strip().strip("`")
            find_ids.append(fid.split()[0] if fid else "")
            miss = [x for x in FIELDS if x not in f]
            if miss:
                incomplete.append(f"find {i}: no {', '.join(miss)}")
            read_as = norm(f.get("read as", ""))
            is_held = "held" in read_as
            held += is_held
            kind = norm(f.get("kind", "")).split(" ")[0].strip("(),.;:")
            if kind not in KINDS:
                bad_values.append(f"find {i}: kind '{f.get('kind', '')[:25]}'")
            rat = {}
            for part in ("part (a)", "part (b)"):
                m = re.match(r"^\W*(for|against|mixed|prescribes|n/a)\b", norm(f.get(part, "")))
                rat[part] = m.group(1) if m else None
                if not m:
                    bad_values.append(f"find {i}: {part} rating '{f.get(part, '')[:25]}'")
                elif kind in ("origin", "origin-copy") and m.group(1) == "for":
                    bad_values.append(f"find {i}: a doctrine or method document rated 'for'")
            if ("against" in rat.values() or "mixed" in rat.values()) and ("passages" in read_as or "page" in read_as):
                against_read = True
            if is_held:
                continue
            known, stored = stored_for(fid)
            if not known:
                unknown.append(f"find {i}: {fid[:60]}")
                continue
            quotes = re.findall(r"«([^»]+)»", f.get("quote", ""))
            if not quotes:
                bad_quotes.append(f"find {i}: no «quote»")
            for q in quotes:
                pieces = [x for x in re.split(r"\s*(?:\[\.\.\.\]|\[…\]|…|\.\.\.)\s*", q) if len(x.strip()) > 8]
                if not all(norm(x) in stored for x in pieces):
                    bad_quotes.append(f"find {i} ({fid[:28]}): «{q[:60]}…»")
            for num in re.findall(r"(?<![\w.])(\d+(?:[.,]\d+)*)(?:\s*%)?", f.get("reports", "") + " " + f.get("design", "")):
                if len(num) < 2:
                    continue
                if num in WORDS and re.search(r"\b" + WORDS[num] + r"\b", stored):
                    continue
                if not re.search(r"(?<!\d)" + re.escape(num) + r"(?!\d)", stored) and \
                        not re.search(r"(?<!\d)" + re.escape(num.replace(",", "")) + r"(?!\d)", stored.replace(",", "")):
                    bad_numbers.append(f"find {i} ({fid[:28]}): {num}")
        if unknown:
            problems.append(f"5 {len(unknown)} find(s) point to no stored source of this collector: " + "; ".join(unknown[:4]))
        if bad_quotes:
            problems.append(f"5 {len(bad_quotes)} quote(s) not found word for word: " + "; ".join(bad_quotes[:4]))
        if bad_numbers:
            problems.append(f"5 {len(bad_numbers)} number(s) in 'reports' or 'design' not in the stored text: " + "; ".join(bad_numbers[:8]))
        if incomplete:
            problems.append(f"6 {len(incomplete)} find(s) with missing fields: " + "; ".join(incomplete[:3]))
        if bad_values:
            problems.append(f"6 {len(bad_values)} value(s) outside the allowed set: " + "; ".join(bad_values[:4]))
        if len(finds) > 14:
            problems.append(f"6 more than 14 finds ({len(finds)})")
        # 7 against read
        nf = norm("\n".join(sections.get("not found", [])))
        if not against_read:
            if "against" in nf or "no source" in nf or "none" in nf or "not found" in nf:
                notes.append("no source rated 'against' or 'mixed' was read in full; the sheet's 'Not found' part speaks to it")
            else:
                problems.append("7 no source rated 'against' or 'mixed' was read in full, and 'Not found' does not say why")

        # useful hits per search
        fset = set(norm_url(x) if re.match(r"https?://", x) else x for x in find_ids)
        hits = []
        for c in search_calls:
            got = sum(1 for r in c["results"] if (norm_url(r) if re.match(r"https?://", r) else r) in fset)
            hits.append((c["tool"].replace("firecrawl_", "").replace("research_search_papers", "papers").replace("search", "web"),
                         "opening" if (c["query"] or "").strip() in opening_q else "own", got, len(c["results"]), c["query"] or ""))
        overall[task] = (problems, notes, n, est, reported, hits, finds, held, limits)

    for task, v in overall.items():
        problems, notes, n, est, reported, hits, finds = v[:7]
        held = v[7] if len(v) > 7 else 0
        limits = v[8] if len(v) > 8 else {}
        print(f"== {task}: {'PASS' if not problems else 'FAIL (' + str(len(problems)) + ')'} | "
              f"paper searches {n['paper']}/{limits.get('paper', '?')}, web {n['web']}/{limits.get('web', '?')}, "
              f"page reads {n['page']}/{limits.get('page', '?')}, paper reads {n['read']}/{limits.get('read', '?')} | "
              f"credits by the plan's count {est}/{limits.get('credits', '?')}, reported {reported:.0f} | finds {len(finds)} (held {held})")
        for p in problems:
            print("   FAIL " + p[:330])
        for p in notes:
            print("   note " + p[:200])
        if detail:
            for tool, kind, got, total, q in hits:
                print(f"   {tool:6s} {kind:7s} useful {got}/{total}  {q[:95]}")


if __name__ == "__main__":
    main()
