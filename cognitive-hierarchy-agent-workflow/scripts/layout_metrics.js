// Measure each arrangement of the layer. Fixed code: same page, same numbers.
// usage: node layout_metrics.js <page.html> <loop1.html> <variant> [variant ...]
// For each variant: figure size, growth of the grid against loop 1, words the layer adds inside
// and under the grid, and how far the eye travels from a step card to the three things the
// pointing test asks for (its window, how its phase handles chance, how its output travels).
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [page1, loop1, ...variants] = process.argv.slice(2);
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1796, height: 1600 }, deviceScaleFactor: 1 });
  const words = s => (s.trim().match(/\S+/g) || []).length;

  // loop 1 baseline
  const p0 = await ctx.newPage();
  await p0.goto('file://' + path.resolve(loop1));
  await p0.evaluate(() => document.fonts.ready);
  await p0.waitForTimeout(300);
  const base = await p0.evaluate(() => {
    const fig = document.getElementById('fig');
    const cards = [...fig.querySelectorAll('.card')].map(c => c.getBoundingClientRect());
    return { h: fig.offsetHeight, cardH: Math.round(cards[0].height),
             gridH: Math.round(Math.max(...cards.map(r => r.bottom)) - Math.min(...cards.map(r => r.top))),
             text: fig.innerText };
  });
  await p0.close();
  console.log(`loop 1 baseline: figure 1796x${base.h}, card ${base.cardH}px, grid ${base.gridH}px, ${words(base.text)} words`);
  console.log('');
  const rows = [];
  for (const v of variants) {
    const p = await ctx.newPage();
    await p.goto('file://' + path.resolve(page1) + '#' + v);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForFunction(() => window.__layout);
    const m = await p.evaluate(() => {
      const L = window.__layout, fig = document.getElementById('fig');
      const words = s => (s.trim().match(/\S+/g) || []).length;
      const centre = el => { const r = el.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
      const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
      const cards = [...fig.querySelectorAll('.card')];
      const layerEls = [...fig.querySelectorAll('.win, .ln, .readl, .track, .store, .rg, .layerline, .rgnote, .rgtitle, .blocklabel, .frame, .phase, .tracklabel, .fhead, .card .fnum')];
      let inGrid = 0, under = 0, above = 0;
      layerEls.forEach(el => {
        const top = el.getBoundingClientRect().top, w = words(el.innerText);
        if (top < L.gridTop - 60) above += w; else if (top < L.gridBottom) inGrid += w; else under += w;
      });
      const cardWords = cards.map(c => words(c.innerText));
      const d = { window: [], chance: [], travel: [] };
      const how = { window: {}, chance: {}, travel: {} };
      const reach = (c, n) => { const a = c.getBoundingClientRect(), b = n.getBoundingClientRect();
        const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ox > 0 && oy > 0) return 'in the card';
        if (c.querySelector('.fnum')) return 'by number';   // the strip: a numbered badge on the card points to a numbered frame
        const bx = b.left + b.width / 2, by = b.top + b.height / 2;
        if (bx > a.left && bx < a.right && b.width <= 1.5 * a.width) return 'same column';
        if (by > a.top && by < a.bottom && b.height <= 1.5 * a.height) return 'same row';
        return 'elsewhere'; };
      const note = (k, v) => { how[k][v] = (how[k][v] || 0) + 1; };
      const inCard = { window: 0, chance: 0, travel: 0 };
      cards.forEach(c => {
        const cc = centre(c), id = c.dataset.card, col = c.dataset.col, row = c.dataset.row;
        const own = c.querySelector('.win');
        const isSlip = own && own.classList.contains('slip');
        // window
        let w = own || fig.querySelector(`[data-wincard="${id}"]`);
        if (w) { if (own) { d.window.push(0); inCard.window++; note('window', 'in the card'); } else { d.window.push(dist(cc, centre(w))); note('window', reach(c, w)); } }
        // chance
        if (isSlip) { d.chance.push(0); inCard.chance++; note('chance', 'in the card'); }
        else { const n = fig.querySelector(`[data-chancecol="${col}"]`); if (n) { d.chance.push(dist(cc, centre(n))); note('chance', reach(c, n)); } }
        // travel
        if (isSlip) { d.travel.push(0); inCard.travel++; note('travel', 'in the card'); }
        else { const n = fig.querySelector(`[data-travelcard="${id}"]`) || fig.querySelector(`[data-travelrow="${row}"]`) || fig.querySelector('[data-travelall]'); if (n) { d.travel.push(dist(cc, centre(n))); note('travel', reach(c, n)); } }
      });
      const mean = a => a.length ? Math.round(a.reduce((x, y) => x + y, 0) / a.length) : null;
      const max = a => a.length ? Math.round(Math.max(...a)) : null;
      return { variant: L.variant, figH: L.figHeight, rowH: L.rowH, gridH: L.gridBottom - L.gridTop, problems: L.problems.length,
               total: words(fig.innerText), above, inGrid, under,
               cardWordsMean: Math.round(cardWords.reduce((x, y) => x + y, 0) / cardWords.length), cardWordsMax: Math.max(...cardWords),
               dWindow: [mean(d.window), max(d.window)], dChance: [mean(d.chance), max(d.chance)], dTravel: [mean(d.travel), max(d.travel)],
               n: [d.window.length, d.chance.length, d.travel.length], how };
    });
    rows.push(m);
    await p.close();
  }
  const pad = (s, n) => String(s).padStart(n);
  console.log('variant   figure_h  vs_loop1   card_h  grid_h  grid_growth  words_total  layer_words: above_grid  in_grid  under_grid   words/card mean,max');
  rows.forEach(m => console.log(`${m.variant.padEnd(8)}${pad(m.figH, 9)}${pad('+' + Math.round(100 * (m.figH / base.h - 1)) + '%', 10)}${pad(m.rowH, 9)}${pad(m.gridH, 8)}${pad('+' + Math.round(100 * (m.gridH / base.gridH - 1)) + '%', 13)}${pad(m.total, 13)}${pad(m.above, 25)}${pad(m.inGrid, 9)}${pad(m.under, 12)}${pad(m.cardWordsMean + ', ' + m.cardWordsMax, 23)}`));
  console.log('');
  console.log('distance in px (at 1796 px figure width) from the centre of a step card to where the layer says ... (mean over 13 cards, largest); 0 = inside the card');
  console.log('variant   its window      how its phase handles chance      how its output travels');
  rows.forEach(m => console.log(`${m.variant.padEnd(8)}${pad(m.dWindow.join(', '), 12)}${pad(m.dChance.join(', '), 26)}${pad(m.dTravel.join(', '), 28)}     (cards measured: ${m.n.join('/')})   layout problems: ${m.problems}`));
  console.log('');
  console.log('how each of the three is reached from its card (number of cards): in the card / same column / same row / by number / elsewhere');
  const fmt = h => ['in the card', 'same column', 'same row', 'by number', 'elsewhere'].map(k => h[k] || 0).join(' / ');
  rows.forEach(m => console.log(`${m.variant.padEnd(8)} window ${fmt(m.how.window)}    chance ${fmt(m.how.chance)}    travel ${fmt(m.how.travel)}`));
  await browser.close();
})();
