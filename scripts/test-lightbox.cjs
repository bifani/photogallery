const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

(async () => {
  const browser = await chromium.launch({ headless: true });
  const base = 'http://127.0.0.1:8765/photogallery/';
  try {
    const page = await browser.newPage();
    const home = await page.goto(base);
    assert.ok(home && home.ok(), 'Homepage must load');
    const files = fs.readdirSync('public_site').filter(name => name.endsWith('.html')).sort();
    assert.ok(files.includes('All-Around.html'), 'Expected reference album');
    let albums = 0;
    for (const file of files) {
      const response = await page.goto(base + encodeURIComponent(file));
      assert.ok(response && response.ok(), file);
      const thumbnail = page.locator('li[data-src] a:has(img)').first();
      if (!(await thumbnail.count())) {
        console.log('Non-photo page: ' + file);
        continue;
      }
      await thumbnail.waitFor({ state: 'visible' });
      await thumbnail.click();
      const image = page.locator('.lg-current img.lg-object').first();
      await image.waitFor({ state: 'visible' });
      await page.waitForFunction(() => {
        const img = document.querySelector('.lg-current img.lg-object');
        return img && img.complete && img.naturalWidth > 0;
      });
      assert.equal(await page.locator('.lg-download:visible').count(), 0, file);
      await page.keyboard.press('Escape');
      await image.waitFor({ state: 'hidden' });
      albums++;
      console.log('Lightbox verified: ' + path.basename(file));
    }
    assert.ok(albums > 1, 'Expected multiple photo albums');
    console.log('Verified ' + albums + ' photo pages across ' + files.length + ' HTML files');
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
