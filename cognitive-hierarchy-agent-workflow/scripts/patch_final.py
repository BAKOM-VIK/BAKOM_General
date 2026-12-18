# Adds the fifth arrangement, "final": the blend chosen at the decision gate.
# Reads the page as it was tested and writes the live page. Every replacement must match exactly once.
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
n = 0
def rep(old, new):
    global s, n
    assert s.count(old) == 1, (old[:90], s.count(old))
    s = s.replace(old, new); n += 1

# ---- flags and sizes
rep("const AXES = V === 'axes', SLIPS = V === 'slips', TRACKS = V === 'tracks', STRIPV = V === 'strip';",
    "const AXES = V === 'axes', SLIPS = V === 'slips', TRACKS = V === 'tracks', STRIPV = V === 'strip', FINAL = V === 'final';\n"
    "  // final = the blend chosen after the test: a short slip on every card, chance in the column heads, travel in the row\n"
    "  //         heads, and the record as three tracks under the grid, with numbered steps and read, write and gate marks\n"
    "  const AX = AXES || FINAL, SL = SLIPS || FINAL, NUM = STRIPV || FINAL;")
rep("const CNOTE = AXES ? 56 : 0; ", "const CNOTE = AX ? 56 : 0;   ")
rep("const STRIP = AXES ? 60 : SLIPS ? 92 : 0; ", "const STRIP = AXES ? 60 : SLIPS ? 92 : FINAL ? 78 : 0; ")
rep("const rowH = 176 + (AXES ? 42 : SLIPS ? 74 : 0), gap = 56,", "const rowH = 176 + (STRIP ? STRIP - 18 : 0), gap = 56,")

# ---- content for the final arrangement
rep("  const TRAVEL = {",
    "  const TM = '<span class=\"tm\">○</span>';      // thin support, marked where the weak element sits\n"
    "  const SLIPF = {\n"
    "    A:  ['nothing from agents yet.', 'the brief, pinned: short, word for word.', 'an agent challenges it first.'],\n"
    "    B:  ['the brief, with its questions.', 'tasks, to the raw log.', 'may hand back a question ' + TM],\n"
    "    C:  ['brief + one task (or the written gap); not others\\u2019 finds.', 'raw log, as found.', 'varied tasks; code checks items against source.'],\n"
    "    D:  ['no window: fixed code.', 'table, to checked entries.', 'same input, same output; gate run by code.'],\n"
    "    E:  ['analyst: brief + table; checker: one claim + its sources.', 'checked entries; open gaps.', 'checker on another model if possible.'],\n"
    "    F:  ['shown claims, open gaps, rival readings.', 'frame + criteria, pinned.', 'an agent challenges it first.'],\n"
    "    G:  ['brief + frame + criteria each; not others\\u2019 options.', 'options, to the raw log.', 'varied briefs and models.'],\n"
    "    Hc: ['one option each, start to finish (or the open question).', 'raw log, as found.', 'one owner per option; gate run by code.'],\n"
    "    I:  ['no window: fixed code.', 'table, to checked entries.', 'same input, same output; gate run by code.'],\n"
    "    J:  ['table + criteria; not the builders\\u2019 logs.', 'ranking, close calls, dissent: checked entries.', 'close calls repeated; agreement is not proof.'],\n"
    "    K:  ['shown ranking, close calls, dissent.', 'decision + task brief, pinned.', 'an agent challenges it first.'],\n"
    "    L:  ['one long window: task brief, step in hand, notes on file.', 'work + path, to raw log.', 'brief reread; each step tested; restart if off course ' + TM],\n"
    "    M:  ['shown results against the end state.', 'raw log, as new data.', 'check set re-run between runs.']\n"
    "  };\n"
    "  const CHANCEF = [\n"
    "    'A person’s words, written once.',\n"
    "    'Variety is designed in: different briefs, sources and models. Agents work apart ' + TM,\n"
    "    'Fixed code repeats exactly. Close judgments are repeated and cross-checked.',\n"
    "    'Variety is designed in: different briefs and models. Agents work apart ' + TM,\n"
    "    'Fixed code repeats exactly. Close calls are repeated and shown to the person.',\n"
    "    'One run is one draw. A restart is a new draw.'\n"
    "  ];\n"
    "  const TRAVELF = {\n"
    "    U: '<b>Goes to the pinned brief:</b> short, word for word, in every later window. Never summarised.',\n"
    "    K: '<b>Goes to the checked entries:</b> typed, with its sources. Passed on by reference.',\n"
    "    I: '<b>Goes to the checked entries:</b> tables built by fixed code. Passed on by reference.',\n"
    "    D: '<b>Stays in the raw log,</b> untouched. Checks go back to it.'\n"
    "  };\n"
    "  const GATEBYF = { UK: 'knowledge gate, run by a separate agent', KI: 'information gate, run by fixed code', ID: 'data gate, the first: fixed code checks each item against its stored source ' + TM };\n"
    "  const TRAVEL = {")

