// M10b: the brief's new items, one line per case (ok/FAIL). A local server serves SITE with, per case, a stalled or
// delayed new page or delayed pictures. No pointer or touch listener of ours; only page.evaluate and CDP input.
// R1 stop during a slow arrival; P3 chips out of view at pageswap; K1 no pointer/touch listener after the fade;
// P6 mouse Back in the fade; P2 stale press (long press then a tap); P1 alt-text ink on the placeholders; 1600 crop.
const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs');
const SITE = process.env.SITE, PORT = +(process.env.PORT || 8861), ONLY = process.env.ONLY ? new RegExp(process.env.ONLY) : null;
let CFG = {};  // per case: { cut: 'hemisphere/dust', stall, delayHtml: {path: ms}, delayImg: RegExp, imgMs }
const srv = http.createServer((q, r) => { let f = q.url.split('?')[0]; if (/^\/(tropos|mantle|hemisphere|core)\/[a-z]+$/.test(f)) f += '.html'; if (f === '/') f = '/index.html';
  let buf; try { buf = fs.readFileSync(SITE + f); } catch (e) { r.writeHead(404); return r.end('no'); }
  const ty = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png', jpg: 'image/jpeg' }[f.split('.').pop()] || 'application/octet-stream';
  const go = () => { r.writeHead(200, { 'content-type': ty, 'cache-control': 'no-store' });
    if (CFG.cut && f === '/' + CFG.cut + '.html') { const i = buf.indexOf('id="about-h"'), cut = buf.indexOf('</h2>', i) + 5; r.write(buf.slice(0, cut)); setTimeout(() => { try { r.end(buf.slice(cut)); } catch (e) {} }, CFG.stall || 6000); return; }
    r.end(buf); };
  if (CFG.delayHtml && CFG.delayHtml[f]) return setTimeout(go, CFG.delayHtml[f]);
  if (CFG.delayImg && CFG.delayImg.test(f)) return setTimeout(go, CFG.imgMs || 3000);
  go(); }).listen(PORT);
const U = p => `http://127.0.0.1:${PORT}/${p}`, sleep = ms => new Promise(r => setTimeout(r, ms));
const res = [];
async function ctxOf(b, phone, extra = {}) {
  const ctx = await b.newContext(Object.assign(phone ? { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1280, height: 720 } }, extra));
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
    addEventListener('pagereveal', e => { window.__rv = { t: performance.now(), vt: !!e.viewTransition, sy: scrollY }; if (e.viewTransition) e.viewTransition.finished.then(() => { window.__rv.fin = performance.now(); }, () => { window.__rv.fin = performance.now(); }); }); });
  const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p); const errs = []; p.on('pageerror', e => errs.push(e.message));
  return { ctx, p, cdp, errs };
}
async function winListeners(cdp) { const w = await cdp.send('Runtime.evaluate', { expression: 'window' }); return (await cdp.send('DOMDebugger.getEventListeners', { objectId: w.result.objectId })).listeners.map(l => l.type + (l.passive ? '/p' : '')).sort(); }
async function stand(p, frac) { await p.evaluate(fr => { const n = document.querySelector('nav.chips'); scrollTo({ top: Math.max(0, n.getBoundingClientRect().top + scrollY - fr * innerHeight), behavior: 'instant' }); }, frac); await sleep(250); }
async function chipPt(p, to) { return p.evaluate(to => { const a = document.querySelector(`nav.chips a[href="/${to}"]`).getBoundingClientRect(); return { x: a.left + a.width / 2, y: a.top + a.height / 2 }; }, to); }
async function waitRev(p, path, ms = 8000) { for (let t = 0; t < ms; t += 20) { const v = await p.evaluate(path => location.pathname === '/' + path && window.__rv ? window.__rv : null, path).catch(() => null); if (v) return v; await sleep(20); } return null; }
async function click(cdp, x, y, button = 'left', hold = 30) { const B = { left: 1, middle: 4, right: 2, back: 8, forward: 16 }[button];
  await cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y }); await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button, buttons: B, clickCount: 1 }); await sleep(hold); await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button, buttons: 0, clickCount: 1 }); }
