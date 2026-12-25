// M10b: ta() with a moved or growing contact (opts upX/upY = the lift point, major = the largest contact) against
// Chromium's own gesture tap at rest on M10b (no pointer or touch listener: CDP-proved), phone 390x664 at ratio 2.
// Taps near the chips, LIGHT, Order and All specifications: touchStart at (x, y) radius r0, a touchMove within slop to
// (x + dx, y + dy) radius r1, touchEnd. Chromium's click target: window click capture listener (cancelled).
const { chromium } = require('playwright'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const PORT = process.env.PORT || 8851, N = +(process.env.N || 240);
let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
(async () => { const b = await chromium.launch(require('./real.js').launchOpts({ extraArgs: ['--force-device-scale-factor=2'] }));
  const ctx = await b.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
  let agree = 0, n = 0, wrong = [], kinds = {};
  for (const pg of ['hemisphere/dust', 'tropos/ice', 'core/fog', 'mantle/acid']) {
    await p.goto(`http://127.0.0.1:${PORT}/${pg}`, { waitUntil: 'load' }); await sleep(600);
    const w = await cdp.send('Runtime.evaluate', { expression: 'window' }); const ls = (await cdp.send('DOMDebugger.getEventListeners', { objectId: w.result.objectId })).listeners.map(l => l.type).filter(t => /^(pointer|touch)/.test(t));
    if (ls.length) throw new Error('pointer/touch listener at rest: ' + ls);
    for (const sy of ['chips', 'light', 'order']) {
      const T = await p.evaluate(sy => { const q = s => document.querySelector(s); const el = sy === 'chips' ? q('nav.chips') : sy === 'light' ? q('button.light') : q('.ask .btn');
        if (!el) return []; scrollTo({ top: Math.max(0, el.getBoundingClientRect().top + scrollY - 0.45 * innerHeight), behavior: 'instant' });
        return [...document.querySelectorAll('nav.chips a, button.light, .ask .btn, details.all > summary')].map(e => e.getBoundingClientRect()).filter(r => r.width && r.top > 20 && r.bottom < innerHeight - 20).map(r => [r.left, r.top, r.right, r.bottom]); }, sy);
      await sleep(400);
      for (let k = 0; k < N / 12 && T.length; k++) {
        const r = T[Math.floor(rnd() * T.length)], side = Math.floor(rnd() * 4), off = 4 + rnd() * 14;
        let x = r[0] + rnd() * (r[2] - r[0]), y = r[1] + rnd() * (r[3] - r[1]);
        if (side === 0) y = r[1] - off; else if (side === 1) y = r[3] + off; else if (side === 2) x = r[0] - off; else x = r[2] + off;
        const dx = (rnd() - 0.5) * 12, dy = (rnd() - 0.5) * 12, r0 = [3, 6, 10][Math.floor(rnd() * 3)], r1 = r0 + Math.floor(rnd() * 3) * 4, rx1 = rnd() < 0.3 ? 4 : r1;
        const fx = Math.fround(x), fy = Math.fround(y), ux = Math.fround(x + dx), uy = Math.fround(y + dy);
        const pred = await p.evaluate(([x, y, w, h, o]) => { const a = ta(x, y, w, h, o); const c = a && a[0] ? a[0].closest('a[href],button,summary') : null; return a === null ? 'null' : a === 0 ? 'NOCLICK' : c ? c.outerHTML.slice(0, 50) : 'none'; }, [fx, fy, 2 * r0, 2 * r0, { upX: ux, upY: uy, major: 2 * Math.max(r0, r1, rx1) }]);
        await p.evaluate(() => { window.__c = 'NOCLICK'; addEventListener('click', e => { const c = e.target.closest && e.target.closest('a[href],button,summary'); window.__c = c ? c.outerHTML.slice(0, 50) : 'none'; e.preventDefault(); e.stopImmediatePropagation(); }, { capture: true, once: true }); addEventListener('mousedown', e => e.preventDefault(), { capture: true, once: true }); });
        await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, radiusX: r0, radiusY: r0, force: 1, id: 1 }] }); await sleep(15);
        await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x + dx, y: y + dy, radiusX: rx1, radiusY: r1, force: 1, id: 1 }] }); await sleep(15);
        await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await sleep(120);
        const got = await p.evaluate(() => window.__c); n++; const ok = got === pred; agree += ok; kinds[got.slice(0, 12)] = (kinds[got.slice(0, 12)] || 0) + 1;
        if (!ok) wrong.push(`${pg} ${sy} (${x.toFixed(2)},${y.toFixed(2)})->(${(x + dx).toFixed(2)},${(y + dy).toFixed(2)}) r ${r0}->${r1}/${rx1}: chromium ${got} | ta ${pred}`);
        await p.evaluate(sy => 0, sy); } } }
  console.log(`moved/growing taps: ta = Chromium ${agree}/${n}`, JSON.stringify(kinds)); wrong.slice(0, 10).forEach(w => console.log('  ' + w)); await b.close(); })();
