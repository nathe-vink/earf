// K1b: a real pinch during the hold releases it (phone, cold slow line so the hold lasts): CDP synthesizePinchGesture
// at reveal + 150 ms; html's overflow-anchor and style read before and after, with visualViewport.scale
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const PORT = process.env.PORT || 8883;
(async () => { const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=2'] })); let ok = 0, n = 0;
  for (const [pc, from, to] of [['core', 'ice', 'smoke'], ['hemisphere', 'ember', 'dust'], ['core', 'ice', 'smoke']]) {
    const ctx = await b.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', () => { window.__rv = 1; const t0 = performance.now(); window.__L = []; addEventListener('scroll', () => window.__L.push(['scroll', Math.round(performance.now() - t0), scrollY]), true); const tick = () => { window.__L.push(['f', Math.round(performance.now() - t0), scrollY, document.documentElement.style.overflowAnchor]); if (performance.now() - t0 < 400) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }); });
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
    await p.goto(`http://127.0.0.1:${PORT}/${pc}/${from}`, { waitUntil: 'load' }); await sleep(300);
    await p.evaluate(() => { const n = document.querySelector('nav.chips'); scrollTo({ top: n.getBoundingClientRect().top + scrollY - 0.4 * innerHeight, behavior: 'instant' }); }); await sleep(250);
    const o = await p.evaluate(h => { const a = document.querySelector(`nav.chips a[href="${h}"]`).getBoundingClientRect(); return [a.left + a.width / 2, a.top + a.height / 2]; }, `/${pc}/${to}`);
    await cdp.send('Network.enable'); await cdp.send('Network.clearBrowserCache'); await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 0.75e6 / 8 });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: o[0], y: o[1], radiusX: 6, radiusY: 6, force: 1, id: 1 }] }); await sleep(40); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    for (let k = 0; k < 400 && !(await p.evaluate(h => location.pathname === h && window.__rv, `/${pc}/${to}`).catch(() => false)); k++) await sleep(10);
    await sleep(150);
    const before = await p.evaluate(() => [document.documentElement.style.overflowAnchor, visualViewport.scale, document.readyState]);
    await cdp.send('Emulation.setPageScaleFactor', { pageScaleFactor: 1.6 });
    await sleep(80);
    const after = await p.evaluate(() => [document.documentElement.style.overflowAnchor, visualViewport.scale, document.readyState, document.documentElement.getAttribute('style')]);
    if (process.env.DBG) console.log(JSON.stringify(await p.evaluate(() => window.__L)).slice(0, 900));
    n++; const good = before[0] === 'none' && after[1] > 1.01 && after[0] === '' && after[2] !== 'complete'; ok += good;
    console.log(`${good ? 'ok  ' : 'FAIL'} pinch in the hold ${pc} ${from}>${to}: before [anchor ${before[0]}, scale ${before[1]}, ${before[2]}] after [anchor '${after[0]}', scale ${after[1].toFixed(2)}, ${after[2]}, style ${after[3]}]`);
    await ctx.close(); }
  console.log(`pinch releases the hold: ${ok}/${n}`); await b.close(); })();
