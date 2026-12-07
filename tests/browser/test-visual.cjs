const { chromium } = require('playwright');
const fs = require('node:fs');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');

(async () => {
  const browser = await chromium.launch();
  const manifest = {};
  fs.mkdirSync('visual-reports', { recursive: true });
  try {
    const pages = fs.readdirSync('public_site').filter(p => p.endsWith('.html')).sort();
    assert(pages.includes('index.html'));
    for (const width of [375, 1440]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      for (const name of pages) {
        const response = await page.goto('http://127.0.0.1:8767/photogallery/' + encodeURIComponent(name));
        assert(response && response.ok(), name);
        await page.evaluate(() => document.fonts.ready);
        const file = name + '-' + width + '.png';
        const bytes = await page.screenshot({ path: 'visual-reports/' + file, animations: 'disabled', caret: 'hide' });
        const second = await page.screenshot({ animations: 'disabled', caret: 'hide' });
        assert(bytes.equals(second), 'Unstable screenshot: ' + file);
        manifest[file] = crypto.createHash('sha256').update(bytes).digest('hex');
      }
      await page.close();
    }
    assert.equal(Object.keys(manifest).length, pages.length * 2);
    fs.writeFileSync('visual-reports/manifest.json', JSON.stringify(manifest, null, 2));
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
