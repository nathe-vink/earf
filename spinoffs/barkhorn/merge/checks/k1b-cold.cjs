// K1b: cold switches on a slow line (cache cleared, 1.6 Mbps / 150 ms): the chips' top on every frame from the reveal
// until load and fonts.ready (+300 ms), html's overflow-anchor on those frames, and html's style attribute afterwards.
// TREES=name:port,... RUNS (5). Cases: desk Core ice>smoke at scroll 300, desk Hemisphere ember>dust at 300, phone both
// with the chips 40% down.
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const TREES = (process.env.TREES || 'K1b:8883').split(',').map(s => s.split(':')), RUNS = +(process.env.RUNS || 5);
const CASES = [['desk', 'core', 'ice', 'smoke'], ['desk', 'hemisphere', 'ember', 'dust'], ['phone', 'core', 'ice', 'smoke'], ['phone', 'hemisphere', 'ember', 'dust']];
(async () => { const b = await chromium.launch(launchOpts({ headed: !!process.env.HEADED, display: process.env.DISPLAY, extraArgs: process.env.HEADED ? [] : ['--force-device-scale-factor=2'] }));
  const ONLYC = process.env.ONLYC ? new RegExp(process.env.ONLYC) : null; const tot = {};
  for (const [vp, pc, from, to] of CASES) for (let i = 0; i < RUNS; i++) for (const [tree, port] of TREES) { if (ONLYC && !ONLYC.test(vp + ' ' + pc)) continue;
    const ph = vp === 'phone'; const ctx = await b.newContext(ph ? { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__f = []; window.__fonts = [];
      document.fonts && document.fonts.addEventListener('loadingdone', e => window.__fonts.push([Math.round(performance.now()), e.fontfaces.map(f => f.family).join('|')]));
      addEventListener('pagereveal', () => { const t0 = performance.now(); window.__t0 = t0; let done = 0, end = 0; Promise.all([new Promise(r => addEventListener('load', r)), document.fonts ? document.fonts.ready : 0]).then(() => { done = performance.now(); });
        const tick = () => { const n = document.querySelector('nav.chips'), D = document.documentElement; window.__f.push([Math.round(performance.now() - t0), n ? +n.getBoundingClientRect().top.toFixed(2) : null, getComputedStyle(D).overflowAnchor, D.getAttribute('style'), document.readyState[0]]);
          if (!done || performance.now() - done < 300) requestAnimationFrame(tick); else window.__end = Math.round(done - t0); }; requestAnimationFrame(tick); }); });
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
    await p.goto(`http://127.0.0.1:${port}/${pc}/${from}`, { waitUntil: 'load' }); await sleep(300);
    await p.evaluate(ph => { const n = document.querySelector('nav.chips'); scrollTo({ top: ph ? n.getBoundingClientRect().top + scrollY - 0.4 * innerHeight : 300, behavior: 'instant' }); }, ph); await sleep(250);
    const o = await p.evaluate(h => { const a = document.querySelector(`nav.chips a[href="${h}"]`).getBoundingClientRect(); return { x: a.left + a.width / 2, y: a.top + a.height / 2, top: +document.querySelector('nav.chips').getBoundingClientRect().top.toFixed(2) }; }, `/${pc}/${to}`);
    await cdp.send('Network.enable'); await cdp.send('Network.clearBrowserCache'); await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 0.75e6 / 8 });
    if (ph) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: o.x, y: o.y, radiusX: 6, radiusY: 6, force: 1, id: 1 }] }); await sleep(40); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    else { await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: o.x, y: o.y, button: 'left', buttons: 1, clickCount: 1 }); await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: o.x, y: o.y, button: 'left', buttons: 0, clickCount: 1 }); }
    let r = null; for (let k = 0; k < 600 && !r; k++) { await sleep(50); r = await p.evaluate(() => window.__end != null ? { f: window.__f, end: window.__end, fonts: window.__fonts, t0: window.__t0, style: document.documentElement.getAttribute('style'), path: location.pathname } : null).catch(() => null); }
    const key = `${tree} ${vp} ${pc} ${from}>${to}`, t = tot[key] = tot[key] || { runs: 0, ok: 0, notes: [] }; t.runs++;
    if (!r) { t.notes.push('no result'); await ctx.close(); continue; }
    const hold = r.f.filter(x => x[0] <= r.end), off = hold.filter(x => x[1] === null || Math.abs(x[1] - o.top) > 0.01), anch = hold.filter(x => x[2] !== 'none' && x[0] < r.end - 17);   // the release itself comes at load and fonts.ready: its own frame is not the hold
    const font = r.fonts.map(x => `${Math.round(x[0] - r.t0)}:${x[1]}`).join(' ');
    const ok = !off.length && !anch.length && r.style === null && r.path === `/${pc}/${to}`; t.ok += ok;
    t.notes.push(`frames ${hold.length} off ${off.length}${off.length ? ' first ' + off[0].join('/') : ''} anchor-not-none ${anch.length} end ${r.end} ms style-after ${r.style} fonts ${font.slice(0, 80)}`);
    await ctx.close(); }
  for (const [k, v] of Object.entries(tot)) { console.log(`${v.ok === v.runs ? 'ok  ' : 'FAIL'} ${k}: ${v.ok}/${v.runs}`); v.notes.forEach(n => console.log('     ' + n)); }
  await b.close(); })();
