const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext();
  await ctx.addInitScript('window.__SLOW = 4;');
  await ctx.addInitScript({ path: path.join(__dirname, 'slowmo.js') });
  await ctx.addInitScript({ path: path.join(__dirname, 'sampler.js') });
  const p = await ctx.newPage();
  await p.goto('http://127.0.0.1:8791/tropos-ember.html');
  await p.waitForTimeout(1000);
  const r = await p.evaluate(() => new Promise(res => requestAnimationFrame(ts => res({ ts, now: performance.now(), info: window.__slowInfo, raf: String(window.requestAnimationFrame).slice(0, 80), pn: String(performance.now).slice(0, 60), st: String(window.setTimeout).slice(0, 60), cnt: window.__rec.s.length, last: window.__rec.s.slice(-1)[0].ts }))));
  console.log(JSON.stringify(r));
  await b.close();
})();