# ---- layer line, with the window explained once and the thin mark at the fresh window
rep("H('layerline', 30, 103, 1736, null, '<b>Context layer, in purple.</b> In this design nothing is carried in an agent’s memory: a person’s words are pinned, every step starts in a fresh window, and the record holds the rest.');",
    "H('layerline', 30, 103, 1736, null, FINAL\n"
    "    ? '<b>Context layer, in purple.</b> A window is everything an agent is given for one step. Nothing is carried in an agent’s memory: a person’s words are pinned, every step starts in a fresh window ' + TM + ', and the record holds the rest.'\n"
    "    : '<b>Context layer, in purple.</b> In this design nothing is carried in an agent’s memory: a person’s words are pinned, every step starts in a fresh window, and the record holds the rest.');")

# ---- column heads, row heads, gate notes
rep("if (AXES) { const n = H('ln', x, 352 + DY + 45, i === 5 ? lastW + 14 : 226, 49, '<b>Chance:</b> ' + CHANCE[i]);",
    "if (AX) { const n = H('ln', x, 352 + DY + 45, i === 5 ? lastW + 14 : 226, 49, '<b>Chance:</b> ' + (FINAL ? CHANCEF : CHANCE)[i]);")
rep("(AXES ? `<div class=\"ln\" data-travelrow=\"${k}\" style=\"margin-top:9px\">${TRAVEL[k]}</div>` : ''));",
    "(AX ? `<div class=\"ln\" data-travelrow=\"${k}\" style=\"margin-top:9px\">${(FINAL ? TRAVELF : TRAVEL)[k]}</div>` : ''));")
rep("if (AXES) H('ln one', 30 + b.offsetWidth + 2, bnd[k] - 8, null, null, GATEBY[k]).dataset.gateby = k;",
    "if (AX) H('ln one', 30 + b.offsetWidth + 2, bnd[k] - 8, null, null, (FINAL ? GATEBYF : GATEBY)[k]).dataset.gateby = k;")

# ---- cards: slip and number
rep("(SLIPS ? `<div class=\"win slip\" style=\"height:${STRIP}px\"><i>IN</i>${SLIP[c.id][0]} <i>OUT</i>${SLIP[c.id][1]} <i>GUARD</i>${SLIP[c.id][2]}</div>` : ''));",
    "(SL ? `<div class=\"win slip\" style=\"height:${STRIP}px\"><i>IN</i>${(FINAL ? SLIPF : SLIP)[c.id][0]} <i>OUT</i>${(FINAL ? SLIPF : SLIP)[c.id][1]} <i>GUARD</i>${(FINAL ? SLIPF : SLIP)[c.id][2]}</div>` : ''));")
rep("    if (STRIPV) {\n      const k = FRAME[c.id].kind, num = cards.indexOf(c) + 1;",
    "    if (NUM) {\n      const k = FRAME[c.id].kind, num = cards.indexOf(c) + 1;")
