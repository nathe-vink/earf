const { chromium } = require('playwright'); const B = process.argv[2] || 'http://127.0.0.1:8821';
(async () => { const b = await chromium.launch({ ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const c = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await c.newPage(); await p.goto(B + '/tropos/ember', { waitUntil: 'load' }); await p.click('.chips a[href="/tropos/dust"]'); await p.waitForLoadState('load'); await p.waitForTimeout(600);
  await p.goBack(); await p.waitForTimeout(800);
  console.log(JSON.stringify(await p.evaluate(() => { const n = performance.getEntriesByType('navigation')[0]; return { type: n.type, nrr: n.notRestoredReasons }; })));
  await b.close(); })();
