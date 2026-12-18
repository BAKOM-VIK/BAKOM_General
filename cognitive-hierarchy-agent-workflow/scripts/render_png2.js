// usage: node render_png2.js <page.html[#variant]> <out.png> [scale]
// Renders #fig from a local HTML page to PNG at the figure's own height and prints the page's layout self-check.
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [pageArg, out, scaleArg] = process.argv.slice(2);
  const [file, hash] = pageArg.split('#');
  const scale = Number(scaleArg || 2);
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1800, height: 1500 }, deviceScaleFactor: scale });
  const page = await ctx.newPage();
  const msgs = [];
  page.on('console', (m) => msgs.push(`[${m.type()}] ${m.text()}`));
  page.on('pageerror', (e) => msgs.push(`[pageerror] ${String(e)}`));
  await page.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => window.__layout, null, { timeout: 10000 });
  const layout = await page.evaluate(() => window.__layout);
  const h = await page.evaluate(() => document.getElementById('fig').offsetHeight);
  await page.setViewportSize({ width: 1800, height: Math.ceil(h) + 4 });
  const fig = page.locator('#fig');
  await fig.screenshot({ path: out });
  const box = await fig.boundingBox();
  console.log('figure:', box.width + 'x' + box.height, 'css px at scale', scale, '| variant', layout.variant || '-');
  console.log('spare px per card:', (layout.slack || []).join('  '));
  console.log('layout problems:', layout.problems.length ? '\n  ' + layout.problems.join('\n  ') : 'none');
  if (layout.notes && layout.notes.length) console.log('notes:\n  ' + layout.notes.join('\n  '));
  if (msgs.length) console.log('console:\n  ' + msgs.join('\n  '));
  await browser.close();
})().catch((e) => { console.error(String(e).slice(0, 2000)); process.exit(1); });