rep("  if (AXES) H('readl', colX[0] + 12, rowY.I + 8, 214, null,",
    "  if (FINAL) H('readl', colX[0] + 12, rowY.I + 8, 214, null, '<b>How to read the purple layer</b>The slip on a card says what that step is given, its window (IN), where its output goes (OUT) and what guards it (GUARD). Column heads say how each phase handles chance. The number leads to the same step in the record under the grid. ' + TM + ' marks thin support.');\n"
    "  if (AXES) H('readl', colX[0] + 12, rowY.I + 8, 214, null,")

# ---- the results arrow: in the final arrangement it is drawn later, into the raw log track
rep("  solid(`M${lastC},${rowY.K + rowH} V${gridBottom + 28}`);                  // Assess -> record",
    "  if (!FINAL) solid(`M${lastC},${rowY.K + rowH} V${gridBottom + 28}`);      // Assess -> record")
rep("  H('lbl', lastC + 12, rowY.I + 60, 100, null, 'results return<br>as <b>new data</b>');",
    "  H('lbl', lastC + 12, rowY.I + 60, 100, null, FINAL ? 'results return<br>as <b>new data</b>,<br>to the raw log' : 'results return<br>as <b>new data</b>');")
rep("  H('lbl', colX[1] + 14, rowY.U - 39, 720, null, '<b>Fast path</b> for familiar, urgent or low-stakes work: decide now, agents validate afterwards');",
    "  H('lbl', colX[1] + 14, rowY.U - 39, 820, null, FINAL ? '<b>Fast path</b>, from Set direction straight to Decide, for familiar, urgent or low-stakes work: decide now, agents validate afterwards' : '<b>Fast path</b> for familiar, urgent or low-stakes work: decide now, agents validate afterwards');")

# ---- under the grid: the record as tracks
rep("  if (!STRIPV) {\n    // the record: three stores outside every window, and the check set that guards them between runs",
    "  if (!NUM) {\n    // the record: three stores outside every window, and the check set that guards them between runs")
rep("    const yHead = y + 44, yP = y + 104, lane = 38, yC = yP + lane, yR = yC + lane, yF = yR + 30, fh = 100;",
    "    const yHead = y + (FINAL ? 28 : 44), yP = y + (FINAL ? 96 : 104), lane = FINAL ? 52 : 38, yC = yP + lane, yR = yC + lane, yF = yR + 30, fh = 100;")
rep("    H('blocklabel', 30, y, 222, null, '<b>RECORD AND WINDOWS</b><span>Every step is a frame: its context window. Each frame starts empty and is filled from three stores.</span>');",
    "    H('blocklabel', 30, y, 222, null, FINAL\n"
    "      ? '<b>THE RECORD</b><span>Three stores outside every window. Agents hand on references, not retellings.</span>'\n"
    "      : '<b>RECORD AND WINDOWS</b><span>Every step is a frame: its context window. Each frame starts empty and is filled from three stores.</span>');")
rep("      const el = H('phase', fx(a) + 6, y, (b - a + 1) * fw - 12, null, `<b>${name}</b><span>${sub}</span>`);\n      el.dataset.chancecol = i;\n      boxEls.push(['phase ' + name, el, 38]);\n      el.style.height = '38px';\n      S('line', { x1: fx(a) + 6, y1: y + 40, x2: fx(b + 1) - 6, y2: y + 40, stroke: LAYER, 'stroke-width': 1.4 });",
    "      const ph = FINAL ? 20 : 38;\n"
    "      const el = H('phase', fx(a) + 6, y, (b - a + 1) * fw - 12, null, FINAL ? `<b>${name}</b>` : `<b>${name}</b><span>${sub}</span>`);\n"
    "      if (!FINAL) el.dataset.chancecol = i;\n"
    "      boxEls.push(['phase ' + name, el, ph]);\n"
    "      el.style.height = ph + 'px';\n"
    "      S('line', { x1: fx(a) + 6, y1: y + ph + 2, x2: fx(b + 1) - 6, y2: y + ph + 2, stroke: LAYER, 'stroke-width': 1.4 });")
