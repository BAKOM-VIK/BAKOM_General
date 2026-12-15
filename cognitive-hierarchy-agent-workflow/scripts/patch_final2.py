#!/usr/bin/env python3
"""Fixes to the blended arrangement after the final cold-reader check. Exact-match replacements; aborts if any target is not found once.
usage: python3 -I patch_final2.py <workflow-v2.html>"""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
n = 0
def rep(old, new):
    global s, n
    assert s.count(old) == 1, (old[:100], s.count(old))
    s = s.replace(old, new); n += 1

# 1 header line: say that only Execute's window runs long (a reader saw a contradiction)
rep("A window is everything an agent is given for one step. Nothing is carried in an agent’s memory: a person’s words are pinned, every step starts in a fresh window ' + TM + ', and the record holds the rest.'",
    "A window is everything an agent is given for one step. Nothing rides in an agent’s memory between steps: a person’s words are pinned, each step starts in a fresh window ' + TM + ' (Execute’s then runs long), and the record holds the rest.'")

# 2 record: wider lanes
rep("yP = y + (FINAL ? 114 : 104), lane = FINAL ? 52 : 38,", "yP = y + (FINAL ? 114 : 104), lane = FINAL ? 60 : 38,")

# 3 record: a band behind every second step, so that marks line up with their step
rep("    // tracks\n    (FINAL\n      ? [['PINNED BRIEF',",
    "    // a band behind every second step, so that each mark can be read off against its step\n"
    "    const BAND = '#f5f1f4', bandFill = i => (FINAL && i % 2 === 0) ? BAND : '#ffffff';\n"
    "    if (FINAL) for (let i = 0; i < 13; i += 2) S('rect', { x: fx(i) + 1, y: yHead - 7, width: fw - 2, height: yR + 31 - (yHead - 7), rx: 7, fill: BAND });\n"
    "    // tracks\n    (FINAL\n      ? [['PINNED BRIEF',")

# 4 record: heads centred over their marks
rep("const hd = H('fhead', fx(i) + 4, yHead, fw - 8, 40,", "const hd = H(FINAL ? 'fhead ctr' : 'fhead', fx(i) + 4, yHead, fw - 8, 40,")
rep("  .fhead i.hollow {", "  .fhead.ctr { text-align: center; }\n  .fhead i.hollow {")

# 5 record: larger marks and rings, wider pairs
rep("const cx = fcx(i) + (j - (ms.length - 1) / 2) * 24, cyy = laneY[tk];",
    "const cx = fcx(i) + (j - (ms.length - 1) / 2) * (FINAL ? 30 : 24), cyy = laneY[tk];\n          const tw = FINAL ? 7 : 6, tu = FINAL ? 7 : 6, td = FINAL ? 5.5 : 5;")
rep("if (m[2]) S('circle', { cx: cx, cy: cyy, r: 10.5, fill: '#ffffff', stroke: WHO[m[2]], 'stroke-width': 2.4 });\n          else S('circle', { cx: cx, cy: cyy, r: 8.5, fill: '#ffffff' });",
    "if (m[2]) S('circle', { cx: cx, cy: cyy, r: FINAL ? 12.5 : 10.5, fill: '#ffffff', stroke: WHO[m[2]], 'stroke-width': FINAL ? 3.2 : 2.4 });\n          else S('circle', { cx: cx, cy: cyy, r: FINAL ? 9.5 : 8.5, fill: bandFill(i) });")
rep("points: up ? `${cx},${cyy - 6} ${cx + 6},${cyy + 5} ${cx - 6},${cyy + 5}` : `${cx},${cyy + 6} ${cx + 6},${cyy - 5} ${cx - 6},${cyy - 5}`,",
    "points: up ? `${cx},${cyy - tu} ${cx + tw},${cyy + td} ${cx - tw},${cyy + td}` : `${cx},${cyy + tu} ${cx + tw},${cyy - td} ${cx - tw},${cyy - td}`,")
rep("H('gatename', cx - 60, cyy + 13, 120, null, gname);", "H('gatename', cx - 60, cyy + 15, 120, null, gname);")

# 6 loop-backs: the two that end at step 6 further apart; arrowheads touch the band of their step
rep("const yB = FINAL ? yR + 34 : yF + fh + 8;", "const yB = FINAL ? yR + 36 : yF + fh + 8;")
rep("[10, 5, 'no option fits: reframe', 40, 0, 9], [12, 5, 'frame broken: reframe', 62, 0, -9]]",
    "[10, 5, 'no option fits: reframe', 40, 0, 22], [12, 5, 'frame broken: reframe', 62, 0, -22]]")
rep("H${fcx(to) + o2} V${yB + 3}`, fill: 'none', stroke: INK2,", "H${fcx(to) + o2} V${yB + (FINAL ? -2 : 3)}`, fill: 'none', stroke: INK2,")

# 7 where the results line arrives
rep("      solid(`M${lastC},${rowY.K + rowH} V${gridBottom + 21} H${RIGHT + 16} V${yR} H${RIGHT + 3}`);",
    "      solid(`M${lastC},${rowY.K + rowH} V${gridBottom + 21} H${RIGHT + 16} V${yR} H${RIGHT + 3}`);\n"
    "      H('gatename', RIGHT - 146, yR + 15, 142, null, 'results arrive as new data').style.textAlign = 'right';")

# 8 marks note
rep("a doubled number is several agents, each in its own window. A triangle pointing down: the step reads from that store.",
    "a doubled number is more than one agent, each in its own window. A triangle pointing down: the step reads from that store, or a person is shown what it holds.")
open(p, 'w', encoding='utf-8').write(s)
print('replacements', n)
