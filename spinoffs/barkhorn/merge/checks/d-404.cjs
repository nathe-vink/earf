const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(() => { addEventListener('unhandledrejection', e => console.log('UR at ' + location.pathname + ' ' + (e.reason && e.reason.name) + ': ' + (e.reason && e.reason.message) + ' cancelable=' + e.cancelable), true); });
  await inject(ctx); const p = await ctx.newPage();
  p.on('console', m => console.log('console', m.type(), m.text())); p.on('pageerror', e => console.log('PAGEERR', e.name, e.message));
  await p.goto('http://127.0.0.1:8821/tropos/ember', { waitUntil: 'load' }); await p.waitForTimeout(300);
  await p.evaluate(() => document.querySelector('nav.chips a[href="/tropos/dust"]').setAttribute('href', '/tropos/nope')); await p.click('nav.chips a[href="/tropos/nope"]'); await p.waitForTimeout(1200);
  await b.close(); })();
