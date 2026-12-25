// M9 item 2: presses while the new page fades in, against M7C (no fade). A chip switch ember > dust on Hemisphere, then
// at +D ms after reveal (M7C put at the same scroll) one press of a kind; the outcome (where it went, new tabs, what opened, what has focus) is compared.
// KINDS: chip, all, light, empty, held, ctrl, shift, middle (desktop); tap, tapoff, tapgap, menu, all (PHONE=1).
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const PH = !!process.env.PHONE, SITES = (process.env.SITES || 'm9:8821,m7c:8824').split(',').map(s => s.split(':'));
const KINDS = (process.env.KINDS || (PH ? 'tap,tapoff,tapgap,tapgapL,tapgapR,menu,all' : 'chip,all,light,empty,held,ctrl,shift,middle')).split(',');
const DELAYS = (process.env.DELAYS || '30,90,150').split(',').map(Number), REPS = +(process.env.REPS || 1), HOLD = (process.env.HOLD || '60,150').split(',').map(Number);
(async () => {
  const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: PH ? ['--force-device-scale-factor=2'] : [] });
  const res = {};
  for (const kind of KINDS) for (const d of DELAYS) for (let rep = 0; rep < REPS; rep++) for (const [name, port] of SITES) {
    const ctx = await b.newContext({ viewport: PH ? { width: 390, height: 664 } : { width: 1280, height: 720 }, hasTouch: PH });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
      addEventListener('pagereveal', e => { try { const y = sessionStorage.getItem('__sy'); if (y !== null) { sessionStorage.removeItem('__sy'); scrollTo({ top: +y, behavior: 'instant' }); } } catch (x) {} const t = e.viewTransition, t0 = performance.now(); window.__R = { vt: !!t, t0 };
        if (t) t.finished.then(() => { window.__R.fin = performance.now() - t0; }, () => { window.__R.fin = performance.now() - t0; });
        addEventListener('pointerdown', g => { if (window.__R.down == null) window.__R.down = performance.now() - t0; }, true);
        window.__E = []; ['pointerdown', 'pointerup', 'pointercancel', 'mousedown', 'mouseup', 'click', 'auxclick'].forEach(ty => addEventListener(ty, g => { window.__E.push(ty + ':' + (g.target.tagName || '?') + (g.target.getAttribute && g.target.getAttribute('href') ? g.target.getAttribute('href') : '') + ':' + (g.isTrusted ? 'T' : 'u') + ':' + Math.round(performance.now() - t0)); try { sessionStorage.setItem('__E', window.__E.join(' ')); } catch (x) {} }, true));
        if (window.__rev) window.__rev(location.pathname); }); });
    if (name === 'm9') await inject(ctx);
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    let tabs = 0; ctx.on('page', () => tabs++);
    let revAt = 0, revP = null; const rev = new Promise(r => { revP = r; }); let armed = false; await p.exposeBinding('__rev', (s, path) => { if (armed && path === '/hemisphere/dust') { revAt = Date.now(); revP(path); } });
    await p.goto(`http://127.0.0.1:${port}/hemisphere/ember`, { waitUntil: 'load' }); await p.waitForTimeout(400);
    // where to stand: the target in view (the chips for chip presses, else the target at 45% of the window)
    const sel = { all: 'details.all > summary', light: 'button.light', menu: 'details.menu > summary' }[kind] || 'nav.chips';
    // the target's place on the NEW page (dust), relative to the chips: the old page is scrolled so that, the chips kept, it lands at 45%
    let dNew = 0; if (sel !== 'nav.chips') { await p.goto(`http://127.0.0.1:${port}/hemisphere/dust`, { waitUntil: 'load' }); await p.waitForTimeout(200);
      dNew = await p.evaluate(sel => { const el = document.querySelector(sel); return el ? el.getBoundingClientRect().top - document.querySelector('nav.chips').getBoundingClientRect().top : 0; }, sel);
      await p.goto(`http://127.0.0.1:${port}/hemisphere/ember`, { waitUntil: 'load' }); await p.waitForTimeout(300); }
    await p.evaluate(dNew => { const n = document.querySelector('nav.chips'), r = n.getBoundingClientRect(); scrollTo({ top: Math.max(0, r.top + scrollY + dNew - 0.45 * innerHeight), behavior: 'instant' }); }, dNew);
    await p.waitForTimeout(250);
    // (M7C has no keep-place: it is given the same scroll at reveal, so both press on the same scene)
    if (name !== 'm9') await p.evaluate(() => sessionStorage.setItem('__sy', String(scrollY)));
    armed = true;
    await p.evaluate(() => document.querySelector('nav.chips a[href="/hemisphere/dust"]').click());
    await Promise.race([rev, new Promise(r => setTimeout(r, 4000))]);
    const wait = d - (Date.now() - revAt); if (wait > 0) await p.waitForTimeout(wait);
    // the press point, measured on the new page's layout (scroll kept, so the same spot)
    const pt = await p.evaluate(([kind, sel]) => { const q = s => document.querySelector(s), c = r => ({ x: r.left + r.width / 2, y: r.top + r.height / 2, r: [r.left, r.top, r.right, r.bottom] });
      if (['chip', 'held', 'ctrl', 'shift', 'middle', 'tap'].includes(kind)) return c(q('nav.chips a[href="/hemisphere/acid"]').getBoundingClientRect());
      if (kind === 'tapoff') { const r = q('nav.chips a[href="/hemisphere/acid"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.bottom + 3, r: [r.left, r.top, r.right, r.bottom] }; }
      if (kind === 'tapgapL' || kind === 'tapgapR') { const a = q('nav.chips a[href="/hemisphere/acid"]').getBoundingClientRect(), sib = q('nav.chips a[href="/hemisphere/acid"]').nextElementSibling.getBoundingClientRect();
        return kind === 'tapgapL' ? { x: a.right + 2, y: a.top + a.height / 2 } : { x: sib.left - 2, y: sib.top + sib.height / 2 }; }
      if (kind === 'tapgap') { const a = q('nav.chips a[href="/hemisphere/acid"]').getBoundingClientRect(), n = a.right; const sib = q('nav.chips a[href="/hemisphere/acid"]').nextElementSibling.getBoundingClientRect();
        return sib.top === a.top ? { x: (a.right + sib.left) / 2, y: a.top + a.height / 2, gap: sib.left - a.right } : { x: a.right + 3, y: a.top + a.height / 2, gap: 'wrap' }; }
      if (kind === 'empty') { const m = q('main') || document.body; return { x: 6, y: innerHeight * 0.6 }; }
      const el = q(sel); if (!el || el.hidden || !el.getClientRects().length) return null; return c(el.getBoundingClientRect()); }, [kind, sel]).catch(() => null);
    const at = Date.now() - revAt; 
    if (pt) {
      if (!PH && (kind === 'chip' || kind === 'all' || kind === 'light' || kind === 'empty')) await p.mouse.click(pt.x, pt.y);
      else if (kind === 'held') { await p.mouse.move(pt.x, pt.y); await p.mouse.down(); await p.waitForTimeout(HOLD[rep % HOLD.length]); await p.mouse.up(); }
      else if (kind === 'ctrl' || kind === 'shift') { const k = kind === 'ctrl' ? 'Control' : 'Shift'; await p.keyboard.down(k); await p.mouse.click(pt.x, pt.y); await p.keyboard.up(k); }
      else if (kind === 'middle') await p.mouse.click(pt.x, pt.y, { button: 'middle' });
      else { const cdp = await ctx.newCDPSession(p); const tp = [{ x: pt.x, y: pt.y, radiusX: 6, radiusY: 6, force: 1, id: 1 }];
        await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: tp }); await new Promise(r => setTimeout(r, 40)); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    }
    await p.waitForTimeout(1500);
    const out = await p.evaluate(() => { const a = document.activeElement, R = window.__R || {};
      return { path: location.pathname, all: !!(document.querySelector('details.all') || {}).open, menu: !!(document.querySelector('details.menu') || {}).open,
        light: (document.querySelector('button.light') || { getAttribute: () => '-' }).getAttribute('aria-pressed'),
        focus: a ? a.tagName.toLowerCase() + (a.className ? '.' + String(a.className).split(' ')[0] : '') + (a.getAttribute && a.getAttribute('href') ? '[' + a.getAttribute('href') + ']' : '') : '-',
        fv: a && a.matches ? a.matches(':focus-visible') : false, ev: sessionStorage.getItem("__E"), vt: R.vt, fin: R.fin && Math.round(R.fin), down: R.down && Math.round(R.down) }; }).catch(e => ({ err: e.message.slice(0, 60) }));
    const key = `${kind} +${d}${REPS > 1 ? ' #' + rep : ''}`; (res[key] = res[key] || {})[name] = { ...out, tabs, at, errs: errs.length, pt: !!pt };
    await ctx.close();
  }
  let same = 0, n = 0;
  for (const [k, v] of Object.entries(res)) { const s = o => o ? `${o.path} tabs ${o.tabs} all ${o.all} menu ${o.menu} light ${o.light} focus ${o.focus}${o.fv ? ':fv' : ''}` : '-';
    const eq = s(v.m9) === s(v.m7c); n++; same += eq; console.log(`${eq ? 'same' : 'DIFF'}  ${k}  m9[${s(v.m9)} | at ${v.m9 && v.m9.at} down ${v.m9 && v.m9.down} fin ${v.m9 && v.m9.fin} errs ${v.m9 && v.m9.errs}]${eq ? '' : '  m7c[' + s(v.m7c) + ']'}`); if (!eq || process.env.EV) console.log('    m9 events: ' + (v.m9 && v.m9.ev) + '\n    m7c events: ' + (v.m7c && v.m7c.ev)); }
  console.log(`same as M7C: ${same}/${n}`); await b.close();
})();
