// M10 F1: Chromium's own touch adjustment at rest (no transition) as the oracle for ta() (Blink's algorithm in the page).
// Each tap: ta() is run in the page for the touch point and contact (several variants), then a real CDP touch with that
// radius is sent and the click's target recorded (prevented, so nothing changes). Output: JSON lines.
// VP=390x664 OUT=file [PORT] [SEED] [PIECES] [TA=path to ta.js, else read from the page's head script]
const { chromium } = require('playwright'); const fs = require('fs');
const [VW, VH] = (process.env.VP || '390x664').split('x').map(Number), OUT = process.env.OUT, port = process.env.PORT || 8821;
const PIECES = (process.env.PIECES || 'tropos,mantle,hemisphere,core').split(','), COLORS = (process.env.COLORS || 'ember,ice').split(',');
const RADII = (process.env.RADII || '3,6,10,12,16,20').split(',').map(Number), NU = +(process.env.NU || 3), NE = +(process.env.NE || 3);
const VARS = JSON.parse(process.env.VARS || '[{},{"fl":1},{"ti":1},{"fl":1,"ti":1}]');
let seed = +(process.env.SEED || 1); const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const TA = process.env.TA ? fs.readFileSync(process.env.TA, 'utf8') : null;
(async () => {
  const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: ['--force-device-scale-factor=2'] });
  const ctx = await b.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: 2, hasTouch: true });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
    addEventListener('click', e => { if (!window.__arm) return; const t = e.target; window.__hit = { t, x: e.clientX, y: e.clientY }; e.preventDefault(); e.stopImmediatePropagation(); }, true);
    addEventListener('auxclick', e => { e.preventDefault(); e.stopImmediatePropagation(); }, true); addEventListener('contextmenu', e => e.preventDefault(), true); });
  const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p); const out = fs.createWriteStream(OUT); let n = 0;
  for (const piece of PIECES) for (const col of COLORS) {
    await p.goto(`http://127.0.0.1:${port}/${piece}/${col}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(400);
    // ta(): from the file, or from the page's own head script
    await p.evaluate(src => { if (src) { window.__ta = new Function(src + ';return ta')(); } else { const h = [...document.scripts].map(s => s.textContent).find(t => t.includes('function ta(')); const a = h.indexOf('function ta('); let depth = 0, i = h.indexOf('{', a); for (; i < h.length; i++) { if (h[i] === '{') depth++; else if (h[i] === '}' && !--depth) break; } window.__ta = new Function(h.slice(a, i + 1) + ';return ta')(); }
      window.__ta.D = 1; window.__ta.X = 'details.menu'; }, TA);
    const geo = await p.evaluate(() => { const n = document.querySelector('nav.chips'); return { chips: n.getBoundingClientRect().top + scrollY, max: document.documentElement.scrollHeight - innerHeight }; });
    for (const [mode, sy] of [['top', 0], ['chips', Math.max(0, geo.chips - 8)], ['mid', Math.round(geo.max * 0.45)], ['deep', Math.round(geo.max * 0.85)]]) {
      await p.evaluate(y => scrollTo({ top: y, behavior: 'instant' }), sy); await p.waitForTimeout(250);
      for (const rad of RADII) {
        const pts = []; for (let i = 0; i < NU; i++) pts.push(['u', 2 + rnd() * (VW - 4), 2 + rnd() * (VH - 4)]);
        const ctrls = await p.evaluate(() => { const Q = 'a[href],button,summary,label,input,select,textarea,[tabindex]'; const o = [];
          for (const e of document.querySelectorAll(Q)) { const r = e.getBoundingClientRect(); if (!r.width || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
            const h = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2))); if (h && (h === e || e.contains(h))) o.push([r.left, r.top, r.right, r.bottom]); } return o; });
        for (let i = 0; i < NE && ctrls.length; i++) { const r = ctrls[Math.floor(rnd() * ctrls.length)], side = Math.floor(rnd() * 4), d = rnd() * 24, t = rnd();
          let x = side === 0 ? r[0] - d : side === 1 ? r[2] + d : r[0] + t * (r[2] - r[0]), y = side === 2 ? r[1] - d : side === 3 ? r[3] + d : r[1] + t * (r[3] - r[1]);
          x = Math.min(VW - 1, Math.max(1, x)); y = Math.min(VH - 1, Math.max(1, y)); pts.push(['e', x, y]); }
        for (const [kind, x0, y0] of pts) {
          const x = Math.round(x0 * 4) / 4, y = Math.round(y0 * 4) / 4;   // quarter px, as touch points come
          const emu = await p.evaluate(([x, y, rad, V]) => { const Q = 'a[href],button,summary,label,input,select,textarea,[tabindex]';
            const D = el => { if (!el) return 'none'; const a = el.closest ? el.closest(Q) : null; return a ? a.tagName + (a.getAttribute('href') ? '[' + a.getAttribute('href') + ']' : '') + (a.className ? '.' + String(a.className).split(' ')[0] : '') + (a.dataset && a.dataset.c ? ':' + a.dataset.c : '') : 'none'; };
            const raw = D(document.elementFromPoint(x, y)); window.__arm = 1; window.__hit = null; window.__D = D;
            return { raw, v: V.map(v => { const t0 = performance.now(); const r = window.__ta(x, y, 2 * rad, 2 * rad, v); return { r: r === 0 ? "none" : r ? D(r[0]) : "noadj", amb: r === 0, ms: +(performance.now() - t0).toFixed(1) }; }) }; }, [x, y, rad, VARS]);
          const tp = [{ x, y, radiusX: rad, radiusY: rad, force: 1, id: 1 }];
          await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: tp }); await new Promise(r => setTimeout(r, 30)); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
          let hit = null; for (let w = 0; w < 25 && !hit; w++) { await new Promise(r => setTimeout(r, 20)); hit = await p.evaluate(() => window.__hit ? { d: window.__D(window.__hit.t), x: window.__hit.x, y: window.__hit.y } : null); }
          await p.evaluate(() => { window.__arm = 0; }); const sy2 = await p.evaluate(() => scrollY);
          const rec = { vp: `${VW}x${VH}`, piece, col, mode, sy, sy2, rad, kind, x, y, raw: emu.raw, oracle: hit ? hit.d : 'noclick', ox: hit && hit.x, oy: hit && hit.y, v: emu.v };
          out.write(JSON.stringify(rec) + '\n'); n++;
          if (sy2 !== sy) { await p.evaluate(y => scrollTo({ top: y, behavior: 'instant' }), sy); await p.waitForTimeout(150); }
          await p.waitForTimeout(320); } } } }
  out.end(); console.log('taps', n); await b.close(); })();
