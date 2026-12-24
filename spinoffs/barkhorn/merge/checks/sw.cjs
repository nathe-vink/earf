// the light switch on the eight /hemisphere/<color> pages at 1440x900 and 390x844: click, tap, Space, Enter each flip it;
// the twin is requested only after the load event; the fade is 0.3 s (0 s under reduced motion); no script errors;
// pages without a pair show no switch
const { chromium } = require('playwright'); const base = 'http://127.0.0.1:8821';
const PR = process.argv[2] || 'hemisphere';
const C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
(async () => { const b = await chromium.launch(); const out = []; let bad = 0;
  const state = p => p.evaluate(() => { const btn = document.querySelector('.fig.sw .light'), fig = btn && btn.closest('.fig'), tw = fig && fig.querySelector('img.sw-alt');
    if (!btn) return null; const r = btn.getBoundingClientRect();
    return { pressed: btn.getAttribute('aria-pressed'), alt: fig.classList.contains('alt'), twinOp: tw ? getComputedStyle(tw).opacity : null, w: Math.round(r.width), h: Math.round(r.height), hidden: btn.hidden,
      fade: tw ? getComputedStyle(tw).transitionDuration : null }; });
  for (const [w, h, touch] of [[1440, 900, false], [390, 844, true]]) {
    for (const rm of ['no-preference', 'reduce']) {
      const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, hasTouch: touch, isMobile: touch, reducedMotion: rm });
      for (const c of C) { const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
        await p.goto(`${base}/${PR}/${c}`, { waitUntil: 'load' }); await p.waitForTimeout(2200);
        const timing = await p.evaluate(() => { const nav = performance.getEntriesByType('navigation')[0]; const tw = performance.getEntriesByType('resource').find(e => /-unlit\.webp/.test(e.name));
          return { loadEnd: nav.loadEventEnd, twinStart: tw ? tw.startTime : null, twin: tw ? tw.name.replace(location.origin, '') : null }; });
        const r = { w, rm, page: `/${PR}/${c}`, twin: timing.twin, twinAfterLoad: timing.twinStart !== null && timing.twinStart >= timing.loadEnd, start: await state(p), flips: {} };
        const flip = async (how) => { const before = (await state(p)).pressed;
          if (how === 'click') await p.click('.fig.sw .light'); else if (how === 'tap') await p.tap('.fig.sw .light');
          else { await p.focus('.fig.sw .light'); await p.keyboard.press(how); }
          await p.waitForTimeout(450); const s = await state(p); return { from: before, to: s.pressed, alt: s.alt, twinOp: s.twinOp, ok: s.pressed !== before && s.alt === (s.pressed === 'false') }; };
        for (const how of (touch ? ['tap', 'click', 'Space', 'Enter'] : ['click', 'Space', 'Enter', 'click'])) r.flips[how] = await flip(how);
        r.fade = (await state(p)).fade; r.errors = errs;
        const ok = r.twinAfterLoad && r.start && !r.start.hidden && r.start.pressed === 'true' && r.start.w >= 44 && r.start.h >= 44 && Object.values(r.flips).every(f => f.ok)
          && !errs.length && r.fade === (rm === 'reduce' ? '0s' : '0.3s');
        if (!ok) bad++; r.ok = ok; out.push(r); console.log(JSON.stringify(r)); await p.close(); }
      await ctx.close(); } }
  // pages without a pair: no switch
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage(); const none = [];
  for (const path of ['/', '/contact', '/nope', ...['tropos', 'mantle'].flatMap(x => C.map(c => `/${x}/${c}`))]) {
    await p.goto(base + path, { waitUntil: 'load' }); const n = await p.evaluate(() => document.querySelectorAll('.light, .fig.sw').length); if (n) none.push(path + ':' + n); }
  console.log('pages without a pair that show a switch:', JSON.stringify(none), '| pages checked', 3 + 16);
  console.log('switch pages failing:', bad, 'of', out.length); await b.close(); })();
