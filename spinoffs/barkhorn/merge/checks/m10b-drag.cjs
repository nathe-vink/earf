// M10b2: mouse drags and presses in the fade against M7C, headed (Xvfb) with the gate's flags (real.js). A chip switch
// Hemisphere Ember > Dust with the chips 40% down; at reveal + D ms a CDP mouse press at A, moves to B, release at B.
// M7C gets the same scene (its new page put at the same scroll). Compared: address, LIGHT, focus, the contextmenu
// event's link. No pointer or touch listener of ours (contextmenu and pagereveal only).
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const SITES = (process.env.SITES || 'm10b:8871,m7c:8824').split(',').map(s => s.split(':')), DELAYS = (process.env.DELAYS || '40,120').split(',').map(Number);
const CASES = [
  ['picture-to-LIGHT', 'pic', 'light', 'drag'], ['chip-to-next-chip', 'acid', 'poison', 'drag'], ['text-to-chip', 'text', 'acid', 'drag'],
  ['3px-drag-on-chip', 'acid', 'acid+3', 'drag'],   ['6px-drag-on-chip', 'acid', 'acid+6', 'drag'], ['gap-to-chip', 'gap', 'poison', 'drag'], ['beside-LIGHT-to-LIGHT', 'nearlight', 'light', 'drag'], ['right-click-chip', 'acid', 'acid', 'right'], ['LIGHT-press-focus', 'light', 'light', 'drag'],
];
(async () => {
  const b = await chromium.launch(launchOpts({ headed: true, display: process.env.DISPLAY, extraArgs: ['--window-size=1300,900'] })); const res = {};
  for (const [name, A, B, kind] of CASES) for (const d of DELAYS) for (const [site, port] of SITES) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
      addEventListener('contextmenu', e => { const a = e.target.closest && e.target.closest('a[href]'); window.__cm = a ? a.getAttribute('href') : 'page:' + e.target.tagName; e.preventDefault(); }, true);
      addEventListener('pagereveal', e => { window.__rv = { vt: !!e.viewTransition }; try { const y = sessionStorage.getItem('__sy'); if (y !== null) { sessionStorage.removeItem('__sy'); scrollTo({ top: +y, behavior: 'instant' }); } } catch (x) {} }); });
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p); const errs = []; p.on('pageerror', e => errs.push(e.message));
    const U = s => `http://127.0.0.1:${port}/hemisphere/${s}`;
    await p.goto(U('dust'), { waitUntil: 'load' }); await p.goto(U('ember'), { waitUntil: 'load' }); await sleep(300);
    await p.evaluate(() => { const n = document.querySelector('nav.chips'); scrollTo({ top: n.getBoundingClientRect().top + scrollY - 0.4 * innerHeight, behavior: 'instant' }); }); await sleep(250);
    if (site === 'm7c') await p.evaluate(() => sessionStorage.setItem('__sy', String(scrollY)));
    const c = await p.evaluate(() => { const r = document.querySelector('nav.chips a[href="/hemisphere/dust"]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
    await cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: c[0], y: c[1] }); await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: c[0], y: c[1], button: 'left', buttons: 1, clickCount: 1 }); await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: c[0], y: c[1], button: 'left', buttons: 0, clickCount: 1 });
    for (let i = 0; i < 200 && !(await p.evaluate(() => location.pathname === '/hemisphere/dust' && !!window.__rv).catch(() => false)); i++) await sleep(5);
    await sleep(d);
    const pt = await p.evaluate(([A, B]) => { const q = s => document.querySelector(s), ctr = r => [r.left + r.width / 2, r.top + r.height / 2];
      const L = q('button.light').getBoundingClientRect();
      const P = s => { if (s === 'pic') return [L.left - 80, L.top + L.height / 2]; if (s === 'light') return ctr(L); if (s === 'nearlight') return [L.left - 3, L.top + L.height / 2]; if (s === 'gap') { const r = q('nav.chips a[href="/hemisphere/acid"]').getBoundingClientRect(); return [r.right + 4, r.top + r.height / 2]; }
        if (s === 'text') { let best = null; const ch = q('nav.chips').getBoundingClientRect(); for (const e of document.querySelectorAll('p, h1, h2, h3')) { const r = e.getBoundingClientRect(); if (!r.width || r.top < 0 || r.bottom > innerHeight || !e.textContent.trim()) continue; const d = Math.abs(r.top - ch.top); if (!best || d < best[0]) best = [d, r]; } return best ? [best[1].left + 10, best[1].top + best[1].height / 2] : null; }
        const [k, off] = s.split('+'); const r = q(`nav.chips a[href="/hemisphere/${k}"]`).getBoundingClientRect(); const v = ctr(r); if (off) v[0] += +off; return v; };
      return { a: P(A), b: P(B), light: q('button.light').getAttribute('aria-pressed'), onA: (() => { const e = document.elementFromPoint(...P(A)); return e ? e.tagName + '.' + e.className : null; })() }; }, [A, B]);
    const btn = kind === 'right' ? 'right' : 'left', bs = kind === 'right' ? 2 : 1;
    await cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: pt.a[0], y: pt.a[1] });
    await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: pt.a[0], y: pt.a[1], button: btn, buttons: bs, clickCount: 1 });
    for (let k = 1; k <= 6; k++) { await sleep(15); await cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: pt.a[0] + (pt.b[0] - pt.a[0]) * k / 6, y: pt.a[1] + (pt.b[1] - pt.a[1]) * k / 6, button: btn, buttons: bs }); }
    await sleep(30); await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: pt.b[0], y: pt.b[1], button: btn, buttons: 0, clickCount: 1 });
    if (kind === 'right') { await sleep(100); await p.keyboard.press('Escape'); }
    await sleep(900);
    const st = await p.evaluate(() => { const a = document.activeElement; return { path: location.pathname, light: document.querySelector('button.light').getAttribute('aria-pressed'), focus: a ? a.tagName.toLowerCase() + (a.getAttribute('href') ? '[' + a.getAttribute('href') + ']' : a.className ? '.' + String(a.className).split(' ')[0] : '') : '-', cm: window.__cm || '-', vt: window.__rv && window.__rv.vt }; }).catch(e => ({ err: e.message.slice(0, 60) }));
    (res[`${name} +${d}`] = res[`${name} +${d}`] || {})[site] = Object.assign(st, { errs: errs.length, onA: pt.onA });
    await ctx.close(); }
  const S = o => o ? `${o.path} light ${o.light} focus ${o.focus} menu ${o.cm}` : '-'; let same = 0, n = 0;
  for (const [k, v] of Object.entries(res)) { const eq = S(v.m10b) === S(v.m7c); n++; same += eq; console.log(`${eq ? 'same' : 'DIFF'}  ${k}  m10b[${S(v.m10b)} pressed on ${v.m10b && v.m10b.onA} vt ${v.m10b && v.m10b.vt} errs ${v.m10b && v.m10b.errs}]${eq ? '' : '  m7c[' + S(v.m7c) + ']'}`); }
  console.log(`drags and presses: same as M7C ${same}/${n}`); await b.close(); })();
