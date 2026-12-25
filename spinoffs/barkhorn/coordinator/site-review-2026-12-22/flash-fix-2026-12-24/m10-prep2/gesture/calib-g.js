// calib-g.js: Chromium's touch adjustment on the GESTURE path (no pointer or touch listener anywhere), measured with
// CDP Input.dispatchTouchEvent in headless Chromium at a real ratio of 2. Synthetic page (calsite: one link #b at
// 100,300 60x30, effect = location.hash '#b-hit', no script) and M7C (tree17). Writes calib-g.json.
// usage: node calib-g.js <part>[,<part>]   parts: reach shape move hot ab m7c   (default: all)
const fs = require('fs'), path = require('path');
const L = require('./lib-g.js');
const E = L.E, CAL = 'http://127.0.0.1:8983', M7 = 'http://127.0.0.1:8984';
const M7C = '/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/gate/tree17/spinoffs/barkhorn/site';
const PARTS = (process.argv[2] || 'reach,shape,move,hot,ab,m7c').split(',');
const OUT = path.join(E, process.argv[3] || 'calib-g.json');
const res = fs.existsSync(OUT) ? JSON.parse(fs.readFileSync(OUT, 'utf8')) : {};
const log = (...a) => { const s = new Date().toISOString().slice(11, 19) + ' ' + a.join(' '); console.log(s); };
const save = () => fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
const f32 = Math.fround;

async function calPage(b, variant = 'none', vw = 390, vh = 664) {
  const { ctx, p, s } = await L.phoneCtx(b, vw, vh, { opened: false });
  await p.goto('about:blank');
  await p.goto(CAL + '/', { waitUntil: 'load' });
  await p.evaluate(addVariant, variant);
  await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
  await L.sleep(200);
  return { ctx, p, s };
}
// the listener (or style) under test; 'rec' = a window click capture listener that records the click (no cancel)
function addVariant(v) {
  const nop = () => {};
  window.__ck = null;
  if (v === 'rec' || v === 'click') addEventListener('click', e => { const t = e.composedPath()[0]; window.__ck = { x: e.clientX, y: e.clientY, ox: e.offsetX, oy: e.offsetY, tg: t && t.id ? t.id : (t && t.nodeName) }; }, true);
  if (v === 'pointerdown') addEventListener('pointerdown', nop, true);
  if (v === 'pointerup') addEventListener('pointerup', nop, true);
  if (v === 'touchstart-passive') addEventListener('touchstart', nop, { capture: true, passive: true });
  if (v === 'touchend') addEventListener('touchend', nop, true);
  if (v === 'touchmove-nonpassive') addEventListener('touchmove', nop, { passive: false });
  if (v === 'wheel-passive') addEventListener('wheel', nop, { passive: true });
  if (v === 'scroll') addEventListener('scroll', nop);
  if (v === 'keydown') addEventListener('keydown', nop);
  if (v === 'mousedown') addEventListener('mousedown', nop, true);
  if (v === 'ta-body') document.body.style.touchAction = 'manipulation';
  if (v === 'ta-b') document.getElementById('b').style.touchAction = 'manipulation';
}
async function hitB(p, s, x, y, rx, ry, opts) {
  await p.evaluate(() => { history.replaceState(null, '', location.pathname); window.__ck = null; });
  await L.tap(s, x, y, rx, ry, opts);
  for (let i = 0; i < 25; i++) { await L.sleep(8); if (await p.evaluate(() => location.hash === '#b-hit')) return true; }
  return false;
}
async function search(test, lo = 0, hi = 24, n = 11) {
  for (let k = 0; k < n; k++) { const d = (lo + hi) / 2; if (await test(d)) lo = d; else hi = d; }
  return { lastHit: lo, firstMiss: hi, reach: Math.round((lo + hi) / 2 * 1000) / 1000 };
}
// left reach: taps at (100 - d, 315); top reach: taps at (130, 300 - d)
const leftReach = (p, s, rx, ry, opts) => search(d => hitB(p, s, 100 - d, 315, rx, ry, opts));
const topReach = (p, s, rx, ry, opts) => search(d => hitB(p, s, 130, 300 - d, rx, ry, opts));

