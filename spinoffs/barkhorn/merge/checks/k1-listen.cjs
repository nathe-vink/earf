// K1: every listener on window, document and every element (CDP), on a chip arrival at reveal + 0/50/300/1000 ms and at
// rest after load, phone and desktop, all 4 pieces: any pointer*, touch* or gotpointercapture listener fails
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const PORT = process.env.PORT || 8882, PT = /^(pointer|touch|gotpointercapture|lostpointercapture)/;
(async () => { const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=2'] })); let bad = 0, n = 0; const types = new Set();
  for (const ph of [0, 1]) for (const pc of ['tropos', 'mantle', 'hemisphere', 'core']) {
    const ctx = await b.newContext(ph ? { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await ctx.newPage(); const s = await ctx.newCDPSession(p);
    const inv = async () => { const out = []; for (const ex of ['window', 'document']) { const o = await s.send('Runtime.evaluate', { expression: ex }); out.push(...(await s.send('DOMDebugger.getEventListeners', { objectId: o.result.objectId, depth: ex === 'document' ? -1 : 0, pierce: true })).listeners.map(l => l.type)); } return out; };
    await p.goto(`http://127.0.0.1:${PORT}/${pc}/ember`, { waitUntil: 'load' }); await sleep(300);
    await p.evaluate(() => { const n = document.querySelector('nav.chips'); scrollTo({ top: n.getBoundingClientRect().top + scrollY - 0.4 * innerHeight, behavior: 'instant' }); }); await sleep(200);
    const o = await p.evaluate(pc => { const r = document.querySelector(`nav.chips a[href="/${pc}/dust"]`).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, pc);
    if (ph) await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: o[0], y: o[1], radiusX: 6, radiusY: 6, force: 1, id: 1 }] }).then(() => sleep(40)).then(() => s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }));
    else { await s.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: o[0], y: o[1], button: 'left', buttons: 1, clickCount: 1 }); await s.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: o[0], y: o[1], button: 'left', buttons: 0, clickCount: 1 }); }
    for (let i = 0; i < 300 && !(await p.evaluate(pc => location.pathname === `/${pc}/dust` && document.readyState !== 'loading', pc).catch(() => false)); i++) await sleep(5);
    for (const d of [0, 50, 300, 1000, 2500]) { await sleep(d === 0 ? 0 : d - (d > 50 ? (d === 300 ? 50 : d === 1000 ? 300 : 1000) : 0)); const L = await inv().catch(() => []); n++; L.forEach(t => types.add(t)); if (L.some(t => PT.test(t))) { bad++; console.log('POINTER/TOUCH', pc, ph, d, L.filter(t => PT.test(t))); } }
    await ctx.close(); }
  console.log(`inventories ${n}, with a pointer or touch listener ${bad}; types seen: ${[...types].sort().join(',')}`); await b.close(); })();
