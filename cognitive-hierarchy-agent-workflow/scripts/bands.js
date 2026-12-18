// usage: node bands.js <page.html#variant> <out_dir> [band_height_css] [overlap_css] [scale]
// Cuts #fig into full-width bands that overlap generously, so that no card, strip or block is split
// between two images, plus one overview at single scale. Nothing is cut left to right.
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');
(async () => {
  const [pageArg, outDir, bhArg, ovArg, scArg] = process.argv.slice(2);
  const [file, hash] = pageArg.split('#');
  const bh = Number(bhArg || 1000), overlap = Number(ovArg || 400), scale = Number(scArg || 1.45);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  for (const sc of [1, scale]) {
    const ctx = await browser.newContext({ viewport: { width: 1800, height: 1500 }, deviceScaleFactor: sc });
    const page = await ctx.newPage();
    await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(() => window.__layout, null, { timeout: 10000 });
    const box = await page.evaluate(() => { const r = document.getElementById('fig').getBoundingClientRect(); return { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height }; });
    await page.setViewportSize({ width: 1800, height: Math.ceil(box.y + box.h) + 4 });
    if (sc === 1) {
      await page.locator('#fig').screenshot({ path: path.join(outDir, 'overview.png') });
    } else {
      const n = Math.max(1, Math.ceil((box.h - overlap) / (bh - overlap)));
      for (let r = 0; r < n; r++) {
        const y = Math.min(r * (bh - overlap), Math.max(0, box.h - bh));
        await page.screenshot({ path: path.join(outDir, `band-${r + 1}-of-${n}.png`), clip: { x: box.x, y: box.y + y, width: box.w, height: Math.min(bh, box.h) } });
      }
      console.log(`${hash}: figure ${box.w}x${box.h}; ${n} bands of ${box.w}x${bh} css px at ${scale}x, overlap ${overlap} -> ${outDir}`);
    }
    await ctx.close();
  }
  await browser.close();
})().catch((e) => { console.error(String(e).slice(0, 2000)); process.exit(1); });
