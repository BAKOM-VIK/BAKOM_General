#!/usr/bin/env python3
"""Pixel measures of a rendered picture: share of inked pixels and density of edges.
usage: python3 -I ink_metrics.py <label>=<picture.png> [more ...]
Edge density is a common stand-in for visual clutter. It was developed on photographs and maps;
for diagrams it is supporting data only."""
import sys
from PIL import Image, ImageFilter

for arg in sys.argv[1:]:
    label, path = arg.split("=", 1)
    im = Image.open(path).convert("RGB")
    w, h = im.size
    scale = 1796 / w
    if scale < 1:
        im = im.resize((1796, round(h * scale)), Image.LANCZOS)
    g = im.convert("L")
    px = g.getdata()
    n = len(px)
    ink = sum(1 for v in px if v < 235) / n            # anything clearly darker than the white ground
    strong = sum(1 for v in px if v < 128) / n          # dark ink: text and lines
    edges = g.filter(ImageFilter.FIND_EDGES)
    ed = sum(1 for v in edges.getdata() if v > 40) / n
    print(f"== {label}: {im.size[0]} x {im.size[1]} | tinted or inked pixels {100*ink:.1f}% | dark ink {100*strong:.1f}% | edge pixels {100*ed:.1f}%")