rep("    [['PINNED BRIEF', 'a person’s words, word for word', yP], ['CHECKED ENTRIES', 'typed; entered only through a gate', yC], ['RAW LOG', 'as found; added to, never edited', yR]].forEach(([t, sub, ty]) => {\n      H('tracklabel', 30, ty - 15, 226, null, `<b>${t}</b><span>${sub}</span>`);\n    });",
    "    (FINAL\n"
    "      ? [['PINNED BRIEF', 'a person’s words: short, word for word; only the person changes them', yP],\n"
    "         ['CHECKED ENTRIES', 'typed, with sources, date and model; entered only through a gate', yC],\n"
    "         ['RAW LOG', 'findings, tasks, options and paths, as found; added to, never edited', yR]]\n"
    "      : [['PINNED BRIEF', 'a person’s words, word for word', yP], ['CHECKED ENTRIES', 'typed; entered only through a gate', yC], ['RAW LOG', 'as found; added to, never edited', yR]]).forEach(([t, sub, ty]) => {\n"
    "      const tl = H('tracklabel', 30, ty - (FINAL ? 22 : 15), 226, FINAL ? 48 : null, `<b>${t}</b><span>${sub}</span>`);\n"
    "      if (FINAL) boxEls.push(['track label ' + t, tl, 48]);\n"
    "    });")
# marks: in the final arrangement a repeated read is drawn once, and every gate ring is named
rep("        const ms = f.m.filter(m => m[0] === tk);\n        ms.forEach((m, j) => {",
    "        let ms = f.m.filter(m => m[0] === tk);\n"
    "        if (FINAL) ms = ms.filter((m, j) => ms.findIndex(q => q[1] === m[1] && q[2] === m[2]) === j);\n"
    "        ms.forEach((m, j) => {")
rep("          if (tk === 'P' && j === 0 || !f.m.some(mm => mm[0] === 'P')) if (!hd.dataset.t) { tri.setAttribute('data-travelcard', id); hd.dataset.t = '1'; }",
    "          if (tk === 'P' && j === 0 || !f.m.some(mm => mm[0] === 'P')) if (!hd.dataset.t) { tri.setAttribute('data-travelcard', id); hd.dataset.t = '1'; }\n"
    "          if (FINAL && m[2]) {\n"
    "            const gname = m[2] === 'person' ? 'the person’s gate' : m[2] === 'agent' ? 'knowledge gate' : tk === 'R' ? 'data gate' : 'information gate';\n"
    "            H('gatename', cx - 60, cyy + 13, 120, null, gname);\n"
    "          }")
rep("      // the frame: what the window holds\n      if (f.kind === 'many' || f.kind === 'two') S('rect',",
    "      // the frame: what the window holds (not in the final arrangement, where the slip on the card says it)\n      if (FINAL) return;\n      if (f.kind === 'many' || f.kind === 'two') S('rect',")
rep("    H('tracklabel', 30, yF + 8, 226, null, '<b>WINDOW</b><span>what the step is given; struck through = kept out; dashed = no window</span>');\n    // loops back: a fresh start with the gap written down\n    const yB = yF + fh + 8;\n    [[4, 2, 'ask again', 16], [9, 7, 'test again', 16], [10, 5, 'reframe', 36]].forEach(([from, to, label, dy]) => {\n      S('path', { d: `M${fcx(from)},${yB} V${yB + dy} H${fcx(to)} V${yB + 3}`,",
    "    if (!FINAL) H('tracklabel', 30, yF + 8, 226, null, '<b>WINDOW</b><span>what the step is given; struck through = kept out; dashed = no window</span>');\n"
    "    // loops back: a fresh start with the gap written down\n"
    "    const yB = FINAL ? yR + 34 : yF + fh + 8;\n"
    "    (FINAL ? [[4, 2, 'ask again', 18, 0, 0], [9, 7, 'test again', 18, 0, 0], [10, 5, 'no option fits: reframe', 40, 0, 9], [12, 5, 'frame broken: reframe', 62, 0, -9]]\n"
    "           : [[4, 2, 'ask again', 16, 0, 0], [9, 7, 'test again', 16, 0, 0], [10, 5, 'reframe', 36, 0, 0]]).forEach(([from, to, label, dy, o1, o2]) => {\n"
    "      S('path', { d: `M${fcx(from) + o1},${yB} V${yB + dy} H${fcx(to) + o2} V${yB + 3}`,")
