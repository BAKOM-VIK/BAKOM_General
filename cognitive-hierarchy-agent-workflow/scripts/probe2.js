// Find the collapsed table-of-contents bar that shows up in the narrow (print-width) layout.
// usage: node probe2.js <url>
const { chromium } = require('playwright');

(async () => {
  const url = process.argv[2];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 700, height: 1000 } });
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});
  await page.emulateMedia({ media: 'print' });
  const info = await page.evaluate(() => {
    const short = (e) =>
      e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + '.' + (e.className || '').toString().slice(0, 70);
    const hits = [];
    for (const el of document.querySelectorAll('button, details, summary, select, [aria-expanded]')) {
      const r = el.getBoundingClientRect();
      if (r.height === 0) continue;
      if (!/What are agents/.test(el.innerText || '')) continue;
      const chain = [];
      for (let e = el; e && e !== document.body && chain.length < 6; e = e.parentElement) chain.push(short(e));
      hits.push({ top: Math.round(r.top + window.scrollY), h: Math.round(r.height), chain });
    }
    return hits;
  });
  console.log(JSON.stringify(info, null, 1));
  await browser.close();
})().catch((e) => {
  console.error(String(e).slice(0, 2000));
  process.exit(1);
});
