// usage: node page_errors.js "<page.html#variant>"  -> prints console errors and page errors
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const arg = process.argv[2];
  const [file, hash] = arg.split('#');
  const url = 'file://' + path.resolve(file) + (hash ? '#' + hash : '');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1900, height: 1200 } });
  p.on('pageerror', e => console.log('PAGEERROR:', e.message, '\n', (e.stack || '').split('\n').slice(0, 4).join('\n')));
  p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE:', m.text()); });
  await p.goto(url);
  await p.waitForTimeout(1500);
  console.log('done');
  await b.close();
})();
