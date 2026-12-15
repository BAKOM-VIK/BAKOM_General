// Measure a diagram page by fixed code: how much is on it, in which sizes and colours.
// usage: node measure_picture.js <label>=<page.html#variant> [more ...]
// Prints one block per page. Counts are of the rendered #fig element (HTML and inline SVG).
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1796, height: 1600 }, deviceScaleFactor: 1 });
  for (const arg of process.argv.slice(2)) {
    const [label, target] = arg.split('=');
    const [file, hash] = target.split('#');
    const page = await ctx.newPage();
    await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(500);
    const m = await page.evaluate(() => {
      const fig = document.getElementById('fig') || document.body;
      const words = s => (s.trim().match(/\S+/g) || []).length;
      // text runs: elements that hold text directly
      const runs = [];
      const walker = document.createTreeWalker(fig, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        const t = node.nodeValue.trim();
        if (!t) continue;
        const el = node.parentElement;
        const cs = getComputedStyle(el);
        if (cs.display === 'none' || cs.visibility === 'hidden') continue;
        const r = el.getBoundingClientRect();
        if (r.width === 0 || r.height === 0) continue;
        runs.push({ w: words(t), size: Math.round(parseFloat(cs.fontSize) * 10) / 10,
                    color: el.namespaceURI.includes('svg') ? cs.fill : cs.color, weight: cs.fontWeight });
      }
      const total = runs.reduce((a, r) => a + r.w, 0);
      const bySize = {};
      runs.forEach(r => { bySize[r.size] = (bySize[r.size] || 0) + r.w; });
      // text blocks: an HTML element or an SVG <text> whose own text is non-empty
      const blocks = new Set();
      const w2 = document.createTreeWalker(fig, NodeFilter.SHOW_TEXT);
      while ((node = w2.nextNode())) {
        if (!node.nodeValue.trim()) continue;
        let el = node.parentElement;
        const t = el.closest('text');
        blocks.add(t || el);
      }
      // shapes
      const shapes = {};
      fig.querySelectorAll('svg rect, svg path, svg line, svg circle, svg polygon, svg polyline, svg ellipse').forEach(s => {
        const cs = getComputedStyle(s);
        if (cs.display === 'none' || cs.visibility === 'hidden') return;
        shapes[s.tagName] = (shapes[s.tagName] || 0) + 1;
      });
      const htmlBoxes = [...fig.querySelectorAll('*')].filter(e => !e.namespaceURI.includes('svg')).filter(e => {
        const cs = getComputedStyle(e);
        const bg = cs.backgroundColor, bw = parseFloat(cs.borderTopWidth) + parseFloat(cs.borderLeftWidth);
        return (bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'rgb(255, 255, 255)') || bw > 0;
      }).length;
      const arrows = fig.querySelectorAll('svg [marker-end], svg [marker-start]').length;
      const dashed = [...fig.querySelectorAll('svg path, svg line, svg rect, svg circle')].filter(s => {
        const d = getComputedStyle(s).strokeDasharray; return d && d !== 'none';
      }).length;
      // colours
      const cols = new Map();
      const add = (c, kind) => {
        if (!c || c === 'none' || c.startsWith('url') || c === 'rgba(0, 0, 0, 0)' || c === 'transparent') return;
        const k = c.replace(/\s+/g, '');
        cols.set(k, (cols.get(k) || 0) + 1);
      };
      fig.querySelectorAll('*').forEach(e => {
        const cs = getComputedStyle(e);
        if (cs.display === 'none') return;
        if (e.namespaceURI.includes('svg')) { add(cs.fill); add(cs.stroke); }
        else { add(cs.backgroundColor); if (parseFloat(cs.borderTopWidth) > 0) add(cs.borderTopColor); if (e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim())) add(cs.color); }
      });
      const hues = new Set(); let greys = 0;
      for (const k of cols.keys()) {
        const mm = k.match(/rgba?\((\d+),(\d+),(\d+)/); if (!mm) continue;
        const [r, g, b] = mm.slice(1).map(Number); const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
        const sat = mx === 0 ? 0 : (mx - mn) / mx;
        if (sat < 0.18) { greys++; continue; }
        let h = 0; const d = mx - mn;
        if (mx === r) h = ((g - b) / d) % 6; else if (mx === g) h = (b - r) / d + 2; else h = (r - g) / d + 4;
        hues.add(Math.round(((h * 60 + 360) % 360) / 30));
      }
      return { w: fig.offsetWidth, h: fig.offsetHeight, total, runs: runs.length, blocks: blocks.size, bySize, shapes,
               htmlBoxes, arrows, dashed, colours: cols.size, hueFamilies: hues.size, greys };
    });
    const sizes = Object.keys(m.bySize).map(Number).sort((a, b) => a - b);
    const below = t => sizes.filter(s => s < t).reduce((a, s) => a + m.bySize[s], 0);
    const shapeTotal = Object.values(m.shapes).reduce((a, b) => a + b, 0);
    console.log(`== ${label}: ${m.w} x ${m.h} css px (${(m.w * m.h / 1e6).toFixed(2)} million px)`);
    console.log(`   words ${m.total} | text blocks ${m.blocks} | words per 100x100 px ${(m.total / (m.w * m.h / 1e4)).toFixed(2)}`);
    console.log(`   type sizes used ${sizes.length} (${sizes.join(', ')}) | smallest ${sizes[0]} px | words under 12 px: ${below(12)} (${Math.round(100 * below(12) / m.total)}%) | under 11 px: ${below(11)}`);
    console.log(`   drawn shapes ${shapeTotal} (${Object.entries(m.shapes).map(([k, v]) => k + ' ' + v).join(', ')}) | boxes in HTML ${m.htmlBoxes} | lines with arrowheads ${m.arrows} | dashed shapes ${m.dashed}`);
    console.log(`   distinct colours ${m.colours} (colour families ${m.hueFamilies}, greys ${m.greys})`);
    await page.close();
  }
  await browser.close();
})();
