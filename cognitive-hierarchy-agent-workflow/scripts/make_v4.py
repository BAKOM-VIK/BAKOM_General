# Builds diagram/workflow-v4.html from the frozen prototype page: the chosen arrangement (#final, from G1)
# and the runner-up (#alt, from G2), with the changes listed in 7-decision/decision.md. Exact-string edits only.
import sys, pathlib
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
s = src.read_text(encoding='utf-8')
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, f'expected {n}, found {c}: {old[:70]!r}'
    s = s.replace(old, new)

rep('<title>Agent workflow with a method layer: prototypes</title>', '<title>Agent workflow with a method layer</title>')

# ---------- styles ----------
rep("""  .panel li::before { content: ""; position: absolute; left: 1px; top: 5px; width: 7px; height: 7px; border-radius: 50%; box-sizing: border-box; border: 1.6px solid var(--layer); background: var(--layer); }""",
    """  .panel li::before { content: ""; position: absolute; left: 0; top: 4px; width: 9px; height: 9px; border-radius: 50%; box-sizing: border-box; border: 1.8px solid var(--layer); background: var(--layer); }""")
rep("""  .panel .chk { font-size: 12.5px; line-height: 1.32; color: #474747; margin-top: 6px; padding-top: 6px; border-top: 1px solid #e6c8de; }""",
    """  .panel .chk { font-size: 13px; line-height: 1.36; color: #262626; margin-top: 7px; padding-top: 6px; border-top: 1px solid #e6c8de; }
  .panel .chk b { display: block; font-size: 11px; letter-spacing: 0.09em; font-weight: 700; color: #5c5c5c; margin-bottom: 2px; }
  .panel .chk span { display: flex; gap: 8px; }
  .panel .chk span i { font-style: normal; font-weight: 700; color: #191919; flex: none; width: 37px; }
  .bndg { display: flex; align-items: center; }
  .bndg .g { display: inline-flex; align-items: center; gap: 6px; margin-left: 12px; letter-spacing: 0; font-weight: 500; font-size: 13px; color: #333333; }
  .bndg .g b { font-weight: 700; color: #191919; }
  .legend.mleg { color: #5a1d4f; }
  .legend.mleg b.ml { font-size: 12.5px; letter-spacing: 0.09em; font-weight: 700; color: #8a2c79; }""")
rep("""  .legend i.h { box-sizing: border-box; border: 1.6px solid var(--layer); background: #ffffff; width: 8px; height: 8px; }
  .legend i.f { background: var(--layer); width: 8px; height: 8px; }""",
    """  .legend i.h { box-sizing: border-box; border: 1.8px solid var(--layer); background: #ffffff; width: 9px; height: 9px; }
  .legend i.f { background: var(--layer); width: 9px; height: 9px; }""")
rep("""  table.steps td .p { display: block; }""",
    """  table.steps td .p { display: block; }
  table.steps td .p.dot { position: relative; padding-left: 16px; }
  table.steps td .p.dot::before { content: ""; position: absolute; left: 0; top: 5px; width: 9px; height: 9px; border-radius: 50%; box-sizing: border-box; border: 1.8px solid var(--layer); background: var(--layer); }
  table.steps td .p.dot.d::before { background: #ffffff; }
  table.steps td .p.ck { display: flex; gap: 8px; }
  table.steps td .p.ck i { font-style: normal; font-weight: 700; color: #191919; flex: none; width: 38px; }""")

# ---------- variants ----------
rep("const hash = (location.hash || '#g1').slice(1);", "const hash = (location.hash || '#final').slice(1);")
a = s.index('  // ====================== G3: the first grid kept, one lane under it ======================')
b = s.index('  ({ g1: buildG1, g2: buildG2, g3: buildG3 })[variant]();')
s = s[:a] + s[b:]
rep('  ({ g1: buildG1, g2: buildG2, g3: buildG3 })[variant]();', '  ({ final: buildG1, alt: buildG2 })[variant]();')
rep('  // ====================== G1: on the cards ======================', '  // ====================== final: on the cards (from prototype G1) ======================')
rep('  // ====================== G2: map and table ======================', '  // ====================== alternative: map and table (from prototype G2) ======================')

