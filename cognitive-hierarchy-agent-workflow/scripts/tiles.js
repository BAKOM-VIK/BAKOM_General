// usage: node tiles.js <page.html#variant> <out_dir> [cols] [tile_height_css]
// Cuts #fig into overlapping detail tiles at double scale, plus one overview at single scale.
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');
(async () => {
  const [pageArg, outDir, colsArg, thArg] = process.argv.slice(2);
  const [file, hash] = pageArg.split('#');
  const cols = Number(colsArg || 2), th = Number(thArg || 760), overlap = 36;
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  for (const scale of [1, 2]) {
    const ctx = await browser.newContext({ viewport: { width: 1800, height: 1500 }, deviceScaleFactor: scale });
    const page = await ctx.newPage();
    await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(() => window.__layout, null, { timeout: 10000 });
    const h = await page.evaluate(() => document.getElementById('fig').offsetHeight);
    await page.setViewportSize({ width: 1800, height: Math.ceil(h) + 4 });
    if (scale === 1) {
      await page.locator('#fig').screenshot({ path: path.join(outDir, 'overview.png') });
    } else {
      const W = 1796, tw = Math.ceil((W + (cols - 1) * overlap) / cols);
      const rows = Math.ceil((h - overlap) / (th - overlap));
      let n = 0;
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
        const x = Math.min(c * (tw - overlap), W - tw), y = Math.min(r * (th - overlap), Math.max(0, h - th));
        n++;
        await page.screenshot({ path: path.join(outDir, `tile-${n}-row${r + 1}-col${c + 1}.png`), clip: { x, y, width: tw, height: Math.min(th, h) } });
      }
      console.log(`${hash}: figure ${W}x${h}; ${n} tiles of ${tw}x${th} css px at 2x, ${rows} rows x ${cols} cols -> ${outDir}`);
    }
    await ctx.close();
  }
  await browser.close();
})().catch((e) => { console.error(String(e).slice(0, 2000)); process.exit(1); });
