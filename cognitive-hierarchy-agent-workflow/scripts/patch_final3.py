#!/usr/bin/env python3
"""Last touches to the blended arrangement after the re-check readers. Exact-match replacements; aborts if a target is not found once.
usage: python3 -I patch_final3.py <workflow-v2.html>"""
import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
n = 0
def rep(old, new):
    global s, n
    assert s.count(old) == 1, (old[:110], s.count(old))
    s = s.replace(old, new); n += 1

# 1 marks note: three person points, two thickenings
rep("The pinned brief gains a part at each of the three points where a person judges.' : '<b>Marks.</b> A triangle pointing down: the window",
    "The pinned brief starts at step 1 and gains a part at steps 6 and 11: the three points where a person judges.' : '<b>Marks.</b> A triangle pointing down: the window")

# 2 pinned lane: no unexplained stub before step 1; clearer steps in thickness
rep("    S('line', { x1: X0, y1: yP, x2: fcx(0), y2: yP, stroke: 'rgba(176,57,154,0.45)', 'stroke-width': 1.4, 'stroke-dasharray': '3 4' });\n    [[0, 5, 2.4], [5, 10, 4.2], [10, 13, 6]].forEach(",
    "    if (!FINAL) S('line', { x1: X0, y1: yP, x2: fcx(0), y2: yP, stroke: 'rgba(176,57,154,0.45)', 'stroke-width': 1.4, 'stroke-dasharray': '3 4' });\n    (FINAL ? [[0, 5, 2], [5, 10, 4.5], [10, 13, 7.5]] : [[0, 5, 2.4], [5, 10, 4.2], [10, 13, 6]]).forEach(")

# 3 larger marks, rings and gate names
rep("* (FINAL ? 30 : 24), cyy = laneY[tk];\n          const tw = FINAL ? 7 : 6, tu = FINAL ? 7 : 6, td = FINAL ? 5.5 : 5;",
    "* (FINAL ? 34 : 24), cyy = laneY[tk];\n          const tw = FINAL ? 8.5 : 6, tu = FINAL ? 8.5 : 6, td = FINAL ? 6.5 : 5;")
rep("r: FINAL ? 12.5 : 10.5, fill: '#ffffff', stroke: WHO[m[2]], 'stroke-width': FINAL ? 3.2 : 2.4 });", "r: FINAL ? 14.5 : 10.5, fill: '#ffffff', stroke: WHO[m[2]], 'stroke-width': FINAL ? 3.4 : 2.4 });")
rep("r: FINAL ? 9.5 : 8.5, fill: bandFill(i) });", "r: FINAL ? 11.5 : 8.5, fill: bandFill(i) });")
rep("H('gatename', cx - 60, cyy + 15, 120, null, gname);", "H('gatename', cx - 60, cyy + 17, 120, null, gname);")
rep("  .gatename { font-size: 11px; line-height: 13px;", "  .gatename { font-size: 12px; line-height: 14px;")
rep("H('gatename', RIGHT - 146, yR + 15, 142, null, 'results arrive as new data')", "H('gatename', RIGHT - 166, yR + 17, 162, null, 'results arrive as new data')")

# 4 record heads: the same doubled badge as on the cards
rep("`<i class=\"${f.kind === 'code' ? 'hollow' : ''}\">${i + 1}</i>${cards[i].ttl}`",
    "`<i class=\"${f.kind === 'code' ? 'hollow' : (FINAL && (f.kind === 'many' || f.kind === 'two')) ? 'stacked' : ''}\">${i + 1}</i>${cards[i].ttl}`")
rep("  .fhead.ctr { text-align: center; }", "  .fhead.ctr { text-align: center; }\n  .fhead i.stacked { box-shadow: 2.5px 2.5px 0 0 #ffffff, 2.5px 2.5px 0 1.3px var(--layer); margin-right: 8px; }")

# 5 loop-backs: one arrowhead per target step, inside its column; step numbers in the labels; the two reframe lines join
old_a = s[s.index("    (FINAL ? [[4, 2, 'ask again', 18, 0, 0]"):s.index("    H('tracklabel', 30, yB + 4, 226, null, (FINAL ? '<b>LOOP BACK '")]
new_a = """    if (FINAL) {
      const yA = yR + 19;                                   // arrowheads end inside the column of the step they return to
      const dash = { fill: 'none', stroke: INK2, 'stroke-width': 1.5, 'stroke-dasharray': '6 5', 'stroke-linejoin': 'round' };
      const lab = (from, to, label, dy) => H('lbl c', (fcx(from) + fcx(to)) / 2 - 140, yB + dy - 9, 280, null, `<span style="background:#fff;padding:0 6px">${label} (${from + 1} → ${to + 1})</span>`);
      [[4, 2, 'ask again', 18], [9, 7, 'test again', 18], [10, 5, 'no option fits: reframe', 42]].forEach(([from, to, label, dy]) => {
        S('path', Object.assign({ d: `M${fcx(from)},${yB} V${yB + dy} H${fcx(to)} V${yA}`, 'marker-end': 'url(#ah2)' }, dash));
        lab(from, to, label, dy);
      });
      // the reframe from Assess joins the reframe from Decide: one arrow into Frame the problem
      S('path', Object.assign({ d: `M${fcx(12)},${yB} V${yB + 66} H${fcx(5)} V${yB + 42}` }, dash));
      S('circle', { cx: fcx(5), cy: yB + 42, r: 3, fill: INK2 });
      lab(12, 5, 'frame broken: reframe', 66);
    } else [[4, 2, 'ask again', 16, 0, 0], [9, 7, 'test again', 16, 0, 0], [10, 5, 'reframe', 36, 0, 0]].forEach(([from, to, label, dy, o1, o2]) => {
      S('path', { d: `M${fcx(from) + o1},${yB} V${yB + dy} H${fcx(to) + o2} V${yB + 3}`, fill: 'none', stroke: INK2, 'stroke-width': 1.5, 'stroke-dasharray': '6 5', 'stroke-linejoin': 'round', 'marker-end': 'url(#ah2)' });
      H('lbl c', (fcx(from) + fcx(to)) / 2 - 90, yB + dy - 9, 180, null, `<span style="background:#fff;padding:0 6px">${label}</span>`);
    });
"""
assert s.count(old_a) == 1
s = s.replace(old_a, new_a); n += 1
rep("y = yB + (FINAL ? 62 : 36) + 22;", "y = yB + (FINAL ? 66 : 36) + 22;")

# 6 slips: the data gate comes after Collect and after Build and test
rep("'raw log.', 'varied tasks; data gate checks items.'],", "'raw log.', 'varied tasks; data gate next.'],")
rep("'raw log.', 'one owner per option; data gate.'],", "'raw log.', 'one owner per option; data gate next.'],")
open(p, 'w', encoding='utf-8').write(s)
print('replacements', n)
