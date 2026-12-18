// List the page-chrome elements (site header, nav, footer) so they can be hidden before printing.
// usage: node probe.js <url>
const { chromium } = require('playwright');

(async () => {
  const url = process.argv[2];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 1400 } });
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});
  const info = await page.evaluate(() => {
    const h1 = document.querySelector('h1');
    const short = (e) =>
      e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + '.' + (e.className || '').toString().slice(0, 60);
    const out = [];
    const sel = 'header, footer, nav, aside, [role="banner"], [role="contentinfo"], [role="dialog"]';
    for (const el of document.querySelectorAll(sel)) {
      const r = el.getBoundingClientRect();
      out.push({
        el: short(el),
        parent: el.parentElement ? short(el.parentElement) : '',
        top: Math.round(r.top + window.scrollY),
        h: Math.round(r.height),
        hasH1: h1 ? el.contains(h1) : false,
        pos: getComputedStyle(el).position,
        text: el.innerText.trim().slice(0, 50).replace(/\s+/g, ' '),
      });
    }
    const chain = [];
    for (let e = h1; e && e !== document.body; e = e.parentElement) chain.push(short(e));
    const main = document.querySelector('main');
    const mainKids = main
      ? [...main.children].map((c) => {
          const r = c.getBoundingClientRect();
          return short(c) + ' top=' + Math.round(r.top + window.scrollY) + ' h=' + Math.round(r.height) +
            ' | ' + c.innerText.trim().slice(0, 40).replace(/\s+/g, ' ');
        })
      : [];
    return { out, h1chain: chain, mainKids, docH: document.body.scrollHeight };
  });
  console.log(JSON.stringify(info, null, 1));
  await browser.close();
})().catch((e) => {
  console.error(String(e).slice(0, 2000));
  process.exit(1);
});
