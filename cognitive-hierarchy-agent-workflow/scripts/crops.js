// usage: node crops.js <page.html> <out_dir>   -- close-up crops at 2x for checking detail
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [page_, outDir] = process.argv.slice(2);
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1800, height: 1520 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  await page.goto('file://' + path.resolve(page_));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => window.__layout);
  const regions = {
    band: { x: 0, y: 0, width: 1796, height: 410 },
    gridLeft: { x: 0, y: 400, width: 1010, height: 470 },
    gridRight: { x: 980, y: 400, width: 816, height: 470 },
    lowerLeft: { x: 0, y: 860, width: 1010, height: 646 },
    lowerRight: { x: 980, y: 860, width: 816, height: 646 },
  };
  for (const [name, clip] of Object.entries(regions)) {
    await page.screenshot({ path: path.join(outDir, `crop-${name}.png`), clip });
  }
  await browser.close();
  console.log('crops written:', Object.keys(regions).join(', '));
})().catch((e) => { console.error(String(e).slice(0, 2000)); process.exit(1); });
