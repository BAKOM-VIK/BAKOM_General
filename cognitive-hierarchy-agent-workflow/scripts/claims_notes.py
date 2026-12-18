#!/usr/bin/env python3
"""Check the numbers in the notes of a claims file (the text outside «…» on an evidence line)
against the stored text of that line's source.

usage: python3 -I claims_notes.py <claims.md> <loop3_data> <loop2_data> <loop1_data> [<own_dir>]
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import claims3

WORDS = {"two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
         "ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14", "fifteen": "15",
         "sixteen": "16", "seventeen": "17", "eighteen": "18", "nineteen": "19", "twenty": "20", "twenty-five": "25"}

st = claims3.Stores(*sys.argv[2:6])
claim, n_num, n_ok, missing = "?", 0, 0, []
for line in open(sys.argv[1], encoding="utf-8"):
    h = re.match(r"^#{2,3} ([A-Z]\d+)[.:]", line)
    if h:
        claim = h.group(1)
    m = re.match(r"^\s*- \[([^\]]+)\]\s*(.*)$", line)
    if not m:
        continue
    key, rest = m.group(1), m.group(2)
    note = re.sub(r"«.*?»", " ", rest)
    text = st.text_for(key)
    if text is None:
        continue
    flat = re.sub(r"\s+", " ", text).lower()
    nums = re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?%?", note)
    words = [w for w in WORDS if re.search(rf"\b{w}\b", note.lower())]
    for tok in nums + words:
        n_num += 1
        forms = {tok.lower(), tok.replace(",", ""), tok.rstrip("%")}
        if tok in WORDS:
            forms.add(WORDS[tok])
        else:
            forms |= {w for w, d in WORDS.items() if d == tok}
        if any(re.search(rf"(?<![\d.]){re.escape(f)}(?!\d)", flat) for f in forms if f):
            n_ok += 1
        else:
            missing.append(f"{claim} [{key}] number '{tok}' in the note is not in the stored text | note: {note.strip()[:130]}")
print(f"numbers in notes: {n_num}   found in the stored source: {n_ok}   not found: {len(missing)}")
for x in missing:
    print("  ! " + x)
