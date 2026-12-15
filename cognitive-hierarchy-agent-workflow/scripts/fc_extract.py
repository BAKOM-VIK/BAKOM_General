"""Turn a saved Firecrawl result (job or single scrape) into one markdown file per scraped page.

usage: python3 -I fc_extract.py <result.json> <out_dir> [--describe]

The raw page text is the "data" level of the research: it is written to disk untouched,
with a small header recording where it came from.
"""
import json
import os
import re
import sys


def describe(obj, depth=0, max_depth=4, key="root"):
    pad = "  " * depth
    if isinstance(obj, dict):
        print(f"{pad}{key}: dict({len(obj)}) keys={list(obj)[:14]}")
        if depth < max_depth:
            for k, v in list(obj.items())[:14]:
                describe(v, depth + 1, max_depth, k)
    elif isinstance(obj, list):
        print(f"{pad}{key}: list({len(obj)})")
        if obj and depth < max_depth:
            describe(obj[0], depth + 1, max_depth, key + "[0]")
    elif isinstance(obj, str):
        print(f"{pad}{key}: str({len(obj)}) {obj[:70]!r}")
    else:
        print(f"{pad}{key}: {obj!r}")


def slugify(url):
    s = re.sub(r"^https?://(www\.)?", "", url)
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:90]


def find_docs(obj, found):
    """Collect every dict that carries page markdown, wherever it sits in the result."""
    if isinstance(obj, dict):
        md = obj.get("markdown")
        if isinstance(md, str) and md.strip():
            meta = obj.get("metadata") if isinstance(obj.get("metadata"), dict) else {}
            url = (
                meta.get("sourceURL")
                or meta.get("url")
                or obj.get("url")
                or obj.get("sourceURL")
                or "unknown"
            )
            found.append({"url": url, "title": meta.get("title") or obj.get("title") or "", "markdown": md})
        for v in obj.values():
            find_docs(v, found)
    elif isinstance(obj, list):
        for v in obj:
            find_docs(v, found)


def main():
    src, out_dir = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as fh:
        data = json.load(fh)
    if "--describe" in sys.argv:
        describe(data)
        return
    docs = []
    find_docs(data, docs)
    os.makedirs(out_dir, exist_ok=True)
    seen = set()
    for d in docs:
        if d["url"] in seen:
            continue
        seen.add(d["url"])
        path = os.path.join(out_dir, slugify(d["url"]) + ".md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f"<!-- source: {d['url']} -->\n<!-- title: {d['title']} -->\n\n{d['markdown']}\n")
        words = len(d["markdown"].split())
        print(f"{words:>7} words  {os.path.basename(path)}")
    if not docs:
        print("no page markdown found in this result")


if __name__ == "__main__":
    main()
