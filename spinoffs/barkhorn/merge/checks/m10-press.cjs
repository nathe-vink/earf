// M10: presses during the fade (and its hold), against M7C given the same scene (its new page put at the same scroll at
// reveal). A chip switch ember > dust, then at +D ms after reveal one press; compared: where it went, new tabs, details,
// LIGHT, focus and :focus-visible right after, and (KEY) :focus-visible after a key 500 ms later.
// SET=desk|phone664|phone844|desk390 ; PIECE (default hemisphere) ; DELAYS (30,120) ; SITES (m10:8821,m7c:8824) ; ONLY=regex of case names
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const SET = process.env.SET || 'desk', PIECE = process.env.PIECE || 'hemisphere', DELAYS = (process.env.DELAYS || '30,120').split(',').map(Number);
const SITES = (process.env.SITES || 'm10:8851,m7c:8824').split(',').map(s => s.split(':')), ONLY = process.env.ONLY ? new RegExp(process.env.ONLY) : null;
const VP = { desk: [1280, 720, 0], desk390: [390, 844, 0], phone664: [390, 664, 1], phone844: [390, 844, 1] }[SET]; const TOUCH = !!VP[2];
// where to stand (old page scroll) and what to press, on the new page. pt(): a point from the new page's layout
const S0 = '0', CH = 'chips';      // scroll: a number, 'chips' (chips 40% down) or 'sel:<css>' (that element 45% down)
const CASES = TOUCH ? [
  ['tap-chip', CH, { t: 'tap', at: 'center:nav.chips a[href$="/acid"]', r: 6 }],
  ['tap-chip-r20', CH, { t: 'tap', at: 'center:nav.chips a[href$="/acid"]', r: 20 }],
  ['tap-3below-chip', CH, { t: 'tap', at: 'below3:nav.chips a[href$="/acid"]', r: 6 }],
  ['tap-gap-left2', CH, { t: 'tap', at: 'gapL:nav.chips a[href$="/acid"]', r: 6 }],
  ['tap-gap-right2', CH, { t: 'tap', at: 'gapR:nav.chips a[href$="/acid"]', r: 6 }],
  ['tap-menu', S0, { t: 'tap', at: 'center:details.menu > summary', r: 6 }],
  ['tap-all', 'sel:details.all > summary', { t: 'tap', at: 'center:details.all > summary', r: 6, key: 1 }],
  ['tap-light', 'sel:button.light', { t: 'tap', at: 'center:button.light', r: 6, key: 1 }],
  ['tap-6above-light-r6', 'sel:button.light', { t: 'tap', at: 'above6:button.light', r: 6, key: 1 }],
  ['tap-6above-light-r12', 'sel:button.light', { t: 'tap', at: 'above6:button.light', r: 12, key: 1 }],
  ['B1-hero-r6', SET === 'phone664' ? '158' : '0', { t: 'tap', at: 'hidden:details.menu nav a', r: 6 }],
  ['B1-hero-r12', SET === 'phone664' ? '158' : '0', { t: 'tap', at: 'hidden:details.menu nav a', r: 12 }],
  ['B1-hero-r20', SET === 'phone664' ? '158' : '0', { t: 'tap', at: 'hidden:details.menu nav a', r: 20 }],
  ['B1-hero2-r12', SET === 'phone664' ? '158' : '0', { t: 'tap', at: 'hidden2:details.menu nav a', r: 12 }],
  ['B2-smoke-mid-r12', SET === 'phone664' ? '158' : CH, { t: 'tap', at: 'b2:nav.chips a[href$="/smoke"]', r: 12 }],
  ['B2-smoke-mid-r20', SET === 'phone664' ? '158' : CH, { t: 'tap', at: 'b2:nav.chips a[href$="/smoke"]', r: 20 }],
  ['tap-empty', CH, { t: 'tap', at: 'empty', r: 12 }],
] : [
  ['chip', CH, { t: 'click', at: 'center:nav.chips a[href$="/acid"]' }],
  ['all', 'sel:details.all > summary', { t: 'click', at: 'center:details.all > summary', key: 1 }],
  ['light', 'sel:button.light', { t: 'click', at: 'center:button.light', key: 1 }],
  ['empty', CH, { t: 'click', at: 'empty', key: 1 }],
  ['held60', CH, { t: 'hold', at: 'center:nav.chips a[href$="/acid"]', ms: 60 }],
  ['held150', CH, { t: 'hold', at: 'center:nav.chips a[href$="/acid"]', ms: 150 }],
  ['ctrl', CH, { t: 'mod', k: 'Control', at: 'center:nav.chips a[href$="/acid"]', key: 1 }],
  ['shift', CH, { t: 'mod', k: 'Shift', at: 'center:nav.chips a[href$="/acid"]' }],
  ['middle', CH, { t: 'middle', at: 'center:nav.chips a[href$="/acid"]', key: 1 }],
  ['rclick-esc', CH, { t: 'rclick', at: 'center:nav.chips a[href$="/acid"]' }],
  ['logo-middle', S0, { t: 'middle', at: 'center:header.top a.brand', key: 1 }],
  ...(SET === 'desk390' ? [['menu', S0, { t: 'click', at: 'center:details.menu > summary', key: 1 }], ['B1-hero-mouse', S0, { t: 'click', at: 'hidden:details.menu nav a' }]] : []),
];
(async () => {
  const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: TOUCH ? ['--force-device-scale-factor=2'] : [] });
  const res = {}, LS = {};
  for (const [name, stand, A] of CASES) { if (ONLY && !ONLY.test(name)) continue; for (const d of DELAYS) for (const [site, port] of SITES) {
    const ctx = await b.newContext({ viewport: { width: VP[0], height: VP[1] }, deviceScaleFactor: TOUCH ? 2 : 1, hasTouch: TOUCH });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
      addEventListener('pagereveal', e => { try { const y = sessionStorage.getItem('__sy'); if (y !== null) { sessionStorage.removeItem('__sy'); scrollTo({ top: +y, behavior: 'instant' }); } } catch (x) {}
        const t = e.viewTransition, t0 = performance.now(); window.__R = { vt: !!t, t0 }; if (t) t.finished.then(() => { window.__R.fin = performance.now() - t0; }, () => { window.__R.fin = performance.now() - t0; });
        addEventListener('click', g => { if (window.__R.down == null) window.__R.down = Math.round(performance.now() - t0); }, true);
        if (window.__rev) window.__rev(location.pathname); }); });
    if (site === 'm10') await inject(ctx);
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    let tabs = 0; ctx.on('page', () => tabs++);
    let revAt = 0, revP = null, armed = false; const rev = new Promise(r => { revP = r; }); await p.exposeBinding('__rev', (s, path) => { if (armed && path === `/${PIECE}/dust`) { revAt = Date.now(); revP(path); } });
    // the scene: the target's place on the new page (dust) relative to the chips, so the old page (ember) stands right
    await p.goto(`http://127.0.0.1:${port}/${PIECE}/dust`, { waitUntil: 'load' }); await p.waitForTimeout(250);
    const dNew = stand.startsWith('sel:') ? await p.evaluate(sel => { const e = document.querySelector(sel); return e ? e.getBoundingClientRect().top - document.querySelector('nav.chips').getBoundingClientRect().top : 0; }, stand.slice(4)) : 0;
    await p.goto(`http://127.0.0.1:${port}/${PIECE}/ember`, { waitUntil: 'load' }); await p.waitForTimeout(350);
    await p.evaluate(([stand, dNew]) => { const n = document.querySelector('nav.chips'), r = n.getBoundingClientRect(); let y = 0;
      if (stand === 'chips') y = r.top + scrollY - 0.4 * innerHeight; else if (stand.startsWith('sel:')) y = r.top + scrollY + dNew - 0.45 * innerHeight; else y = +stand;
      scrollTo({ top: Math.max(0, y), behavior: 'instant' }); }, [stand, dNew]); await p.waitForTimeout(250);
    // (M10b) M7C's scene gets the kept place only where M10b keeps it: the chips in view at the switch
    if (site !== 'm10') await p.evaluate(() => { const r = document.querySelector('nav.chips').getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) sessionStorage.setItem('__sy', String(scrollY)); });
    armed = true; await p.evaluate(P => document.querySelector(`nav.chips a[href="/${P}/dust"]`).click(), PIECE);
    await Promise.race([rev, new Promise(r => setTimeout(r, 4000))]); const wait = d - (Date.now() - revAt); if (wait > 0) await p.waitForTimeout(wait);
    const pt = await p.evaluate(at => { const q = s => document.querySelector(s); const [k, sel] = at.split(/:(.*)/s); const e = sel ? q(sel) : null; const r = e && e.getBoundingClientRect();
      if (k === 'center') return r && r.width ? { x: r.left + r.width / 2, y: r.top + r.height / 2 } : null;
      if (k === 'below3') return { x: r.left + r.width / 2, y: r.bottom + 3 };
      if (k === 'above6') return { x: r.left + r.width / 2, y: r.top - 6 };
      if (k === 'gapL' || k === 'gapR') { const s2 = e.nextElementSibling.getBoundingClientRect(); return k === 'gapL' ? { x: r.right + 2, y: r.top + r.height / 2 } : { x: s2.left - 2, y: s2.top + s2.height / 2 }; }
      if (k === 'b2') { const o = q('.ask .btn').getBoundingClientRect(), row = q('nav.chips').getBoundingClientRect(); return { x: r.left + r.width / 2, y: (row.bottom + o.top) / 2 }; }
      if (k === 'hidden' || k === 'hidden2') { const L = [...document.querySelectorAll(sel)].map(a => a.getBoundingClientRect()).filter(b => b.width && b.top > 0 && b.bottom < innerHeight); if (!L.length) return null; const b = L[k === 'hidden' ? 0 : L.length - 1]; return { x: b.left + b.width / 2, y: b.top + b.height / 2, on: document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2).tagName }; }
      if (k === 'empty') return { x: 6, y: innerHeight * 0.55 };
      return null; }, A.at).catch(() => null);
    const at = Date.now() - revAt;
    if (pt) {
      if (A.t === 'tap') { const cdp = await ctx.newCDPSession(p); try { const w = await cdp.send('Runtime.evaluate', { expression: 'window' }); const ls = (await cdp.send('DOMDebugger.getEventListeners', { objectId: w.result.objectId })).listeners.map(l => l.type).filter(t => /^(pointer|touch)/.test(t)); LS[site] = (LS[site] || new Set()); LS[site].add(ls.sort().join('+') || 'none'); } catch (e) { LS[site] = new Set(['err ' + e.message.slice(0, 40)]); } const tp = [{ x: pt.x, y: pt.y, radiusX: A.r, radiusY: A.r, force: 1, id: 1 }]; await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: tp }); await new Promise(r => setTimeout(r, 40)); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
      else if (A.t === 'click') await p.mouse.click(pt.x, pt.y);
      else if (A.t === 'hold') { await p.mouse.move(pt.x, pt.y); await p.mouse.down(); await p.waitForTimeout(A.ms); await p.mouse.up(); }
      else if (A.t === 'mod') { await p.keyboard.down(A.k); await p.mouse.click(pt.x, pt.y); await p.keyboard.up(A.k); }
      else if (A.t === 'middle') await p.mouse.click(pt.x, pt.y, { button: 'middle' });
      else if (A.t === 'rclick') { await p.mouse.click(pt.x, pt.y, { button: 'right' }); await p.waitForTimeout(150); await p.keyboard.press('Escape'); }
    }
    await p.waitForTimeout(500);
    const st = () => p.evaluate(() => { const a = document.activeElement; return { path: location.pathname + location.hash, all: !!(document.querySelector('details.all') || {}).open, menu: !!(document.querySelector('details.menu') || {}).open,
      light: (document.querySelector('button.light') || { getAttribute: () => '-' }).getAttribute('aria-pressed'), focus: a ? a.tagName.toLowerCase() + (a.getAttribute && a.getAttribute('href') ? '[' + a.getAttribute('href').slice(0, 30) + ']' : a.className ? '.' + String(a.className).split(' ')[0] : '') : '-', fv: !!(a && a.matches && a.matches(':focus-visible')), down: (window.__R || {}).down, fin: Math.round((window.__R || {}).fin || 0) }; }).catch(e => ({ err: e.message.slice(0, 50) }));
    const s1 = await st(); let fvKey = null; if (A.key && !s1.err && s1.path.startsWith(`/${PIECE}/dust`)) { await p.keyboard.press('Shift'); await p.waitForTimeout(100); fvKey = (await st()).fv; }
    await p.waitForTimeout(500); const s2 = await st();
    (res[`${name} +${d}`] = res[`${name} +${d}`] || {})[site] = { ...s2, fv: s1.fv, fvKey, tabs, at, errs: errs.length, pt: pt ? `${pt.x.toFixed(1)},${pt.y.toFixed(1)}${pt.on ? ' on ' + pt.on : ''}` : 'none' };
    await ctx.close(); } }
  let same = 0, n = 0; const S = o => o ? `${o.path} tabs ${o.tabs} all ${o.all} menu ${o.menu} light ${o.light} focus ${o.focus}${o.fv ? ':fv' : ''}${o.fvKey === null ? '' : ' key>' + (o.fvKey ? 'fv' : 'nofv')}` : '-';
  for (const [k, v] of Object.entries(res)) { const eq = S(v.m10) === S(v.m7c); n++; same += eq;
    console.log(`${eq ? 'same' : 'DIFF'}  ${SET} ${k}  pt ${v.m10 && v.m10.pt}  m10[${S(v.m10)} | at ${v.m10 && v.m10.at} down ${v.m10 && v.m10.down} fin ${v.m10 && v.m10.fin} errs ${v.m10 && v.m10.errs}]${eq ? '' : '  m7c[' + S(v.m7c) + ']'}`); }
  for (const [k, v] of Object.entries(LS)) console.log(`window pointer/touch listeners at tap time, ${k}: ${[...v].join(' | ')}`);
  console.log(`${SET}: same as M7C ${same}/${n}`); await b.close(); })();
