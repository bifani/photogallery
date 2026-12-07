const { chromium } = require('playwright');
const fs = require('node:fs');
const assert = require('node:assert/strict');

(async () => {
  const results = [];
  const browser = await chromium.launch();
  try {
    const pages = fs.readdirSync('public_site').filter(p => p.endsWith('.html')).sort();
    assert(pages.includes('index.html'));
    for (const width of [375, 1440]) {
      const page = await browser.newPage({ viewport: { width, height: 900 } });
      for (const name of pages) {
        const response = await page.goto('http://127.0.0.1:8767/photogallery/' + encodeURIComponent(name));
        assert(response && response.ok(), name);
        await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
        const audit = await page.evaluate(() => axe.run());
        results.push({ page: name, width, violations: audit.violations, incomplete: audit.incomplete });
      }
      await page.close();
    }
  } finally {
    await browser.close();
    fs.writeFileSync('accessibility-report.json', JSON.stringify(results, null, 2));
  }
  console.log('Accessibility baseline: ' + results.length + ' scenarios; findings advisory');
})().catch(error => { console.error(error); process.exitCode = 1; });
