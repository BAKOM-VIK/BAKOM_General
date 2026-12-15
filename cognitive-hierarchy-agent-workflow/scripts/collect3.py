#!/usr/bin/env python3
"""Copy each room's two answer files to the sheets folder under the picture's and reader's name.
usage: python3 -I collect3.py <rooms.tsv> <rooms_dir> <sheets_dir>
Reports rooms with a missing answer file and any file in a room that the set-up did not put there."""
import os, shutil, sys
rooms_tsv, rooms_dir, sheets_dir = sys.argv[1:4]
os.makedirs(sheets_dir, exist_ok=True)
for line in open(rooms_tsv, encoding="utf-8"):
    if not line.strip():
        continue
    room, pic, reader = line.rstrip("\n").split("\t")
    d = os.path.join(rooms_dir, room)
    note = []
    for part, name in (("first", "answers-first-view.md"), ("full", "answers-full.md")):
        src = os.path.join(d, name)
        if not os.path.isfile(src):
            note.append(f"MISSING {name}")
            continue
        dst = os.path.join(sheets_dir, f"reader-{pic}-{reader}.{part}.md")
        shutil.copyfile(src, dst)
        note.append(f"{part}: {sum(1 for l in open(dst, encoding='utf-8', errors='replace') if l.strip())} lines")
    known = {"answers-first-view.md", "answers-full.md", "task-first-view.md", "task-full.md", "first-view.png"}
    extra = sorted(f for f in os.listdir(d) if f not in known and not f.startswith("band-"))
    print(room, pic, reader, "|", "; ".join(note), ("| UNEXPECTED FILES: " + ", ".join(extra)) if extra else "")
