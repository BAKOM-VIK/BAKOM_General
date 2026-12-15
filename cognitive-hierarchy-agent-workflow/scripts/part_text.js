// Print the full text of the parts of a diagram page whose class matches.
// usage: node part_text.js <page.html#variant> <class> [class ...]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [target, ...classes] = process.argv.slice(2);
  const [file, hash] = target.split('#');
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 1796, height: 1600 } })).newPage();
  await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  for (const c of classes) {
    const texts = await page.evaluate(c => [...document.querySelectorAll('#fig .' + c)].map(e => e.innerText.replace(/\s+/g, ' ').trim()), c);
    texts.forEach((t, i) => console.log(`[${c} ${i + 1}] ${t}`));
  }
  await browser.close();
})();
