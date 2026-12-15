// usage: node measure.js "<page.html#variant>" <css selector> [...]  -> prints offsetHeight/width and first 60 chars of each match
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [file, hash] = process.argv[2].split('#');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1900, height: 1200 } });
  await p.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
  await p.waitForTimeout(1200);
  for (const sel of process.argv.slice(3)) {
    const r = await p.evaluate(s => [...document.querySelectorAll(s)].map(e => [e.offsetWidth, e.offsetHeight, e.scrollWidth, e.textContent.slice(0, 60)]), sel);
    console.log(sel, JSON.stringify(r));
  }
  await b.close();
})();
