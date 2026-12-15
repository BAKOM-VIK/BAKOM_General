// Render a public web page to PDF, the same way "Print to PDF" in a browser would.
// usage: node render_pdf.js <url> <out.pdf> [extra-css-file]
const fs = require('fs');
const { chromium } = require('playwright');

(async () => {
  const [url, out, cssFile] = process.argv.slice(2);
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 1400 } });
  const page = await ctx.newPage();
  const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
  console.log('status:', resp && resp.status(), '| final url:', page.url());
  await page.waitForLoadState('networkidle', { timeout: 30000 }).catch(() => {});

  // Scroll through the page so lazy-loaded images are fetched before printing.
  await page.evaluate(async () => {
    for (let y = 0; y < document.body.scrollHeight; y += 600) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 120));
    }
    window.scrollTo(0, 0);
  });
  await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {});

  if (cssFile) await page.addStyleTag({ content: fs.readFileSync(cssFile, 'utf8') });

  console.log('title:', await page.title());
  await page.pdf({
    path: out,
    format: 'A4',
    printBackground: true,
    margin: { top: '15mm', bottom: '15mm', left: '12mm', right: '12mm' },
  });
  await browser.close();
})().catch((e) => {
  console.error(String(e).slice(0, 2000));
  process.exit(1);
});
