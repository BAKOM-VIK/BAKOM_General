// Words and height of each top-level part of a diagram page.
// usage: node regions.js <page.html#variant> [depth=1]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [target, depth = '1'] = process.argv.slice(2);
  const [file, hash] = target.split('#');
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 1796, height: 1600 } })).newPage();
  await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);
  const rows = await page.evaluate((depth) => {
    const fig = document.getElementById('fig');
    const words = s => (s.trim().match(/\S+/g) || []).length;
    const out = [];
    const visit = (el, d, prefix) => {
      [...el.children].forEach((c, i) => {
        const cs = getComputedStyle(c); if (cs.display === 'none') return;
        const r = c.getBoundingClientRect(); if (r.height < 2) return;
        const text = c.tagName.toLowerCase() === 'svg' ? [...c.querySelectorAll('text')].map(t => t.textContent).join(' ') : c.innerText || c.textContent || '';
        out.push({ d, name: prefix + c.tagName.toLowerCase() + (c.id ? '#' + c.id : '') + (c.className && typeof c.className === 'string' ? '.' + c.className.trim().split(/\s+/).join('.') : ''),
                   top: Math.round(r.top + scrollY), h: Math.round(r.height), words: words(text), first: text.trim().replace(/\s+/g, ' ').slice(0, 60) });
        if (d < depth && c.tagName.toLowerCase() !== 'svg') visit(c, d + 1, prefix + '  ');
      });
    };
    visit(fig, 1, '');
    return out;
  }, parseInt(depth, 10));
  rows.forEach(r => console.log(`${String(r.top).padStart(5)} ${String(r.h).padStart(5)}px ${String(r.words).padStart(5)}w  ${r.name.padEnd(34).slice(0, 34)} ${r.first}`));
  await browser.close();
})();
