"""Pull the paragraphs of a scraped page that bear on a question (the "information" level).

usage: python3 -I passages.py <file.md> <regex> [max_paragraphs] [max_chars]

Paragraphs are kept verbatim (only trimmed in length) and printed with their position in the
document, so every extract can be traced back to its place in the source.
"""
import re
import sys


def main():
    path, pattern = sys.argv[1], sys.argv[2]
    max_paras = int(sys.argv[3]) if len(sys.argv) > 3 else 14
    max_chars = int(sys.argv[4]) if len(sys.argv) > 4 else 650
    rx = re.compile(pattern, re.IGNORECASE)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    source = re.search(r"<!-- source: (.*?) -->", text)
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    # Skip navigation debris: links-only lines, image lines, very short fragments.
    def is_prose(p):
        plain = re.sub(r"!?\[[^\]]*\]\([^)]*\)", "", p)
        return len(plain.split()) >= 12 and not p.startswith("<!--")

    hits = [(i, p) for i, p in enumerate(paras) if is_prose(p) and rx.search(p)]
    # Rank by number of distinct keyword matches, then restore document order.
    scored = sorted(hits, key=lambda ip: -len(set(m.lower() for m in rx.findall(ip[1]))))[:max_paras]
    scored.sort(key=lambda ip: ip[0])
    print(f"SOURCE: {source.group(1) if source else path}")
    print(f"paragraphs: {len(paras)} | matching: {len(hits)} | shown: {len(scored)}")
    for i, p in scored:
        p = re.sub(r"\s+", " ", p)
        p = re.sub(r"\(https?://[^)]{60,}\)", "(link)", p)
        if len(p) > max_chars:
            # Keep the part of the paragraph around the first match.
            m = rx.search(p)
            start = max(0, m.start() - max_chars // 3)
            p = ("…" if start else "") + p[start : start + max_chars] + "…"
        print(f"\n[¶{i}] {p}")


if __name__ == "__main__":
    main()