(async () => {
  const srvC = L.startServer(path.join(E, 'calsite'), 8983);
  const srvM = PARTS.includes('m7c') ? L.startServer(M7C, 8984) : null;
  await L.waitHttp(CAL); if (srvM) await L.waitHttp(M7);
  const b = await L.launchPhone('calib-g.js ' + PARTS.join(','));
  res.browser = b.version();
  try {
    if (PARTS.includes('reach')) {
      // 1. reach against radius, no listener at all (effect only), left and top edges
      const { ctx, p, s } = await calPage(b, 'none');
      res.proofCal = await L.listenerProof(s);
      log('calsite listeners:', JSON.stringify(res.proofCal.types), 'pointer/touch:', res.proofCal.pointerOrTouch.length, 'elements', res.proofCal.elements);
      res.reach = [];
      for (const r of [0, 0.5, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 12.25, 12.5, 12.75, 13, 14, 15, 15.5, 16, 16.5, 17, 18, 19, 20]) {
        const a = await leftReach(p, s, r, r), c = await topReach(p, s, r, r);
        res.reach.push({ r, left: a, top: c });
        log('reach r', r, 'left', a.lastHit, '/', a.firstMiss, 'top', c.lastHit, '/', c.firstMiss);
      }
      save(); await ctx.close();
    }
    if (PARTS.includes('shape')) {
      // 2. non-square contact: is the area a square from max(rx, ry)?
      const { ctx, p, s } = await calPage(b, 'none');
      res.shape = [];
      for (const [rx, ry] of [[4, 14], [14, 4], [3, 12], [12, 3], [2, 13], [13, 2], [12, 20], [20, 12], [6, 15], [15, 6]]) {
        const a = await leftReach(p, s, rx, ry), c = await topReach(p, s, rx, ry);
        res.shape.push({ rx, ry, left: a, top: c });
        log('shape', rx + '/' + ry, 'left', a.lastHit, '/', a.firstMiss, 'top', c.lastHit, '/', c.firstMiss);
      }
      save(); await ctx.close();
    }
    if (PARTS.includes('move')) {
      // 3. centred on the touch-down or the touch-up point? touchStart at the down point, one touchMove of dx (or dy)
      // within slop, touchEnd there. Reach is measured from the DOWN point; a move toward B (+) adds to it if the area
      // is centred on the up point. Then: does the contact size of a touchMove count (max before the up)?
      const { ctx, p, s } = await calPage(b, 'none');
      res.move = [];
      for (const dx of [2, 4, 6, -2, -4, -6]) {
        const a = await search(d => hitB(p, s, 100 - d, 315, 3, 3, { moves: [{ x: 100 - d + dx, y: 315 }] }));
        res.move.push({ axis: 'x', delta: dx, r: 3, reachFromDown: a });
        log('move dx', dx, 'r3 reach from down', a.lastHit, '/', a.firstMiss);
      }
      for (const dy of [2, 4, 6, -3, -6]) {
        const a = await search(d => hitB(p, s, 130, 300 - d, 3, 3, { moves: [{ x: 130, y: 300 - d + dy }] }));
        res.move.push({ axis: 'y', delta: dy, r: 3, reachFromDown: a });
        log('move dy', dy, 'r3 reach from down', a.lastHit, '/', a.firstMiss);
      }
      for (const dx of [3, -3]) {
        const a = await search(d => hitB(p, s, 100 - d, 315, 14, 14, { moves: [{ x: 100 - d + dx, y: 315 }] }));
        res.move.push({ axis: 'x', delta: dx, r: 14, reachFromDown: a });
        log('move dx', dx, 'r14 reach from down', a.lastHit, '/', a.firstMiss);
      }
      // two moves: out and back (up point = down point)
      { const a = await search(d => hitB(p, s, 100 - d, 315, 3, 3, { moves: [{ x: 100 - d + 5, y: 315 }, { x: 100 - d, y: 315 }] }));
        res.move.push({ axis: 'x', delta: '+5 then back', r: 3, reachFromDown: a }); log('move +5 and back r3', a.lastHit, '/', a.firstMiss); }
      // contact size changes during the touch (the move is 1/16 px so the touchMove is sent)
      for (const [r0, r1] of [[3, 14], [14, 3], [3, 20], [6, 13]]) {
        const a = await search(d => hitB(p, s, 100 - d, 315, r0, r0, { moves: [{ x: 100 - d + 0.0625, y: 315, rx: r1, ry: r1 }] }));
        res.move.push({ axis: 'x', delta: 0.0625, r: r0 + '->' + r1, reachFromDown: a });
        log('size', r0, '->', r1, 'reach', a.lastHit, '/', a.firstMiss);
      }
      save(); await ctx.close();
    }
    if (PARTS.includes('hot')) {
      // 4. hotspot rounding and the click point (window click capture listener records clientX/Y, offsetX/Y)
      const { ctx, p, s } = await calPage(b, 'rec');
      res.hot = [];
      const fr = [0, 0.1, 0.2, 0.234375, 0.2421875, 0.25, 0.2578125, 0.265625, 0.3, 0.5, 0.7, 0.734375, 0.7421875, 0.75, 0.7578125, 0.765625, 0.9];
      for (const f of fr) for (const r of [3, 14]) {
        const x = 130 + f, y = 315 + f;
        await hitB(p, s, x, y, r, r);
        const ck = await p.evaluate(() => window.__ck);
        res.hot.push({ kind: 'inside', x, y, r, ck });
        log('inside', x, y, 'r', r, '->', JSON.stringify(ck));
      }
      // outside B: the snapped point (centre of B's int rect x the touch rect when the hotspot is not in B)
      for (const [x, y, r] of [[95, 315, 3], [91, 315, 3], [88, 315, 3], [95, 297, 3], [90.25, 296.75, 3], [95, 315, 14], [88, 315, 14], [86.5, 315, 14], [95.3, 315.3, 3], [95.7, 315.7, 3], [130, 289, 3], [130, 288.25, 13], [162, 315, 3], [170, 340, 6]]) {
        await hitB(p, s, x, y, r, r);
        const ck = await p.evaluate(() => window.__ck);
        res.hot.push({ kind: 'outside', x, y, r, ck });
        log('outside', x, y, 'r', r, '->', JSON.stringify(ck));
      }
      save(); await ctx.close();
    }
    if (PARTS.includes('ab')) {
      // 5. A/B: which listener types (or styles) switch Chromium to the pointerdown path? Effect only.
      // r3 left reach: pointer path 10, gesture path 12.5. 14/4 top reach: pointer 10, gesture 14.
      res.ab = [];
      const V = ['none', 'pointerdown', 'pointerup', 'touchstart-passive', 'touchend', 'touchmove-nonpassive', 'wheel-passive', 'scroll', 'click', 'keydown', 'mousedown', 'ta-body', 'ta-b'];
      for (let round = 1; round <= 2; round++) for (const v of V) {
        const { ctx, p, s } = await calPage(b, v);
        const pr = await L.listenerProof(s);
        const a = await leftReach(p, s, 3, 3), c = await topReach(p, s, 14, 4);
        const path_ = (Math.abs(a.reach - 12.5) < 0.05 && Math.abs(c.reach - 14) < 0.05) ? 'gesture' : (Math.abs(a.reach - 10) < 0.05 && Math.abs(c.reach - 10) < 0.05) ? 'pointer' : 'other';
        res.ab.push({ round, variant: v, listeners: pr.types, pointerOrTouch: pr.pointerOrTouch.length, r3Left: a, r14x4Top: c, path: path_ });
        log('A/B round', round, v.padEnd(22), 'r3 left', a.reach, '14/4 top', c.reach, '->', path_, '| listeners', JSON.stringify(pr.types));
        await ctx.close();
      }
      save();
    }
    if (PARTS.includes('m7c')) {
      // 6. M7C, no listener of ours (effect) and with a window click capture listener (recorded), LIGHT's top edge
      // and a chip's bottom edge. Prove the page's own listeners first.
      res.m7c = { light: [], chip: [] };
      for (const [pg, vw, vh] of [['/core/ice', 390, 664], ['/mantle/ember', 390, 844], ['/tropos/ice', 360, 740], ['/hemisphere/ember', 390, 844], ['/core/ember', 360, 740]]) {
        const { ctx, p, s } = await L.phoneCtx(b, vw, vh);
        await s.send('Page.enable');
        await p.goto('about:blank'); await p.goto(M7 + pg, { waitUntil: 'load' });
        await settle(p);
        const proof = await L.listenerProof(s);
        res.m7c['proof ' + pg] = proof;
        log('M7C', pg, 'listeners', JSON.stringify(proof.types), 'pointer/touch', proof.pointerOrTouch.length, 'elements', proof.elements);
        // LIGHT in the middle of the viewport
        const hasL = await p.evaluate(() => !!document.querySelector('button.light:not([hidden])'));
        if (!hasL) { log('skip', pg, ': no LIGHT'); res.m7c.light.push({ page: pg, skipped: 'no LIGHT on this page' }); await ctx.close(); continue; }
        const g = await p.evaluate(() => { const l = document.querySelector('button.light:not([hidden])'); const r0 = l.getBoundingClientRect(); scrollTo(0, Math.max(0, r0.top + scrollY - 300)); return null; });
        await L.sleep(400);
        const G = await p.evaluate(() => { const r = document.querySelector('button.light').getBoundingClientRect(); const near = [...document.querySelectorAll('a[href],button,summary')].filter(c => { const q = c.getBoundingClientRect(); return q.width && q.height && q.bottom > r.top - 40 && q.top < r.top && Math.abs((q.left + q.right) / 2 - (r.left + r.right) / 2) < 200 && c !== document.querySelector('button.light'); }).map(c => c.tagName + '.' + c.className); return { l: r.left, t: r.top, r: r.right, b: r.bottom, cx: (r.left + r.right) / 2, sy: scrollY, near }; });
        log('LIGHT', JSON.stringify(G));
        if (G.clash) { log('skip', pg, ': another control within 24 px above LIGHT'); res.m7c.light.push({ page: pg, skipped: 'another control within 24 px above LIGHT', G }); await ctx.close(); continue; }
        const pressed = () => p.evaluate(() => { const l = document.querySelector('button.light'); return l ? l.getAttribute('aria-pressed') : 'GONE ' + location.href; });
        for (const mode of ['effect', 'recorded']) {
          if (mode === 'recorded') await p.evaluate(() => { window.__ck = null; addEventListener('click', e => { const t = e.composedPath()[0]; window.__ck = { tg: t.tagName + '.' + (t.className || ''), x: e.clientX, y: e.clientY }; }, true); });
          for (const [rx, ry, ds] of [[3, 3, [9.5, 10.5, 11.5, 12.25, 12.4375, 12.5625, 12.75, 13.5]], [14, 14, [13.5, 13.9375, 14.0625, 14.5]], [14, 4, [11, 13.5, 14.5]], [4, 14, [11, 13.5, 14.5]], [20, 20, [15.5, 16.5]]]) {
            for (const d of ds) {
              const x = Math.round(G.cx * 16) / 16, y = G.t - d;
              const before = await pressed();
              await p.evaluate(() => { window.__ck = null; });
              await L.tap(s, x, y, rx, ry);
              await L.sleep(250);
              const after = await pressed();
              const ck = mode === 'recorded' ? await p.evaluate(() => window.__ck) : null;
              const hit = before !== after;
              res.m7c.light.push({ page: pg, vp: vw + 'x' + vh, mode, rx, ry, d, x, y, hit, ck });
              log('M7C LIGHT', pg, mode, rx + '/' + ry, 'd', d, hit ? 'HIT' : 'miss', ck ? JSON.stringify(ck) : '');
              await L.sleep(350); // the light's fade
            }
          }
        }
        await ctx.close();
      }
      // a chip's bottom edge, by navigation (fresh page per tap; no listener of ours)
      for (const d of [10.5, 11.75, 12.25, 12.75, 13.25]) for (const r of [3, 6]) {
        const { ctx, p, s } = await L.phoneCtx(b, 390, 664);
        await s.send('Page.enable');
        const navs = []; s.on('Page.frameRequestedNavigation', e => navs.push(e.url));
        await p.goto('about:blank'); await p.goto(M7 + '/tropos/ice', { waitUntil: 'load' }); await settle(p);
        const C = await p.evaluate(() => { const c = document.querySelector('nav.chips'); scrollTo(0, Math.round(c.getBoundingClientRect().top + scrollY - 200)); return null; });
        await L.sleep(300);
        const G = await p.evaluate(() => { const a = document.querySelector('nav.chips a[data-c="smoke"]'); const r = a.getBoundingClientRect(); const below = [...document.querySelectorAll('a[href],button,summary')].filter(c => { const q = c.getBoundingClientRect(); return q.height && q.top >= r.bottom && q.top < r.bottom + 40 && q.right > r.left - 20 && q.left < r.right + 20; }).map(c => c.tagName + '.' + c.className + ' top ' + c.getBoundingClientRect().top); return { l: r.left, t: r.top, r: r.right, b: r.bottom, cx: (r.left + r.right) / 2, href: a.getAttribute('href'), sy: scrollY, below }; });
        navs.length = 0;
        await L.tap(s, Math.round(G.cx * 16) / 16, G.b + d, r, r);
        await L.sleep(700);
        res.m7c.chip.push({ page: '/tropos/ice', d, r, chip: G, navs: navs.slice(0, 2), hit: navs.some(u => u.includes(G.href)) });
        log('M7C chip bottom +', d, 'r', r, '->', navs[0] || 'no navigation', '| chip', JSON.stringify(G));
        await ctx.close();
      }
      save();
    }
  } catch (e) { res.error = String(e && e.stack || e); console.error(e); }
  finally {
    await b.close().catch(() => {});
    L.stopServer(srvC, 8983); if (srvM) L.stopServer(srvM, 8984);
    save();
  }
  process.exit(res.error ? 1 : 0);
})();

async function settle(p) {
  await p.evaluate(async () => {
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    if (document.readyState !== 'complete') await new Promise(r => addEventListener('load', r, { once: true }));
    await document.fonts.ready;
    if (document.querySelector('.fig.sw[data-twin]')) for (let i = 0; i < 40 && !document.querySelector('.fig.sw img.sw-alt'); i++) await sleep(100);
    for (let i = 0; i < 60; i++) { const pend = [...document.images].filter(im => { const r = im.getBoundingClientRect(); return r.bottom > -innerHeight && r.top < 2 * innerHeight && !im.complete; }); if (!pend.length) break; await sleep(100); }
    await sleep(500);
  });
}
