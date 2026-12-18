#!/usr/bin/env python3
"""Update the layer content of workflow-v2.html after the second claims review and the third proposal,
and add the fourth arrangement (strip). usage: python3 -I patch_v2_content.py <in.html> <out.html>
Every replacement must match exactly once, otherwise nothing is written."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
n = 0
def rep(old, new, count=1):
    global s, n
    assert s.count(old) == count, ('not unique or missing', old[:90], s.count(old))
    s = s.replace(old, new); n += 1

# ---------- variants
rep("""  // slips  = every card carries a slip that says what it is given (IN), where its output goes (OUT) and what guards it (GUARD)
  const V = (location.hash || '#axes').slice(1);
  const AXES = V === 'axes', SLIPS = V === 'slips', TRACKS = V === 'tracks';""",
"""  // slips  = every card carries a slip that says what it is given (IN), where its output goes (OUT) and what guards it (GUARD)
  // strip  = the grid stays as in loop 1 apart from a number on each card; under it every step is a frame (its window)
  //          on three tracks (the stores of the record), with marks for what it reads and writes
  const V = (location.hash || '#axes').slice(1);
  const AXES = V === 'axes', SLIPS = V === 'slips', TRACKS = V === 'tracks', STRIPV = V === 'strip';""")

# ---------- content
rep("""    A:  ['Pinned from here:', 'the brief, word for word, at the top of every later window.'],
    B:  ['Window:', 'brief + open questions. After a loop back, also the written gap.'],
    C:  ['One window per task:', 'brief + that task. Not the other collectors’ finds.'],""",
"""    A:  ['Pinned from here:', 'the brief, kept short, word for word in every later window.'],
    B:  ['Window:', 'the brief, with its questions. Tasks are filed in the raw log.'],
    C:  ['One window per task:', 'brief + that task (or the written gap). Not the others’ finds.'],""")
rep("""    Hc: ['One window per option,', 'start to finish. Results go to the raw log.'],""",
    """    Hc: ['One window per option,', 'start to finish; after a loop back, + the open question.'],""")
rep("""    A:  ['nothing from agents yet.', 'the brief, pinned: word for word at the top of every later window.', 'an agent challenges it first.'],
    B:  ['brief + open questions; after a loop back, the written gap.', 'tasks, by reference.', 'may hand back a question.'],
    C:  ['brief + one task each; not the others\\u2019 finds.', 'raw log, as found.', 'varied tasks and sources; gate run by code.'],""",
"""    A:  ['nothing from agents yet.', 'the brief, pinned: short, word for word in every later window.', 'an agent challenges it first.'],
    B:  ['the brief, with its questions.', 'tasks, to the raw log.', 'may hand back a question.'],
    C:  ['brief + one task (or the written gap); not the others\\u2019 finds.', 'raw log, as found.', 'varied tasks; code checks each item against its source.'],""")
rep("""    G:  ['brief + frame + criteria each; not the others\\u2019 options.', 'options, by reference.', 'varied briefs and models.'],
    Hc: ['one option each, start to finish.', 'raw log, as found.', 'one owner per option; gate run by code.'],""",
"""    G:  ['brief + frame + criteria each; not the others\\u2019 options.', 'options, to the raw log.', 'varied briefs and models.'],
    Hc: ['one option each, start to finish (or the open question).', 'raw log, as found.', 'one owner per option; gate run by code.'],""")
rep("""    L:  ['task brief, step in hand, notes on file.', 'work and its path, to the raw log.', 'brief reread, each step tested, restart if off course.'],
    M:  ['shown results against the end state.', 'raw log, as new data.', 'check set re-run after any change of model, prompt or harness.']""",
"""    L:  ['task brief, step in hand, notes on file.', 'work and its path, to the raw log.', 'brief reread, each step tested; off course, restart from the brief.'],
    M:  ['shown results against the end state.', 'raw log, as new data.', 'check set re-run on a schedule and after any change.']""")
rep("""    U: '<b>Travels pinned:</b> word for word, at the top of every later window.',""",
    """    U: '<b>Travels pinned:</b> short, word for word, in every later window. Never summarised.',""")
rep("""  const GATEBY = { UK: 'gate run by a separate agent', KI: 'gate run by fixed code', ID: 'gate run by fixed code' };""",
    """  const GATEBY = { UK: 'gate run by a separate agent', KI: 'gate run by fixed code', ID: 'first gate, by fixed code: each item against its stored source' };""")
rep("""    ['PINNED BRIEF', 'a person’s words', 'Direction, then frame and criteria, then decision. Word for word, current version only. Only the person changes it.'],
    ['CHECKED ENTRIES', 'information and knowledge', 'Typed: level, statement, sources, date, model, checked by, status. Entered only through a gate. Can be marked replaced or withdrawn.'],
    ['RAW LOG', 'data', 'Findings, test results and every agent’s path, as found. Added to, never edited. What every gate checks against.']
  ];""",
"""    ['PINNED BRIEF', 'a person’s words', 'Direction, then frame and criteria, then decision. Short, word for word, current version only. Only the person changes it.'],
    ['CHECKED ENTRIES', 'information and knowledge', 'Typed: level, statement, sources, date, model, checked by, status. Entered only through a gate. Can be marked replaced or withdrawn.'],
    ['RAW LOG', 'data and unchecked work', 'Findings, test results, tasks, options and every agent’s path, as found. Added to, never edited. What every gate checks against.'],
    ['CHECK SET', 'between runs', 'Tasks with answers a person has confirmed. Re-run on a schedule and after any known change of model, prompt or harness.']
  ];""")
rep("""  const RISKS = [
    ['CONTEXT', 'every agent step', 'A window that fills with rival or outdated material gives worse output, long before it is full.', 'Every step starts in a fresh window: the pinned brief plus what its task needs from the record.', THIN],
    ['CONTEXT', 'every hand-off', 'Summaries and hand-offs lose standing rules and what only a minority found.', 'A person’s words travel pinned. Everything else travels as typed entries, by reference.', ''],
    ['CONTEXT', 'every gate', 'An early error travels, and every rewrite makes it harder to spot.', 'A gate checks against the source before entry and can send work back. A wrong entry is withdrawn and what was built on it rechecked.', THIN],
    ['CONTEXT', 'every task and loop', 'Agents guess or act when they should ask.', 'Any task may hand back a question. A loop back is a fresh start with the gap written down, within the budget.', THIN],
    ['DRIFT', 'Execute', 'In a long run an agent slides away from its brief by copying its own recent steps.', 'Execute keeps notes on file, rereads the brief, tests each small step and restarts when off course.', ''],
    ['DRIFT', 'between runs', 'Models, prompts and notes change between runs although nobody changed the process.', 'Every entry carries its date and model. After any change, a check set with confirmed answers is re-run.', ''],
    ['CHANCE', 'every agent step', 'The same agent on the same input takes a different path each time. One run is one draw.', 'Fixed code where the same answer is needed. Close judgments are repeated. Agreement is a warning light, not proof.', ''],
    ['CHANCE', 'diverging and converging phases', 'The same model with the same context gives the same ideas and the same mistakes.', 'Variety designed in when diverging. When converging, a checker with a different window, model or evidence.', '']
  ];""",
"""  // theme, place on the map, what goes wrong, the guard, when it still gets through, mark for thin support
  const RISKS = [
    ['CONTEXT · DRIFT', 'every agent step', 'A window that fills with rival or outdated material gives worse output, long before it is full.', 'Every step starts in a fresh window: the pinned brief plus what its task needs from the record.', 'the task needed something that was left out.', THIN],
    ['CONTEXT', 'every hand-off', 'Summaries lose standing rules they were not told to keep. Merges drop what only a minority of inputs carried.', 'A person’s words travel pinned: short, never summarised. The rest travels as typed entries, by reference. Merges carry dissent forward.', 'the pin grows long, or later text poses as the person.', ''],
    ['CONTEXT · CHANCE', 'every gate', 'An early error travels, and every rewrite makes it harder to spot.', 'Gates check against the stored source before entry and can send work back. The first gate matters most. A wrong entry is withdrawn, and what was built on it rechecked.', 'the source itself is wrong and no second source disagrees.', THIN],
    ['CONTEXT', 'every task and loop', 'Agents guess or act when they should ask.', 'Any task may hand back a question. A loop back is a fresh start with the gap written down, within the budget.', 'the agent does not notice that it is guessing.', THIN],
    ['DRIFT · CHANCE', 'Execute', 'In a long run an agent slides away from its brief by copying its own recent steps.', 'Execute keeps notes on file, rereads the brief and tests each small step. Off course, it restarts from the brief and the last tested step.', 'each step passes its test while the whole slides. Assess is the backstop.', THIN + ': the restart'],
    ['DRIFT', 'between runs', 'Models, prompts and notes change between runs, sometimes without notice.', 'Every entry carries its date and model. A check set with confirmed answers is re-run on a schedule and after any known change.', 'the check set is too small or no longer fits the model.', ''],
    ['CHANCE', 'every agent step', 'The same agent on the same input can take a different path each time, even at temperature 0. One run is one draw.', 'Fixed code where the same answer is needed. Close judgments are repeated with the wording varied. Agreement is a weak warning light, not proof.', 'every repeat is wrong in the same way.', ''],
    ['CHANCE', 'diverging and converging phases', 'The same model with the same context gives similar ideas and shares its mistakes.', 'Variety designed in when diverging. When converging, check against evidence by code or test; otherwise a checker on a different model.', 'the second model shares the first one’s error.', '']
  ];
  // strip arrangement: what each window holds, as short tokens (x = kept out), and what it reads and writes
  // marks: [track, kind, gate]  track P = pinned brief, C = checked entries, R = raw log; kind r = reads, w = writes
  const FRAME = {
    A:  { kind: 'person', t: ['writes the brief', 'pinned from here'], m: [['P', 'w']] },
    B:  { kind: 'one', t: ['the brief', 'its questions'], m: [['P', 'r'], ['R', 'w']] },
    C:  { kind: 'many', t: ['the brief', 'one task, or the written gap', '<s>others’ finds</s>'], m: [['P', 'r'], ['R', 'r'], ['R', 'w']] },
    D:  { kind: 'code', t: ['no window', 'fixed code'], m: [['R', 'r', 'code'], ['C', 'w', 'code']] },
    E:  { kind: 'two', t: ['analyst: brief + table', 'checker: one claim + its sources'], m: [['P', 'r'], ['C', 'r'], ['C', 'w', 'agent'], ['R', 'r']] },
    F:  { kind: 'person', t: ['shown: claims, open gaps, rival readings'], m: [['C', 'r'], ['P', 'w', 'person']] },
    G:  { kind: 'many', t: ['brief + frame + criteria', '<s>others’ options</s>'], m: [['P', 'r'], ['R', 'w']] },
    Hc: { kind: 'many', t: ['one option, start to finish', 'or the open question'], m: [['P', 'r'], ['R', 'r'], ['R', 'w']] },
    I:  { kind: 'code', t: ['no window', 'fixed code'], m: [['R', 'r', 'code'], ['C', 'w', 'code']] },
    J:  { kind: 'many', t: ['table + criteria', '<s>builders’ logs</s>'], m: [['P', 'r'], ['C', 'r'], ['C', 'w', 'agent']] },
    K:  { kind: 'person', t: ['shown: ranking, close calls, dissent'], m: [['C', 'r'], ['P', 'w', 'person']] },
    L:  { kind: 'long', t: ['one long window', 'task brief, step in hand, notes on file'], m: [['P', 'r'], ['P', 'r'], ['R', 'r'], ['R', 'w']] },
    M:  { kind: 'person', t: ['shown: results against the end state'], m: [['P', 'r'], ['R', 'r'], ['R', 'w']] }
  };
  const PHASE = [
    ['DIRECT', 'written once', 0, 0],
    ['1 DISCOVER', 'chance: vary on purpose, work apart', 1, 2],
    ['2 DEFINE', 'chance: fixed code; repeat close calls, cross-check', 3, 5],
    ['3 DEVELOP', 'chance: vary on purpose, work apart', 6, 7],
    ['4 DELIVER', 'chance: fixed code; repeat close calls, show the person', 8, 10],
    ['ACT AND ASSESS', 'chance: one run is one draw', 11, 12]
  ];""")

# ---------- cards: number badge in the strip arrangement
rep("""    d.dataset.card = c.id; d.dataset.col = c.col; d.dataset.row = c.row;
    els.push([c.id, d]);""",
"""    d.dataset.card = c.id; d.dataset.col = c.col; d.dataset.row = c.row;
    if (STRIPV) {
      const k = FRAME[c.id].kind, num = cards.indexOf(c) + 1;
      const b = document.createElement('div');
      b.className = 'fnum' + (k === 'code' ? ' hollow' : '') + (k === 'many' || k === 'two' ? ' stacked' : '');
      b.textContent = num;
      d.appendChild(b);
    }
    els.push([c.id, d]);""")

# ---------- under the grid: the record as four boxes, or as the strip
rep("""  // the record: three stores outside every window
  const sH = 96;
  H('blocklabel', 30, y + 8, 222, null, '<b>THE RECORD</b><span>Three stores outside every window. Agents hand on references to it, not retellings.</span>');
  const sW = [493, 493, 494];
  let sx = colX[0];
  STORES.forEach(([t, sub, txt], i) => {
    boxEls.push(['store ' + t, H('store', sx, y, sW[i], sH, `<b>${t}<small>${sub}</small></b>${txt}`), sH]);
    sx += sW[i] + 12;
  });
  y += sH + 12;
  if (TRACKS) {
    const tr = H('ln', colX[0], y, RIGHT - colX[0], null, '<b>How each level’s output travels.</b> Understanding travels pinned. Knowledge and information travel by reference, as typed entries. Data stays in the raw log, and checks go back to it. <b>Gates</b> are run by fixed code (data, information), a separate agent (knowledge) and the person (understanding).');
    tr.dataset.travelall = '1';
    y += tr.offsetHeight + 12;
  }
  y += 14;""",
"""  if (!STRIPV) {
    // the record: three stores outside every window, and the check set that guards them between runs
    const sH = 100, sWn = (RIGHT - colX[0] - 3 * 12) / 4;
    H('blocklabel', 30, y + 8, 222, null, '<b>THE RECORD</b><span>Three stores outside every window. Agents hand on references to it, not retellings.</span>');
    STORES.forEach(([t, sub, txt], i) => {
      boxEls.push(['store ' + t, H('store' + (i === 3 ? ' guardbox' : ''), colX[0] + i * (sWn + 12), y, sWn, sH, `<b>${t}<small>${sub}</small></b>${txt}`), sH]);
    });
    y += sH + 12;
    if (TRACKS) {
      const tr = H('ln', colX[0], y, RIGHT - colX[0], null, '<b>How each level’s output travels.</b> Understanding travels pinned. Knowledge and information travel by reference, as typed entries. Data stays in the raw log, and checks go back to it. <b>Gates</b> are run by fixed code (data, information), a separate agent (knowledge) and the person (understanding). The first gate checks each item against its stored source.');
      tr.dataset.travelall = '1';
      y += tr.offsetHeight + 12;
    }
    y += 14;
  } else {
    // ----- the strip: every step is a frame (its window) on three tracks (the stores of the record) -----
    const X0 = colX[0], fw = (RIGHT - X0) / 13, fx = i => X0 + i * fw, fcx = i => X0 + (i + 0.5) * fw;
    const yHead = y + 44, yP = y + 104, lane = 38, yC = yP + lane, yR = yC + lane, yF = yR + 30, fh = 100;
    const order = cards.map(c => c.id);
    H('blocklabel', 30, y, 222, null, '<b>THE RECORD AND THE WINDOWS</b><span>Every step is a frame: its context window. Every frame starts empty and is filled from three stores outside it.</span>');
    // phases, with how each handles chance
    PHASE.forEach(([name, sub, a, b], i) => {
      const el = H('phase', fx(a) + 6, y, (b - a + 1) * fw - 12, null, `<b>${name}</b><span>${sub}</span>`);
      el.dataset.chancecol = i;
      boxEls.push(['phase ' + name, el, 38]);
      el.style.height = '38px';
      S('line', { x1: fx(a) + 6, y1: y + 40, x2: fx(b + 1) - 6, y2: y + 40, stroke: LAYER, 'stroke-width': 1.4 });
    });
    // tracks
    [['PINNED BRIEF', 'a person’s words, word for word', yP], ['CHECKED ENTRIES', 'typed; entered only through a gate', yC], ['RAW LOG', 'as found; added to, never edited', yR]].forEach(([t, sub, ty]) => {
      H('tracklabel', 30, ty - 15, 226, null, `<b>${t}</b><span>${sub}</span>`);
    });
    S('line', { x1: X0, y1: yC, x2: RIGHT, y2: yC, stroke: 'rgba(176,57,154,0.45)', 'stroke-width': 1.4 });
    S('line', { x1: X0, y1: yR, x2: RIGHT, y2: yR, stroke: 'rgba(176,57,154,0.45)', 'stroke-width': 1.4 });
    // the pinned brief gains a part at each of the three points where a person judges
    S('line', { x1: X0, y1: yP, x2: fcx(0), y2: yP, stroke: 'rgba(176,57,154,0.45)', 'stroke-width': 1.4, 'stroke-dasharray': '3 4' });
    [[0, 5, 2.4], [5, 10, 4.2], [10, 13, 6]].forEach(([a, b, w]) => S('line', { x1: fcx(a), y1: yP, x2: b === 13 ? RIGHT : fcx(b), y2: yP, stroke: LAYER, 'stroke-width': w, 'stroke-linecap': 'butt' }));
    const laneY = { P: yP, C: yC, R: yR };
    order.forEach((id, i) => {
      const f = FRAME[id];
      // head: number and name
      const hd = H('fhead', fx(i) + 4, yHead, fw - 8, 40, `<i class="${f.kind === 'code' ? 'hollow' : ''}">${i + 1}</i>${cards[i].ttl}`);
      boxEls.push(['frame head ' + (i + 1), hd, 40]);
      // marks on the tracks
      ['P', 'C', 'R'].forEach(tk => {
        const ms = f.m.filter(m => m[0] === tk);
        ms.forEach((m, j) => {
          const cx = fcx(i) + (j - (ms.length - 1) / 2) * 24, cyy = laneY[tk];
          if (m[2]) S('circle', { cx: cx, cy: cyy, r: 10.5, fill: '#ffffff', stroke: WHO[m[2]], 'stroke-width': 2.4 });
          else S('circle', { cx: cx, cy: cyy, r: 8.5, fill: '#ffffff' });
          const up = m[1] === 'w';
          const tri = S('polygon', { points: up ? `${cx},${cyy - 6} ${cx + 6},${cyy + 5} ${cx - 6},${cyy + 5}` : `${cx},${cyy + 6} ${cx + 6},${cyy - 5} ${cx - 6},${cyy - 5}`, fill: up ? LAYER : '#ffffff', stroke: LAYER, 'stroke-width': 1.6, 'stroke-linejoin': 'round' });
          if (tk === 'P' && j === 0 || !f.m.some(mm => mm[0] === 'P')) if (!hd.dataset.t) { tri.setAttribute('data-travelcard', id); hd.dataset.t = '1'; }
        });
      });
      // the frame: what the window holds
      if (f.kind === 'many' || f.kind === 'two') S('rect', { x: fx(i) + 9, y: yF + 5, width: fw - 12, height: fh, rx: 7, fill: '#ffffff', stroke: 'rgba(176,57,154,0.5)', 'stroke-width': 1.2 });
      S('rect', { x: fx(i) + 5, y: yF, width: fw - 12, height: fh, rx: 7, fill: f.kind === 'code' ? '#ffffff' : '#faeef6', stroke: LAYER, 'stroke-width': 1.3, 'stroke-dasharray': f.kind === 'code' ? '4 3' : 'none' });
      const fr = H('frame', fx(i) + 5, yF, fw - 12, fh, f.t.map(t => `<p>${t}</p>`).join(''));
      fr.dataset.wincard = id;
      boxEls.push(['frame ' + (i + 1), fr, fh]);
    });
    H('tracklabel', 30, yF + 8, 226, null, '<b>WINDOW</b><span>what the step is given; struck through = kept out; dashed = no window</span>');
    // loops back: a fresh start with the gap written down
    const yB = yF + fh + 8;
    [[4, 2, 'ask again', 16], [9, 7, 'test again', 16], [10, 5, 'reframe', 36]].forEach(([from, to, label, dy]) => {
      S('path', { d: `M${fcx(from)},${yB} V${yB + dy} H${fcx(to)} V${yB + 3}`, fill: 'none', stroke: INK2, 'stroke-width': 1.5, 'stroke-dasharray': '6 5', 'stroke-linejoin': 'round', 'marker-end': 'url(#ah2)' });
      H('lbl c', (fcx(from) + fcx(to)) / 2 - 60, yB + dy - 9, 120, null, `<span style="background:#fff;padding:0 6px">${label}</span>`);
    });
    H('tracklabel', 30, yB + 4, 226, null, '<b>LOOP BACK</b><span>a fresh start, with the gap written down</span>');
    y = yB + 36 + 22;
    const kn = H('ln', X0, y, RIGHT - X0, null, '<b>Marks.</b> A triangle pointing down: the window reads from that store. A filled triangle pointing up: it writes to it. A ring: the read or write passes a gate, and its colour shows who runs it. The first gate checks each item against its stored source. The heavy line is a person’s words, pinned: it gains a part at each of the three points where a person judges. <b>Between runs</b> the tracks carry over, and a check set with answers a person has confirmed is re-run on a schedule and after any known change of model, prompt or harness.');
    kn.dataset.travelall = '1';
    y += kn.offsetHeight + 26;
  }""")

rep("""  H('rgtitle', 30, y, 700, null, 'WHAT GOES WRONG, AND WHAT THE LAYER DOES ABOUT IT');""",
    """  H('rgtitle', 30, y, 730, null, 'WHAT GOES WRONG, WHAT GUARDS AGAINST IT, AND WHEN IT STILL GETS THROUGH');""")
rep("""  const gW = 425, gH = 132;
  RISKS.forEach(([theme, where, pb, gd, thin], i) => {
    const gx = 30 + (i % 4) * (gW + 12), gy = y + Math.floor(i / 4) * (gH + 12);
    boxEls.push(['guard ' + (i + 1), H('rg', gx, gy, gW, gH, `<div class="th"><i></i>${theme}<u>${where}</u>${thin ? `<em>${thin}</em>` : ''}</div><div class="pb">${pb}</div><div class="gd">${gd}</div>`), gH]);
  });""",
"""  const gW = 425, gH = 172;
  RISKS.forEach(([theme, where, pb, gd, gt, thin], i) => {
    const gx = 30 + (i % 4) * (gW + 12), gy = y + Math.floor(i / 4) * (gH + 12);
    boxEls.push(['guard ' + (i + 1), H('rg', gx, gy, gW, gH, `<div class="th"><i></i>${theme}<u>${where}</u>${thin ? `<em>${thin}</em>` : ''}</div><div class="pb">${pb}</div><div class="gd">${gd}</div><div class="gt"><b>Still gets through when</b> ${gt}</div>`), gH]);
  });""")

# legend line of the layer
rep("""    (SLIPS ? '<span>slip on a card: what the step is given, where its output goes, what guards it</span>' : '') +""",
    """    (SLIPS ? '<span>slip on a card: what the step is given, where its output goes, what guards it</span>' : '') +
    (STRIPV ? '<span><i class="fnum" style="position:static;display:inline-block">7</i>the step’s number in the strip under the grid</span>' : '') +""")

# css
rep("""  .trackbg { background: var(--layer-t); border-radius: 9px; }""",
"""  .trackbg { background: var(--layer-t); border-radius: 9px; }
  .store.guardbox { background: var(--layer-t); }
  .rg .gt { margin-top: 5px; font-size: 13px; line-height: 1.38; color: #5c5c5c; text-wrap: pretty; }
  .rg .gt b { font-weight: 600; color: #474747; }

  /* strip arrangement */
  .fnum { position: absolute; right: 9px; top: 9px; min-width: 20px; height: 20px; box-sizing: border-box; padding: 0 5px; border-radius: 6px; background: var(--layer); color: #ffffff; font-size: 12px; font-weight: 700; line-height: 20px; text-align: center; font-style: normal; }
  .fnum.hollow { background: #ffffff; color: var(--layer); border: 1.6px dashed var(--layer); line-height: 17px; }
  .fnum.stacked { box-shadow: 3px 3px 0 0 #ffffff, 3px 3px 0 1.4px var(--layer); }
  .phase b { display: block; font-size: 12.5px; letter-spacing: 0.07em; font-weight: 700; white-space: nowrap; }
  .phase span { display: block; font-size: 12px; color: #474747; margin-top: 1px; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: clip; }
  .tracklabel b { display: block; font-size: 12.5px; letter-spacing: 0.08em; font-weight: 700; }
  .tracklabel span { display: block; font-size: 12px; color: var(--ink2); margin-top: 1px; line-height: 1.3; text-wrap: pretty; }
  .fhead { font-size: 12.5px; font-weight: 700; line-height: 1.25; color: var(--ink); overflow: hidden; text-wrap: balance; }
  .fhead i { display: inline-block; min-width: 18px; height: 18px; box-sizing: border-box; padding: 0 4px; margin-right: 5px; border-radius: 5px; background: var(--layer); color: #ffffff; font-size: 11.5px; font-weight: 700; line-height: 18px; text-align: center; font-style: normal; vertical-align: 1px; }
  .fhead i.hollow { background: #ffffff; color: var(--layer); border: 1.5px dashed var(--layer); line-height: 15px; }
  .frame { padding: 7px 8px 0 9px; font-size: 12px; line-height: 1.28; color: #262626; overflow: hidden; }
  .frame p { margin: 0 0 4px 0; text-wrap: pretty; }
  .frame s { color: #6a6a6a; text-decoration-color: var(--layer); text-decoration-thickness: 1.5px; }""")

open(dst, 'w', encoding='utf-8').write(s)
print('diagram: replacements applied', n)
