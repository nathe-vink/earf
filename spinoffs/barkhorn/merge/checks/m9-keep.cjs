// M9 item 1: keep the reader's place. Chip switch at several depths; chips' viewport top on the old page (at the press),
// on the new page at reveal (first rAF), at ready, and at rest. Cache on. PHONE=1: 390x664 touch at a real ratio 2.
// HEAD=file injects a head script; KEY=Enter presses Enter on the focused chip; RM=1 reduced motion.
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const port = process.env.PORT || 8821, PH = !!process.env.PHONE;
const PIECES = (process.env.PIECES || 'tropos/ember>tropos/dust,mantle/ember>mantle/acid,hemisphere/ember>hemisphere/dust,core/ember>core/dust').split(',');
(async () => {
  const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: PH ? ['--force-device-scale-factor=2'] : [] });
  const rows = [];
  for (const pr of PIECES) for (const frac of (process.env.FRACS || '0.85,0.5,0.1').split(',').map(Number)) {
    const [from, to] = pr.split('>');
    const ctx = await b.newContext({ viewport: PH ? { width: 390, height: 664 } : { width: 1280, height: 720 }, hasTouch: PH, reducedMotion: process.env.RM ? 'reduce' : 'no-preference' });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
      window.__m = {}; const top = () => { const n = document.querySelector('nav.chips'); return n ? n.getBoundingClientRect().top : null; };
      addEventListener('pagereveal', e => { const t = e.viewTransition; window.__m.vt = !!t; queueMicrotask(() => { window.__m.rev = top(); window.__m.sy = scrollY; });
        requestAnimationFrame(() => { window.__m.raf = top(); }); if (t) t.ready.then(() => { window.__m.ready = top(); }, () => { window.__m.ready = 'rej'; }); }); });
    await inject(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(`http://127.0.0.1:${port}/${from}`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    const old = await p.evaluate(([to, frac]) => { const n = document.querySelector('nav.chips'); const dt = n.getBoundingClientRect().top + scrollY;
      scrollTo({ top: Math.max(0, dt - frac * innerHeight), behavior: 'instant' }); return null; }, [to, frac]);
    await p.waitForTimeout(250);
    const o = await p.evaluate(to => { const a = document.querySelector(`nav.chips a[href="/${to}"]`), r = a.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, top: document.querySelector('nav.chips').getBoundingClientRect().top, sy: scrollY }; }, to);
    if (process.env.KEY) { await p.focus(`nav.chips a[href="/${to}"]`); await p.keyboard.press('Enter'); }
    else if (PH) await p.touchscreen.tap(o.x, o.y); else await p.mouse.click(o.x, o.y);
    await p.waitForURL(`**/${to}`); await p.waitForTimeout(900);
    const m = await p.evaluate(() => ({ ...window.__m, rest: document.querySelector('nav.chips').getBoundingClientRect().top, sy2: scrollY, mh: document.documentElement.style.minHeight }));
    const d = v => typeof v === 'number' ? (v - o.top).toFixed(2) : String(v);
    rows.push([from, '>', to, 'frac', frac, 'old top', o.top.toFixed(2), 'old sy', o.sy, 'vt', m.vt, 'dRaf', d(m.raf), 'dReady', d(m.ready), 'dRest', d(m.rest), 'new sy', m.sy2, 'errs', errs.length]);
    await ctx.close();
  }
  for (const r of rows) console.log(r.join(' '));
  const bad = rows.filter(r => [12, 14, 16].some(i => r[i] !== 'undefined' && Math.abs(+r[i]) > 0.01)); console.log("off by >0.01px:", bad.length + '/' + rows.length);
  await b.close();
})();
