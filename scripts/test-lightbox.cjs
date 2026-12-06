const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    await page.goto('http://127.0.0.1:8765/photogallery/All-Around.html');
    const thumbnail = page.locator('li[data-src] a:has(img)').first();
    await thumbnail.waitFor({ state: 'visible' });
    await thumbnail.click();
    const image = page.locator('.lg-current img.lg-object').first();
    await image.waitFor({ state: 'visible' });
    await page.waitForFunction(() => {
      const img = document.querySelector('.lg-current img.lg-object');
      return img && img.complete && img.naturalWidth > 0;
    });
    assert.equal(await page.locator('.lg-download:visible').count(), 0);
    await page.keyboard.press('Escape');
    await image.waitFor({ state: 'hidden' });
    console.log('Lightbox opens, loads the photo, hides download and closes with Escape');
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
