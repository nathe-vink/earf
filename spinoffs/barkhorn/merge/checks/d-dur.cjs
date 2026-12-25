// the inbound transition: does it run, and how long from ready to finished; and does a forwarded second press get its fade
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
    addEventListener('pagereveal', e => { const t = e.viewTransition; if (!t) return; let r0 = 0; const t0 = performance.now();
      t.ready.then(() => { r0 = performance.now(); console.log('VT ' + location.pathname + ' ready at +' + (r0 - t0).toFixed(0)); }, x => console.log('VT ' + location.pathname + ' ready rejected ' + x.name));
      t.finished.then(() => console.log('VT ' + location.pathname + ' finished ' + (r0 ? (performance.now() - r0).toFixed(0) + ' ms after ready' : 'without ready'))); }); });
  await inject(ctx); const p = await ctx.newPage(); p.on('console', m => { if (m.text().startsWith('VT')) console.log(m.text()); }); p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto('http://127.0.0.1:8821/tropos/ember', { waitUntil: 'load' }); await p.waitForTimeout(300);
  const at = async h => p.evaluate(h => { const r = document.querySelector(`nav.chips a[href="${h}"]`).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, h);
  let [x, y] = await at('/tropos/dust'); await p.mouse.click(x, y); await p.waitForTimeout(800);
  console.log('-- second press at about +60 ms'); [x, y] = await at('/tropos/acid'); await p.mouse.click(x, y);
  await p.waitForFunction(() => location.pathname === '/tropos/acid'); await p.waitForTimeout(60); [x, y] = await at('/tropos/ice'); await p.mouse.click(x, y); await p.waitForTimeout(1000);
  console.log('at', new URL(p.url()).pathname); await b.close(); })();
