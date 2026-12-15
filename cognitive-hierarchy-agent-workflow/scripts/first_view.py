#!/usr/bin/env python3
"""The picture as a person first sees it: the whole figure reduced to fit a screen-sized box.

usage: python3 -I first_view.py <picture.png> <out.png> <box_width_px> <box_height_px> [<css_width_of_picture>]

Keeps the proportions, never enlarges. Prints the reduction and, when the picture's width in CSS pixels is
given, the size at which 10, 11, 12, 14 and 18 px type appears in the reduced image.
"""
import sys
from PIL import Image

src, out, bw, bh = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
css_w = float(sys.argv[5]) if len(sys.argv) > 5 else None
im = Image.open(src).convert("RGB")
w, h = im.size
f = min(bw / w, bh / h, 1.0)
nw, nh = max(1, round(w * f)), max(1, round(h * f))
im.resize((nw, nh), Image.LANCZOS).save(out)
line = f"{src.split('/')[-1]}: {w}x{h} -> {nw}x{nh} (box {bw}x{bh})"
if css_w:
    per_css = nw / css_w
    line += "   type appears at: " + ", ".join(f"{s}px->{s * per_css:.1f}px" for s in (10, 11, 12, 14, 18))
print(line)
