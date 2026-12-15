// Usage: node dump_text.js <page.html> <out_dir> <variant> [...]
// Writes the visible text of each arrangement to <out_dir>/<variant>.txt (one element per line).
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [page_, outDir, ...variants] = process.argv.slice(2);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  for (const v of variants) {
    const page = await browser.newPage({ viewport: { width: 1900, height: 1200 } });
    await page.goto('file://' + path.resolve(page_) + '#' + v);
    await page.waitForFunction(() => window.__layout);
    const txt = await page.evaluate(() => {
      const fig = document.querySelector('#fig') || document.body;
      const out = [];
      const walk = el => {
        for (const c of el.children) {
          if (c.children.length === 0 || ['P', 'SPAN', 'DIV', 'B'].includes(c.tagName) && [...c.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) {
            const t = (c.innerText || c.textContent || '').replace(/\s+/g, ' ').trim();
            if (t) out.push((c.tagName === 'S' || c.closest('s') ? '[struck] ' : '') + t);
          } else walk(c);
        }
      };
      walk(fig);
      return out.join('\n');
    });
    fs.writeFileSync(path.join(outDir, v + '.txt'), txt);
    const lay = await page.evaluate(() => window.__layout);
    console.log(v, 'chars', txt.length, 'words', txt.split(/\s+/).length, 'problems', JSON.stringify(lay.problems));
    await page.close();
  }
  await browser.close();
})();
