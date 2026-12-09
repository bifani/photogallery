const { chromium, firefox, webkit } = require('playwright');
const engine = process.env.BROWSER || 'chromium';
const engines = { chromium, firefox, webkit };
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

(async () => {
  assert.ok(Object.hasOwn(engines, engine), 'Unsupported browser: ' + engine);
  const browser = await engines[engine].launch({ headless: true });
  const base = 'http://127.0.0.1:8765/photogallery/';
  let context;
  try {
    const page = await browser.newPage();
    context = page;
    const home = await page.goto(base);
    assert.ok(home && home.ok(), 'Homepage must load');
    assert.equal(await page.locator('script[src^="public/"]').count(), 0,
      'Homepage should not load gallery interaction scripts');
    assert.equal(await page.locator(
      'link[rel="stylesheet"][href^="public/lightgallery/"], ' +
      'link[rel="stylesheet"][href^="public/videojs/"]'
    ).count(), 0, 'Homepage should not load album-only stylesheets');
    assert.equal(await page.locator('#gallery-home-cover-preload').count(), 1,
      'Homepage should preload its first album cover');
    const files = fs.readdirSync('public_site').filter(name => name.endsWith('.html')).sort();
    assert.ok(files.includes('All-Around.html'), 'Expected reference album');
    let albums = 0;
    for (const file of files) {
      const response = await page.goto(base + encodeURIComponent(file));
      assert.ok(response && response.ok(), file);
      if (file === 'All-Around.html') {
        assert.equal(await page.locator('script[src="public/lightgallery/js/lightgallery.js"]').count(), 1,
          'Album pages must retain LightGallery');
      }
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
      if (await page.locator('li[data-src] a:has(img)').count() > 1) {
        const first = await image.getAttribute('src');
        await page.keyboard.press('ArrowRight');
        await page.waitForFunction(previous => {
          const img = document.querySelector('.lg-current img.lg-object');
          return img && img.getAttribute('src') !== previous && img.complete && img.naturalWidth > 0;
        }, first);
        // LightGallery ignores input while its slide transition is busy.
        // Wait for the transition window before testing the reverse direction.
        await page.waitForTimeout(1000);
        await page.keyboard.press('ArrowLeft');
        await page.waitForFunction(previous => {
          const img = document.querySelector('.lg-current img.lg-object');
          return img && img.getAttribute('src') === previous && img.complete && img.naturalWidth > 0;
        }, first);
      }
      // Test Escape independently of slide transitions and focus changes.
      await page.locator('.lg-close').click();
      await page.locator('.lg-outer').waitFor({ state: 'hidden' });
      // Use a fresh document to isolate Escape from the previous gallery instance.
      await page.reload();
      await thumbnail.click();
      await image.waitFor({ state: 'visible' });
      await page.waitForFunction(() => {
        const img = document.querySelector('.lg-current img.lg-object');
        return img && img.complete && img.naturalWidth > 0;
      });
      await page.locator('.lg-outer.lg-visible').waitFor({ state: 'visible' });
      await page.waitForFunction(() => document.hasFocus());
      await page.waitForTimeout(1000);
      // Legacy LightGallery listens for keyup on window and uses keyCode.
      await page.evaluate(() => {
        window.__escapeEvents = [];
        for (const type of ['keydown', 'keyup']) {
          window.addEventListener(type, event => {
            window.__escapeEvents.push({ type, key: event.key, keyCode: event.keyCode,
              target: event.target?.nodeName, focused: document.hasFocus() });
          }, true);
        }
      });
      await page.keyboard.press('Escape');
      try {
        await image.waitFor({ state: 'hidden' });
      } catch (error) {
        console.error('Escape diagnostics', JSON.stringify(await page.evaluate(() => ({
          events: window.__escapeEvents,
          activeElement: document.activeElement?.outerHTML.slice(0, 300),
          outerClass: document.querySelector('.lg-outer')?.className,
          windowKeyHandlers: window.jQuery?._data(window, 'events')?.keyup?.map(h => ({ namespace: h.namespace, handler: String(h.handler).slice(0, 1500) })),
          settings: window.jQuery ? Array.from(document.querySelectorAll('li[data-src]')).slice(0, 1).map(el => { const g = window.jQuery(el.parentElement).data('lightGallery'); return { escKey: g?.s?.escKey, closable: g?.s?.closable, lgBusy: g?.lgBusy, thumbOpen: document.querySelector('.lg-outer')?.classList.contains('lg-thumb-open') }; }) : [],
          bodyClass: document.body.className,
          gallery: window.jQuery ? Array.from(document.querySelectorAll('li[data-src]')).slice(0, 1).map(el => ({
            parentDataKeys: Object.keys(window.jQuery(el.parentElement).data() || {})
          })) : []
        }))));
        throw error;
      }
      albums++;
      console.log('Lightbox verified: ' + path.basename(file));
    }
    const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: engine !== 'firefox', hasTouch: true });
    context = mobile;
    for (const route of ['', 'All-Around.html']) {
      const response = await mobile.goto(base + route);
      assert.ok(response && response.ok(), 'Mobile: ' + route);
      assert.ok(await mobile.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), 'Mobile horizontal overflow: ' + route);
    }
    await mobile.locator('li[data-src] a:has(img)').first().tap();
    await mobile.waitForFunction(() => {
      const img = document.querySelector('.lg-current img.lg-object');
      return img && img.complete && img.naturalWidth > 0;
    });
    assert.equal(await mobile.locator('.lg-download:visible').count(), 0);
    await mobile.close();
    console.log('Mobile homepage and reference album verified');
    assert.ok(albums > 1, 'Expected multiple photo albums');
    console.log(engine + ': Verified ' + albums + ' photo pages across ' + files.length + ' HTML files');
  } catch (error) {
    fs.mkdirSync('browser_reports', { recursive: true });
    fs.writeFileSync('browser_reports/failure.txt', String(error.stack || error));
    if (context && !context.isClosed()) {
      await context.screenshot({ path: 'browser_reports/failure.png', timeout: 5000 }).catch(console.error);
    }
    throw error;
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