rep("      H('lbl c', (fcx(from) + fcx(to)) / 2 - 60, yB + dy - 9, 120, null, `<span style=\"background:#fff;padding:0 6px\">${label}</span>`);",
    "      H('lbl c', (fcx(from) + fcx(to)) / 2 - 90, yB + dy - 9, 180, null, `<span style=\"background:#fff;padding:0 6px\">${label}</span>`);")
rep("    H('tracklabel', 30, yB + 4, 226, null, '<b>LOOP BACK</b><span>a fresh start, with the gap written down</span>');\n    y = yB + 36 + 22;\n    const kn = H('ln', X0, y, RIGHT - X0, null,",
    "    H('tracklabel', 30, yB + 4, 226, null, '<b>LOOP BACK</b><span>a fresh start, with the gap written down' + (FINAL ? ' ' + TM : '') + '</span>');\n"
    "    y = yB + (FINAL ? 62 : 36) + 22;\n"
    "    if (FINAL) {\n"
    "      // results return as new data: the arrow from Assess runs down the right margin into the raw log track\n"
    "      solid(`M${lastC},${rowY.K + rowH} V${gridBottom + 21} H${RIGHT + 16} V${yR} H${RIGHT + 3}`);\n"
    "      // between runs: the stores carry over and the check set is re-run\n"
    "      H('tracklabel', 30, y - 2, 226, null, '<b>BETWEEN RUNS</b><span>the check set</span>');\n"
    "      const br = H('ln', X0, y, RIGHT - X0, null, 'The three stores carry over to the next run. A <b>check set</b>, tasks with answers a person has confirmed, is re-run on a schedule and after any known change of model, prompt or harness.');\n"
    "      y += Math.max(br.offsetHeight, 34) + 14;\n"
    "    }\n"
    "    const kn = H('ln', X0, y, RIGHT - X0, null, FINAL ? '<b>Marks.</b> The numbers match the cards. A triangle pointing down: the step reads from that store. A filled triangle pointing up: it writes to it. A ring: the read or write passes a gate, and its colour shows who runs it. The pinned brief gains a part at each of the three points where a person judges.' :")

# ---- legend rows for the final arrangement
rep("    (STRIPV ? '<span><em class=\"fnum\" style=\"position:static;display:inline-block\">7</em>the step’s number in the strip under the grid</span>' : '') +",
    "    (STRIPV ? '<span><em class=\"fnum\" style=\"position:static;display:inline-block\">7</em>the step’s number in the strip under the grid</span>' : '') +\n"
    "    (FINAL ? '<span>slip on a card: what the step is given, where its output goes, what guards it</span><span><em class=\"fnum\" style=\"position:static;display:inline-block\">7</em>the step’s number in the record</span>' : '') +")
rep("    '<span>○ thin support: one study in another setting, or this proposal’s own inference</span>');",
    "    (FINAL ? '<span>' + TM + ' thin support: one study in another setting, mixed findings, or this proposal’s own inference</span>'\n"
    "           : '<span>○ thin support: one study in another setting, or this proposal’s own inference</span>'));")

# ---- styles
rep("  /* strip arrangement */",
    "  .tm { color: var(--layer); font-weight: 700; font-style: normal; }\n"
    "  .gatename { font-size: 11px; line-height: 13px; color: #474747; text-align: center; white-space: nowrap; }\n"
    "  /* strip arrangement */")
open(dst, 'w', encoding='utf-8').write(s)
print('replacements applied:', n)