# ---------- final (G1) ----------
# B: each gate is named where it sits, with who runs it
rep("""    [['UK', '↑ JUDGMENT APPLIED'], ['KI', '↑ ANALYSED'], ['ID', '↑ PROCESSED']].forEach(([k, t]) => {
      S('line', { x1: 30, y1: bnd[k], x2: right(4), y2: bnd[k], stroke: '#dcdcdc', 'stroke-width': 1 });
      H('bnd', 30, bnd[k] - 8, null, null, t);
    });
    // the column after the diamonds sits outside the hierarchy grid""",
    """    [['UK', '↑ JUDGMENT APPLIED', 'agents', 'knowledge gate', 'a separate agent'], ['KI', '↑ ANALYSED', 'code', 'information gate', 'fixed code'], ['ID', '↑ PROCESSED', 'code', 'data gate', 'fixed code']].forEach(([k, t, who, g, by]) => {
      S('line', { x1: 30, y1: bnd[k], x2: right(4), y2: bnd[k], stroke: '#dcdcdc', 'stroke-width': 1 });
      H('bnd bndg', 30, bnd[k] - 11, null, 22, `${t}<span class="g">${gateGlyph(who).replace('width="24" height="24"', 'width="20" height="20"')}<span><b>${g}:</b> ${by}</span></span>`);
    });
    // the column after the diamonds sits outside the hierarchy grid""")
# A: what code checks, and when
rep("""<div class="chk">Code checks the trace: ${m.when[0]}, ${m.when[1]}.</div></div>` : '';""",
    """<div class="chk"><b>CODE CHECKS</b><span><i>form</i>${m.when[0]}</span><span><i>trace</i>at the ${m.when[1]}</span></div></div>` : '';""")
# D: the fast path gets a visible start, and its label starts there
rep("""    H('lbl', colX[1] + 4, rowY.U - 37, 700, null, '<b>Fast path</b> for familiar, urgent or low-stakes work');

    // stores
    H('win', colX[0], gridBottom + 34, 1100, null, WINDOW);""",
    """    S('circle', { cx: colX[0] + 200, cy: rowY.U - 5, r: 3.6, fill: INK2 });
    H('lbl', colX[0] + 212, rowY.U - 37, 700, null, '<b>Fast path</b> for familiar, urgent or low-stakes work');

    // stores
    H('win', colX[0], gridBottom + 34, 1100, null, WINDOW);""")
# E: one row for the method layer's key, one for the rest
rep("""    const src = H('src', colX[0], storesY + 72, 1400, null, FLOORSRC);
    src.dataset.m = ''; src.dataset.place = 'floorsource';

    // legend and footer
    const ly = storesY + 108;
    H('legend', 30, ly, 1736, null,
      `<span><i style="background:${COL.person}"></i>Person</span>` +
      `<span><i style="background:${COL.agents}"></i>Reasoning agents</span>` +
      `<span><i style="background:${COL.code}"></i>Code and tools</span>` +
      `<span>${gateGlyph('code')}data gate, then information gate: fixed code</span>` +
      `<span>${gateGlyph('agents')}knowledge gate: a separate agent</span>` +
      `<span data-m><i class="pb"></i>the step’s plan on a form; its parts are the floor</span>` +
      `<span data-m><i class="f"></i>measured<i class="h" style="margin-left:8px"></i>doctrine or advice</span>`);
    H('foot', 30, ly + 38, 1736, null, FOOT);
    figH = ly + 38 + 44 + 14;""",
    """    // the method layer's key in one row, the rest of the key in the next
    const my = storesY + 80;
    H('legend mleg', 30, my, 1736, null,
      `<span data-m><b class="ml">METHOD LAYER</b></span>` +
      `<span data-m><i class="pb"></i>plan on a form; its parts are the floor: what code checks for</span>` +
      `<span data-m><i class="f"></i>measured<i class="h" style="margin-left:10px"></i>doctrine or advice</span>` +
      `<span data-m data-place="floorsource">${FLOORSRC}</span>`);
    const ly = my + 32;
    H('legend', 30, ly, 1736, null,
      `<span><i style="background:${COL.person}"></i>Person</span>` +
      `<span><i style="background:${COL.agents}"></i>Reasoning agents</span>` +
      `<span><i style="background:${COL.code}"></i>Code and tools</span>`);
    H('foot', 30, ly + 34, 1736, null, FOOT);
    figH = ly + 34 + 44 + 14;""")
