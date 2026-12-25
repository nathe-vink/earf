// M10 F4-F8: storage refused at pageswap (F4), a double press on a chip (F5), the hold lets go on a scroll it did not make
// (F6), a click on the old page that is not on a link leaves a pending switch alone (F7), no attribute left on <html> (F8).
// Cache on. HEAD=file injects a head script (d-inject). Prints one line per case with ok/FAIL.
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const U = `http://127.0.0.1:${process.env.PORT || 8821}`, ONLY = process.env.ONLY ? new RegExp(process.env.ONLY) : null;
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: ['--force-device-scale-factor=2'] }); const out = [];
  const mk = async (phone, init) => { const ctx = await b.newContext(phone ? { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, hasTouch: true } : { viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__rv = 0; addEventListener('pagereveal', e => { window.__rv++; window.__vt = !!e.viewTransition; });
      addEventListener('pageswap', () => { try { sessionStorage.setItem('__swaps', String(+(sessionStorage.getItem('__swaps') || 0) + 1)); } catch (e) {} }); });
    if (init) await ctx.addInitScript(init); await inject(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); }); return { ctx, p, errs }; };
  const put = (p, fr) => p.evaluate(fr => { const n = document.querySelector('nav.chips'); scrollTo({ top: Math.max(0, n.getBoundingClientRect().top + scrollY - fr * innerHeight), behavior: 'instant' }); }, fr);
  const chipPt = (p, href) => p.evaluate(h => { const r = document.querySelector(`nav.chips a[href="${h}"]`).getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, href);
  const top = p => p.evaluate(() => document.querySelector('nav.chips').getBoundingClientRect().top);
  const L = (name, ok, info) => { out.push(`${ok ? 'ok  ' : 'FAIL'} ${name}  ${info}`); };
  // F4: sessionStorage refused (as when site data is blocked): no fade, the page opens at its top, no errors
  if (!ONLY || ONLY.test('F4')) for (const phone of [0, 1]) { const { ctx, p, errs } = await mk(phone, () => { Object.defineProperty(window, 'sessionStorage', { configurable: true, get() { throw new DOMException('The operation is insecure.', 'SecurityError'); } }); });
    await p.goto(U + '/tropos/ember', { waitUntil: 'load' }); await p.waitForTimeout(300); await put(p, 0.3); await p.waitForTimeout(200);
    const c = await chipPt(p, '/tropos/dust'); if (phone) await p.touchscreen.tap(c.x, c.y); else await p.mouse.click(c.x, c.y); await p.waitForURL('**/tropos/dust'); await p.waitForTimeout(800);
    const s = await p.evaluate(() => ({ vt: window.__vt, sy: scrollY }));
    L(`F4 storage refused ${phone ? 'phone' : 'desk'}`, !s.vt && s.sy === 0 && !errs.length, JSON.stringify({ ...s, errs: errs.slice(0, 2) })); await ctx.close(); }
  // F5: a second press on the same spot 90-300 ms after the first (it lands on the colour just chosen): one switch, place kept
  if (!ONLY || ONLY.test('F5')) for (const phone of [0, 1]) for (const gap of [90, 160, 250, 300]) { const { ctx, p, errs } = await mk(phone);
    await p.goto(U + '/hemisphere/ember', { waitUntil: 'load' }); await p.waitForTimeout(300); await put(p, 0.35); await p.waitForTimeout(250);
    const t0 = await top(p), c = await chipPt(p, '/hemisphere/dust'); await p.evaluate(() => sessionStorage.setItem('__swaps', '0'));
    if (phone) { await p.touchscreen.tap(c.x, c.y); await p.waitForTimeout(gap); await p.touchscreen.tap(c.x, c.y); } else { await p.mouse.click(c.x, c.y); await p.waitForTimeout(gap); await p.mouse.click(c.x, c.y); }
    await p.waitForTimeout(1200); const s = await p.evaluate(() => ({ path: location.pathname, sy: scrollY, swaps: sessionStorage.getItem('__swaps'), nav: performance.getEntriesByType('navigation')[0].type, top: document.querySelector('nav.chips').getBoundingClientRect().top }));
    L(`F5 double press ${phone ? 'tap' : 'click'} gap ${gap}`, s.path === '/hemisphere/dust' && Math.abs(s.top - t0) < 0.01 && s.swaps === '1', JSON.stringify(s) + ' chips ' + t0.toFixed(2)); await ctx.close(); }
  // F6: a scroll the hold did not make (script scrollBy, scrollIntoView, window.find) while the page is still loading: kept
  if (!ONLY || ONLY.test('F6')) for (const how of ['scrollBy', 'scrollIntoView', 'find']) { const { ctx, p, errs } = await mk(0);
    await p.goto(U + '/core/ember', { waitUntil: 'load' }); await p.waitForTimeout(300); await put(p, 0.3); await p.waitForTimeout(250);
    await ctx.route(/\/img\/rc\/core-dust\.webp/, async r => { await new Promise(q => setTimeout(q, 2500)); await r.fallback(); });   // the first picture late: load waits
    const c = await chipPt(p, '/core/dust'); await p.mouse.click(c.x, c.y); await p.waitForURL('**/core/dust'); await p.waitForTimeout(400);
    const y0 = await p.evaluate(() => scrollY);
    const want = await p.evaluate(how => { if (how === 'scrollBy') { scrollBy({ top: 120, behavior: 'instant' }); return scrollY; } if (how === 'scrollIntoView') { document.querySelector('#about-h').scrollIntoView(); return scrollY; } window.find('Everything is made to order'); return scrollY; }, how);
    await p.waitForLoadState('load'); await p.waitForTimeout(800); const y1 = await p.evaluate(() => [scrollY, document.readyState]);
    L(`F6 hold lets go on ${how}`, want !== y0 && Math.abs(y1[0] - want) < 0.5, `landed ${y0} -> moved to ${want} -> after load ${y1[0]} (${y1[1]})`); await ctx.close(); }
  // F7: chip pressed, the new page slow; a click on plain text before it comes: still kept. A click on another link: that link wins
  if (!ONLY || ONLY.test('F7')) for (const what of ['text', 'link']) { const { ctx, p, errs } = await mk(0);
    await p.goto(U + '/mantle/ember', { waitUntil: 'load' }); await p.waitForTimeout(300); await put(p, 0.3); await p.waitForTimeout(250);
    await ctx.route(/\/mantle\/acid$/, async r => { await new Promise(q => setTimeout(q, 700)); await r.fallback(); });
    const q = await p.evaluate(() => { const e = [...document.querySelectorAll('p')].find(e => { const r = e.getBoundingClientRect(); return r.top > 0 && r.bottom < innerHeight && !e.closest('a'); }); const r = e.getBoundingClientRect(); return { x: r.left + 10, y: r.top + r.height / 2 }; });
    const lk = await p.evaluate(() => { const a = [...document.querySelectorAll('a[href]')].find(a => { const r = a.getBoundingClientRect(); return !a.closest('nav.chips') && r.width && r.top > 0 && r.bottom < innerHeight && /^\//.test(a.getAttribute('href')) && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) && a.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)); }); if (!a) return null; const r = a.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, h: a.getAttribute('href') }; });
    if (what === 'link') await p.evaluate(() => { addEventListener('click', e => { if (e.target.closest && e.target.closest('nav.chips')) setTimeout(() => document.querySelector('footer a[href^="/tropos/"], a[href^="/tropos/"]').click(), 120); }, { once: true }); });
    const t0 = await top(p), c = await chipPt(p, '/mantle/acid'); await p.mouse.click(c.x, c.y); await p.waitForTimeout(120);
    if (what === 'text') await p.mouse.click(q.x, q.y);
    await p.waitForTimeout(1800); const s = await p.evaluate(() => ({ path: location.pathname, top: document.querySelector('nav.chips') && document.querySelector('nav.chips').getBoundingClientRect().top, sy: scrollY }));
    L(`F7 old-page click on ${what} ${JSON.stringify(lk)}`, what === 'text' ? s.path === '/mantle/acid' && Math.abs(s.top - t0) < 0.01 : s.path.startsWith('/tropos/'), JSON.stringify(s) + ' chips ' + t0.toFixed(2)); await ctx.close(); }
  // F8: after the landing and its hold, <html> has no style (and no class it did not have)
  if (!ONLY || ONLY.test('F8')) for (const phone of [0, 1]) { const { ctx, p, errs } = await mk(phone);
    await p.goto(U + '/tropos/ember', { waitUntil: 'load' }); await p.waitForTimeout(300); const a0 = await p.evaluate(() => [document.documentElement.getAttribute('style'), document.documentElement.getAttribute('class')]);
    await put(p, 0.3); await p.waitForTimeout(250); const c = await chipPt(p, '/tropos/acid'); if (phone) await p.touchscreen.tap(c.x, c.y); else await p.mouse.click(c.x, c.y);
    await p.waitForURL('**/tropos/acid'); await p.waitForTimeout(1200); const a1 = await p.evaluate(() => [document.documentElement.getAttribute('style'), document.documentElement.getAttribute('class'), window.__vt]);
    L(`F8 html attributes after landing ${phone ? 'phone' : 'desk'}`, a1[0] === null && a1[1] === a0[1], `before ${JSON.stringify(a0)} after ${JSON.stringify(a1)}`); await ctx.close(); }
  console.log(out.join('\n')); console.log('FAIL', out.filter(l => l.startsWith('FAIL')).length, 'of', out.length); await b.close(); })();
