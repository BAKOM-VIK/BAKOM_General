// Arrangement and size of a diagram page, by fixed code: same page, same numbers.
// usage: node arrangement.js <test-plan.json> <label>=<page.html[#variant]> [more ...] [--json <out.json>]
// For each page: words on the picture and in the method layer (text under [data-m]); crossings of two
// different arrowed lines; statements from the plan's fixed list that sit in two or more text blocks;
// the places a reader must visit for one step's method answers; and S2 and S3 as the plan defines them.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const args = process.argv.slice(2);
  const plan = JSON.parse(fs.readFileSync(args[0], 'utf8'));
  let jsonOut = null; const pages = [];
  for (let i = 1; i < args.length; i++) { if (args[i] === '--json') { jsonOut = args[++i]; } else if (args[i] !== '--show') pages.push(args[i]); }
  const facts = [];
  for (const [group, list] of Object.entries(plan.arrangement.fact_patterns)) for (const p of list) facts.push({ group, p });
  const steps = {
    2: { name: 'search plan', parts: ['every question has a task', 'when to stop', 'one task (first|before)'] },
    7: { name: 'options plan', parts: ['spread on purpose', 'no refining', 'screened'] },
    8: { name: 'test plan', parts: ['fixed before results', 'known case', 'compared with the plan'] },
    10: { name: 'scoring plan', parts: ['versioned', 'no names', 'alone first'] }
  };
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1796, height: 1600 }, deviceScaleFactor: 1 });
  const out = {};
  for (const arg of pages) {
    const [label, target] = arg.split('=');
    const [file, hash] = target.split('#');
    const page = await ctx.newPage();
    await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
    await page.waitForFunction(() => window.__layout, null, { timeout: 30000 });
    const m = await page.evaluate(({ facts, steps }) => {
      const fig = document.getElementById('fig');
      const visible = el => { for (let e = el; e && e !== document.body; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return false; } return true; };
      // words
      let total = 0, layer = 0;
      const w = document.createTreeWalker(fig, NodeFilter.SHOW_TEXT);
      for (let n = w.nextNode(); n; n = w.nextNode()) {
        const t = n.nodeValue.trim(); if (!t || !visible(n.parentElement)) continue;
        const k = (t.match(/\S+/g) || []).length; total += k;
        if (n.parentElement.closest('[data-m]')) layer += k;
      }
      // text blocks
      const all = [...fig.querySelectorAll('.abs, td, th, svg text')].filter(e => (e.textContent || '').trim() && visible(e));
      const leaf = all.filter(e => !all.some(o => o !== e && e.contains(o)));
      const blocks = leaf.map((e, i) => {
        const r = e.getBoundingClientRect(), holder = e.closest('[data-place]');
        // the words of a block, each text node apart, so that two lines of a card never run together
        const parts = []; const tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
        for (let n = tw.nextNode(); n; n = tw.nextNode()) { const t = n.nodeValue.trim(); if (t && visible(n.parentElement)) parts.push(t); }
        return { i, text: parts.join(' ').replace(/\s+/g, ' ').trim().toLowerCase().replace(/\u2019/g, "'"), legend: !!e.closest('.legend'),
          place: holder ? holder.dataset.place : 'block' + i, cx: r.left + r.width / 2, cy: r.top + r.height / 2 };
      });
      // statements shown in two or more blocks
      const dup = [];
      for (const f of facts) {
        const re = new RegExp(f.p);
        const hit = blocks.filter(b => re.test(b.text));
        if (hit.length >= 2) dup.push({ group: f.group, p: f.p, n: hit.length, noLegend: hit.filter(b => !b.legend).length, where: hit.map(b => (b.legend ? '[legend] ' : '') + (b.text.match(new RegExp('.{0,40}(' + f.p + ').{0,30}')) || [b.text.slice(0, 80)])[0]) });
      }
      // crossings of arrowed lines
      const paths = [...fig.querySelectorAll('svg path[marker-end]')].map(p => {
        const d = p.getAttribute('d'), segs = []; let x = 0, y = 0, bad = false;
        const re = /([MLHVZmlhvzCcQqSsTtAa])([^MLHVZmlhvzCcQqSsTtAa]*)/g; let mm;
        while ((mm = re.exec(d))) {
          const c = mm[1], nums = (mm[2].match(/-?\d*\.?\d+(?:e-?\d+)?/g) || []).map(Number);
          if (c === 'M') { x = nums[0]; y = nums[1]; for (let k = 2; k + 1 < nums.length; k += 2) { segs.push([x, y, nums[k], nums[k + 1]]); x = nums[k]; y = nums[k + 1]; } }
          else if (c === 'L') { for (let k = 0; k + 1 < nums.length; k += 2) { segs.push([x, y, nums[k], nums[k + 1]]); x = nums[k]; y = nums[k + 1]; } }
          else if (c === 'H') { for (const v of nums) { segs.push([x, y, v, y]); x = v; } }
          else if (c === 'V') { for (const v of nums) { segs.push([x, y, x, v]); y = v; } }
          else if (c !== 'Z' && c !== 'z') bad = true;
        }
        return { segs, bad };
      });
      const cross = (a, b) => {
        const [x1, y1, x2, y2] = a, [x3, y3, x4, y4] = b;
        const den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4); if (Math.abs(den) < 1e-9) return false;
        const t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den, u = ((x1 - x3) * (y1 - y2) - (y1 - y3) * (x1 - x2)) / den;
        const eps = 1e-3; return t > eps && t < 1 - eps && u > eps && u < 1 - eps;
      };
      let crossings = 0;
      for (let i = 0; i < paths.length; i++) for (let j = i + 1; j < paths.length; j++) for (const a of paths[i].segs) for (const b of paths[j].segs) if (cross(a, b)) crossings++;
      const unparsed = paths.filter(p => p.bad).length;
      // places for a step's method answers
      const placesFor = (st, withRule) => {
        const items = [new RegExp(st.name), ...st.parts.map(p => new RegExp(p)), /fan.?out|\bgate\b/];
        if (withRule) items.push(/^(?=.*\bcode\b)(?=.*check)/, /\btrace\b/);
        const starts = blocks.filter(b => items[0].test(b.text));
        if (!starts.length) return null;
        let best = null;
        for (const s0 of starts) {
          const need = new Set([s0.place]); let ok = true;
          for (const re of items.slice(1)) {
            const hit = blocks.filter(b => re.test(b.text));
            if (!hit.length) { ok = false; break; }
            if (hit.some(b => need.has(b.place))) continue;
            hit.sort((a, b) => Math.hypot(a.cx - s0.cx, a.cy - s0.cy) - Math.hypot(b.cx - s0.cx, b.cy - s0.cy));
            need.add(hit[0].place);
          }
          if (ok && (!best || need.size < best.length)) best = [...need];
        }
        return best;
      };
      const places = {}, placesNoRule = {};
      for (const [n, st] of Object.entries(steps)) { places[n] = placesFor(st, true); placesNoRule[n] = placesFor(st, false); }
      return { w: fig.offsetWidth, h: fig.offsetHeight, total, layer, nblocks: blocks.length, dup, crossings, npaths: paths.length, unparsed, places, placesNoRule };
    }, { facts, steps });
    const pl = Object.values(m.places).filter(Boolean), plB = Object.values(m.placesNoRule).filter(Boolean);
    const hasLayer = pl.length > 0;
    const maxPlaces = hasLayer ? Math.max(...pl.map(a => a.length)) : null;
    const maxPlacesB = plB.length ? Math.max(...plB.map(a => a.length)) : null;
    const s2 = Math.max(0, Math.min(10, 10 * (1960 - m.total) / (1960 - 601)));
    const dupN = m.dup.length, dupRepeats = m.dup.reduce((a, d) => a + d.n - 1, 0), dupNoLegend = m.dup.filter(d => d.noLegend >= 2).length;
    const s3 = (d, p) => 10 - Math.min(4, m.crossings) - Math.min(3, d) - (p == null ? 0 : Math.min(3, 1.5 * (p - 1)));
    const r = { size: [m.w, m.h], words: m.total, layer_words: m.layer, blocks: m.nblocks, arrowed_lines: m.npaths, lines_not_parsed: m.unparsed, crossings: m.crossings,
      statements_twice: dupN, repeats_in_all: dupRepeats, statements_twice_without_legend: dupNoLegend, which: m.dup.map(d => `${d.p} x${d.n}`),
      places_per_step: Object.fromEntries(Object.entries(m.places).map(([k, v]) => [k, v])), max_places: maxPlaces, max_places_rule_not_counted: maxPlacesB,
      S2: +s2.toFixed(2), S3: +s3(dupN, maxPlaces).toFixed(2), S3_every_repeat_counted: +s3(dupRepeats, maxPlaces).toFixed(2), S3_rule_not_a_place: +s3(dupN, maxPlacesB).toFixed(2), S3_without_legend: +s3(dupNoLegend, maxPlaces).toFixed(2) };
    out[label] = r;
    console.log(`== ${label}: ${m.w} x ${m.h} px | words ${m.total} | method layer ${m.layer} | text blocks ${m.nblocks}`);
    console.log(`   arrowed lines ${m.npaths}${m.unparsed ? ' (NOT PARSED: ' + m.unparsed + ')' : ''} | crossings ${m.crossings}`);
    console.log(`   statements in two or more blocks: ${dupN} (repeats in all ${dupRepeats}; without legend blocks ${dupNoLegend})${dupN ? ': ' + r.which.join('; ') : ''}`);
    console.log(`   places for a step's method answers: ${hasLayer ? Object.entries(m.places).map(([k, v]) => `step ${k}: ${v ? v.length + ' (' + v.join(', ') + ')' : 'not found'}`).join(' | ') : 'no method layer'}`);
    console.log(`   S2 ${r.S2} | S3 ${r.S3} (every repeat counted ${r.S3_every_repeat_counted}; shared rule not a place ${r.S3_rule_not_a_place}; legend left out ${r.S3_without_legend})`);
    if (process.argv.includes('--show')) for (const d of m.dup) { console.log(`   -- ${d.p}`); for (const w of d.where) console.log(`        | ${w}`); }
    await page.close();
  }
  await browser.close();
  if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify(out, null, 1));
})();