# the panels grew by one line: card heights follow
rep("const hP = 100, hK = 330, hD = 296, hA = 124, gap = 34;", "const hP = 100, hK = 354, hD = 320, hA = 124, gap = 34;\n    const hFit = { 2: 286, 10: 320 };   // a card with a shorter plan ends where its plan ends")
rep("const hOf = s => M[s.n] ? (s.row === 'D' ? hD : hK) : (s.n === 13 ? hA : hP);", "const hOf = s => hFit[s.n] || (M[s.n] ? (s.row === 'D' ? hD : hK) : (s.n === 13 ? hA : hP));")
rep("solid(`M${cx(1)},${rowY.K + hK} V${rowY.D}`);                        // 2 -> 3", "solid(`M${cx(1)},${rowY.K + hFit[2]} V${rowY.D}`);                   // 2 -> 3")
rep("solid(`M${cx(4)},${rowY.I} V${rowY.K + hK}`);                        // 9 -> 10", "solid(`M${cx(4)},${rowY.I} V${rowY.K + hFit[10]}`);                  // 9 -> 10")

# ---------- alternative (G2) ----------
rep("""Each purple step starts with a plan on a form. Its required parts are the floor. Code checks them against the trace.</th></tr>`;""",
    """Each purple step starts with a plan on a form. Its required parts are the floor: what code checks for.</th></tr>`;""")
rep("""<th class="m" data-m>CHECKED</th></tr>`;""", """<th class="m" data-m>CODE CHECKS</th></tr>`;""")
rep("""<td class="m" data-m>${m.parts.map(([t, meas]) => `<span class="p">${t}${meas ? '' : '°'}</span>`).join('')}</td><td class="m" data-m>${m.when[0]}<span class="p">${m.when[1]}</span></td>`;""",
    """<td class="m" data-m>${m.parts.map(([t, meas]) => `<span class="p dot${meas ? '' : ' d'}">${t}</span>`).join('')}</td><td class="m" data-m><span class="p ck"><i>form</i>${m.when[0]}</span><span class="p ck"><i>trace</i>at the ${m.when[1]}</span></td>`;""")
rep("""    H('lbl c', P[6][0] + 60, P[6][1] - 24, P[11][0] - P[6][0] - 120, null, '<b>reframe</b>');
    { const l = H('lbl c', (P[6][0] + P[13][0]) / 2 - 42, yLow - 9, 84, null, '<b>reframe</b>'); l.style.background = '#ffffff'; }""",
    """    H('lbl c', P[6][0] + 60, P[6][1] - 24, P[11][0] - P[6][0] - 120, null, 'no option fits: <b>reframe</b>');
    { const l = H('lbl c', (P[6][0] + P[13][0]) / 2 - 92, yLow - 9, 184, null, 'frame broken: <b>reframe</b>'); l.style.background = '#ffffff'; }""")
rep("""    H('lbl r', xNew - 84, rowC.I - 8, 74, null, '<b>new data</b>');""",
    """    H('lbl r', xNew - 110, rowC.I - 17, 100, null, 'results return<br>as <b>new data</b>');""")
rep("""      const src = H('src', 40, tb + 14, 1716, null, FLOORSRC + ' &nbsp; ° doctrine or advice only.');
      src.dataset.m = ''; src.dataset.place = 'floorsource';
      H('legend', 30, tb + 46, 1736, null,""",
    """      H('legend mleg', 40, tb + 14, 1716, null,
        `<span data-m><i class="f"></i>measured<i class="h" style="margin-left:10px"></i>doctrine or advice</span>` +
        `<span data-m data-place="floorsource">${FLOORSRC}</span>`);
      H('legend', 30, tb + 46, 1736, null,""")
dst.write_text(s, encoding='utf-8')
print('written', dst, len(s), 'bytes')
