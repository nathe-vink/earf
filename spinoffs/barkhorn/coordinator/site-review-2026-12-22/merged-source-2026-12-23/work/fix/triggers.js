// The opening's trigger on live and here, scenario by scenario (fresh context each, except "again": a second load in the tab)
const { chromium } = require('playwright');
const sites = { live: 'http://127.0.0.1:8822', new: 'http://127.0.0.1:8821' };   // (e80/merge) live: gate/tree4's site on 8822; new: this build's site/ on 8821
const S = [['home 1440x900', '/', {}], ['/index.html', '/index.html', {}], ['a hash (/#contact)', '/#contact', {}], ['701 px wide', '/', { viewport: { width: 701, height: 900 } }],
  ['700 px wide', '/', { viewport: { width: 700, height: 900 } }], ['501 px tall', '/', { viewport: { width: 1440, height: 501 } }], ['500 px tall', '/', { viewport: { width: 1440, height: 500 } }],
  ['dark mode', '/', { colorScheme: 'dark' }], ['reduced motion', '/', { reducedMotion: 'reduce' }], ['390 px phone', '/', { viewport: { width: 390, height: 844 }, isMobile: true }]];
(async () => {
  const b = await chromium.launch(); const rows = [];
  const probe = async (page, path) => { await page.goto(path, { waitUntil: 'domcontentloaded' });
    return page.evaluate(() => ({ intro: document.documentElement.classList.contains('intro'), night: document.documentElement.classList.contains('night'),
      theme: (document.querySelector('meta[name="theme-color"]') || {}).content || null })); };
  for (const [label, path, o] of S) {
    const row = { label };
    for (const [k, base] of Object.entries(sites)) {
      const ctx = await b.newContext(Object.assign({ viewport: { width: 1440, height: 900 } }, o)); const page = await ctx.newPage();
      const r = await probe(page, base + path); row[k] = (r.intro ? 'opening' : 'none') + (r.night ? ' (night ground)' : '') + (r.theme && r.intro ? ' theme ' + r.theme : '');
      if (label === 'home 1440x900') { await page.waitForTimeout(3500); const r2 = await probe(page, base + '/'); row[k + '_again'] = r2.intro ? 'opening' : 'none'; }
      await ctx.close();
    }
    rows.push(row); console.log(JSON.stringify(row));
  }
  await b.close();
})();