async function tap(cdp, x, y, r = 6, hold = 40) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, radiusX: r, radiusY: r, force: 1, id: 1 }] }); await sleep(hold); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
const C = (name, ok, info) => { res.push(`${ok ? 'ok  ' : 'FAIL'} ${name}  ${typeof info === 'string' ? info : JSON.stringify(info)}`); console.log(res[res.length - 1]); };
(async () => {
  const b = await chromium.launch(require('./real.js').launchOpts({ extraArgs: ['--force-device-scale-factor=2'] }));
  const bd = await chromium.launch(require('./real.js').launchOpts());
  // R1: stop during a slow arrival (the rest of the page after #about-h stalls 6 s; Stop at reveal + 300 ms)
  if (!ONLY || ONLY.test('R1')) for (const frac of [0.1, 0.4]) { CFG = { cut: 'hemisphere/dust', stall: 6000 };
    const { ctx, p, cdp, errs } = await ctxOf(bd, false); await p.goto(U('hemisphere/ember'), { waitUntil: 'load' }); await sleep(300); await stand(p, frac);
    const o = await chipPt(p, 'hemisphere/dust'); await click(cdp, o.x, o.y); const rv = await waitRev(p, 'hemisphere/dust'); await sleep(300);
    const before = await p.evaluate(() => [document.readyState, document.documentElement.getAttribute('style')]);
    await cdp.send('Page.stopLoading'); await sleep(1500);
    const after = await p.evaluate(() => [document.readyState, document.documentElement.getAttribute('style'), document.documentElement.scrollHeight, scrollY, innerHeight]);
    const ls = await winListeners(cdp);
    C(`R1 stop in a slow arrival, chips at ${frac}`, after[1] === null && after[0] === 'complete' && !ls.some(t => /^(pointer|touch|wheel|scroll|keydown)/.test(t)), { rv: rv && rv.vt, before, after, ls: ls.join(','), errs: errs.length });
    await ctx.close(); }
  // P3: the reader clicks a chip and keeps scrolling the old page while the new one is slow: no record, no fade, the
  // new page opens at its top (as M7C)
  if (!ONLY || ONLY.test('P3')) for (const how of ['wheel', 'keyboard']) { CFG = { delayHtml: { '/hemisphere/dust.html': 1500 } };
    const { ctx, p, cdp, errs } = await ctxOf(bd, false); await p.goto(U('hemisphere/dust'), { waitUntil: 'load' }); await p.goto(U('hemisphere/ember'), { waitUntil: 'load' }); await sleep(300); await stand(p, 0.3);
    const o = await chipPt(p, 'hemisphere/dust');
    if (how === 'wheel') { await click(cdp, o.x, o.y); await sleep(100); for (let i = 0; i < 13; i++) { await cdp.send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: 640, y: 400, deltaX: 0, deltaY: 200 }); await sleep(30); } }
    else { await p.evaluate(() => document.querySelector('nav.chips a[href="/hemisphere/dust"]').focus()); for (let i = 0; i < 13; i++) { await cdp.send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: 640, y: 400, deltaX: 0, deltaY: 200 }); await sleep(30); } await sleep(200); await p.keyboard.press('Enter'); }
    const rv = await waitRev(p, 'hemisphere/dust'); await sleep(800);
    const st = await p.evaluate(() => [scrollY, document.documentElement.getAttribute('style'), document.documentElement.getAttribute('class')]);
    C(`P3 chips out of view at pageswap (${how})`, rv && !rv.vt && rv.sy === 0 && st[0] === 0 && st[1] === null, { rv, st, errs: errs.length });
    await ctx.close(); }
  // K1: after the fade, before load (pictures delayed 3 s): no pointer or touch listener on window; a radius-6 tap 11 px
  // below the Order button's bottom edge opens it (as M7C, where nothing is listening)
  if (!ONLY || ONLY.test('K1')) for (const rm of ['no-preference', 'reduce']) { CFG = { delayImg: /hemisphere-dust(-under)?\.webp$/, imgMs: 3000 };
    const { ctx, p, cdp, errs } = await ctxOf(b, true, { reducedMotion: rm }); await p.goto(U('hemisphere/ember'), { waitUntil: 'load' }); await sleep(300); await stand(p, 0.4);
    const o = await chipPt(p, 'hemisphere/dust'); await tap(cdp, o.x, o.y); const rv = await waitRev(p, 'hemisphere/dust'); await sleep(600);
    const ls = await winListeners(cdp), rs = await p.evaluate(() => document.readyState);
    let nav = null; p.on('request', q => { if (/^mailto:/.test(q.url())) nav = q.url(); });
    const bt = await p.evaluate(() => { const r = document.querySelector('.ask .btn').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.bottom + 11, vis: r.bottom + 11 < innerHeight }; });
    const href0 = await p.evaluate(() => location.href);
    await p.evaluate(() => { window.__hit = null; addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href]'); window.__hit = a ? a.getAttribute('href').slice(0, 7) : 'none:' + e.target.tagName; e.preventDefault(); }, { capture: true, once: true }); });
    if (bt.vis) await tap(cdp, bt.x, bt.y, 6); await sleep(200);
    const hit = await p.evaluate(() => window.__hit);
    C(`K1 after the fade, before load (${rm})`, rs !== 'complete' && !ls.some(t => /^(pointer|touch)/.test(t)) && (!bt.vis || hit === 'mailto:'), { vt: rv && rv.vt, readyState: rs, ls: ls.join(','), tap11below: bt.vis ? hit : 'off-screen', errs: errs.length });
    await ctx.close(); }
  // P6: the mouse Back button in the fade goes back
  if (!ONLY || ONLY.test('P6')) for (const d of [20, 60, 120]) { CFG = {};
    const { ctx, p, cdp, errs } = await ctxOf(bd, false); await p.goto(U('hemisphere/ember'), { waitUntil: 'load' }); await sleep(300); await stand(p, 0.4);
    const o = await chipPt(p, 'hemisphere/dust'); await click(cdp, o.x, o.y); const rv = await waitRev(p, 'hemisphere/dust'); await sleep(d);
    const fin0 = await p.evaluate(() => window.__rv.fin == null);
    await click(cdp, 640, 400, 'back', 40); await sleep(900);
    const u = await p.evaluate(() => location.pathname).catch(() => '?');
    C(`P6 mouse Back at reveal +${d} ms (fade running: ${fin0})`, u === '/hemisphere/ember', { u, vt: rv && rv.vt, errs: errs.length });
    await ctx.close(); }
  // P2: a long press on empty space in the fade, lifted, then a tap on the Acid chip GAP ms later: it switches to Acid
  if (!ONLY || ONLY.test('P2')) for (const gap of [100, 400]) { CFG = {};
    const { ctx, p, cdp, errs } = await ctxOf(b, true); await p.goto(U('hemisphere/ember'), { waitUntil: 'load' }); await sleep(300); await stand(p, 0.4);
    const o = await chipPt(p, 'hemisphere/dust'); await tap(cdp, o.x, o.y); const rv = await waitRev(p, 'hemisphere/dust'); await sleep(20);
    await tap(cdp, 6, 360, 12, 700); await sleep(gap);
    const L = await chipPt(p, 'hemisphere/acid');
    await tap(cdp, L.x, L.y, 6); await sleep(900);
    const v = await p.evaluate(() => location.pathname).catch(() => '?');
    C(`P2 long press in the fade, then the Acid chip ${gap} ms later`, v === '/hemisphere/acid', { vt: rv && rv.vt, after: v, errs: errs.length });
    await ctx.close(); }
  // TA0: a tap in the fade before ta() (end of the body) is parsed: the rest of the page after #about-h stalls 4 s; taps on
  // a chip's centre and 3 px below it: no error, and never a control other than the one under the raw point
  if (!ONLY || ONLY.test('TA0')) for (const where of ['centre', 'below3']) { CFG = { cut: 'hemisphere/dust', stall: 4000 };
    const { ctx, p, cdp, errs } = await ctxOf(b, true); await p.goto(U('hemisphere/ember'), { waitUntil: 'load' }); await sleep(300); await stand(p, 0.4);
    const o = await chipPt(p, 'hemisphere/dust'); await tap(cdp, o.x, o.y); const rv = await waitRev(p, 'hemisphere/dust'); await sleep(30);
    const st0 = await p.evaluate(() => [typeof ta, document.readyState, !!(window.__rv && window.__rv.fin == null)]);
    const a = await p.evaluate(w => { const r = document.querySelector('nav.chips a[href="/hemisphere/acid"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: w === 'centre' ? r.top + r.height / 2 : r.bottom + 3 }; }, where);
    await tap(cdp, a.x, a.y, 6); await sleep(700);
    const u = await p.evaluate(() => location.pathname).catch(() => '?');
    const want = where === 'centre' ? '/hemisphere/acid' : '/hemisphere/dust';
    C(`TA0 tap in the fade before ta() is parsed (${where})`, st0[0] === 'undefined' && u === want && !errs.length, { ta: st0[0], readyState: st0[1], fading: st0[2], after: u, errs: errs.length });
    await ctx.close(); }
  // P1: a failed About picture's alt text: ink and halo on every placeholder (all 32 product pages, by computed style)
  if (!ONLY || ONLY.test('P1')) { CFG = {}; const { ctx, p } = await ctxOf(bd, false); let n = 0, bad = [];
    for (const pc of ['tropos', 'mantle', 'hemisphere', 'core']) for (const c of ['ember', 'poison', 'haze', 'ice', 'acid', 'dust', 'fog', 'smoke']) {
      await p.goto(U(`${pc}/${c}`), { waitUntil: 'domcontentloaded' });
      const r = await p.evaluate(() => [...document.querySelectorAll('.fig.ph > img:first-child')].map(i => { const s = getComputedStyle(i), f = i.parentElement; return [f.style.getPropertyValue('--ground-ink').trim(), s.color, s.textShadow !== 'none']; }));
      for (const [ink, col, sh] of r) { n++; const want = ink === '#FFFFFF' ? 'rgb(255, 255, 255)' : ink === '#121114' ? 'rgb(18, 17, 20)' : '?'; if (col !== want || !sh) bad.push(`${pc}/${c} ${ink} ${col} ${sh}`); } }
    C('P1 alt-text ink and halo on the About placeholders', n > 0 && !bad.length, `${n} pictures, ${bad.length} wrong ${bad.slice(0, 3).join('; ')}`); await ctx.close(); }
  // 1600: the Hemisphere pair's blur follows its crop
  if (!ONLY || ONLY.test('1600')) { CFG = {}; for (const w of [1599, 1600, 1920]) { const { ctx, p } = await ctxOf(bd, false, { viewport: { width: w, height: 900 } });
    await p.goto(U('hemisphere/fog'), { waitUntil: 'domcontentloaded' });
    const r = await p.evaluate(() => [...document.querySelectorAll('.fact-row.pair > .fig.ph > img:first-child')].map(i => [getComputedStyle(i).objectPosition, getComputedStyle(i).backgroundPosition]));
    C(`1600 Hemisphere pair blur at ${w} px`, r.length > 0 && r.every(([o, bp]) => o === bp || (o === '50% 50%' && /^(50% 50%|48% 50%)$/.test(bp))), r); await ctx.close(); } }
  console.log(`FAIL ${res.filter(x => x.startsWith('FAIL')).length} of ${res.length}`); await b.close(); await bd.close(); srv.close(); })();
