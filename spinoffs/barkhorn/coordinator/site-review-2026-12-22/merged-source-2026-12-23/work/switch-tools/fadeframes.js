// Frames of the cross-fade, for fadecheck.py. Each page: at rest (lit), then the switch pressed; the fade (the twin's
// opacity transition, as the browser made it) is paused as soon as it exists and stepped through its 300 ms in 20 ms
// steps, a screenshot at each; then let run to its end and shot at rest (unlit); then the same back to lit. The knob's
// own transition runs freely (its box is left out of the comparison). Also records layout shifts over the whole visit.
// node fadeframes.js <base url> <outdir> <w>x<h> <page,page,...>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [base, out, vp, list] = process.argv.slice(2);
const [W, H] = vp.split('x').map(Number);
fs.mkdirSync(out, { recursive: true });
const STEPS = Array.from({ length: 16 }, (_, i) => i * 20);
(async () => {
  const browser = await chromium.launch();
  const meta = [];
  for (const page of list.split(',')) {
    const phone = W < 600;
    const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, isMobile: phone, hasTouch: phone });
    await ctx.addInitScript(() => {
      window.__shifts = [];
      try { new PerformanceObserver(l => l.getEntries().forEach(e => window.__shifts.push({ v: e.value, t: e.startTime, input: e.hadRecentInput }))).observe({ type: 'layout-shift', buffered: true }); } catch (e) {}
    });
    const p = await ctx.newPage();
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(`${base}/${page}.html`, { waitUntil: 'load' });
    await p.waitForFunction(() => !!document.querySelector('.fig.sw img.sw-alt'), null, { timeout: 8000 });
    await p.waitForTimeout(400);
    const rects = await p.evaluate(() => {
      const R = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
      const fig = document.querySelector('.fig.sw');
      return { fig: R(fig), img: R(fig.querySelector('img')), btn: R(fig.querySelector('.light')), fn: R(fig.querySelector('.fn')) };
    });
    const tag = `${page}-${W}x${H}`;
    const shot = name => p.screenshot({ path: path.join(out, `${tag}-${name}.png`) });
    const m = { page, vp, tag, rects, dirs: [] };
    await shot('rest-on');
    for (const dir of ['off', 'on']) {
      await p.evaluate(() => {
        const fig = document.querySelector('.fig.sw'), twin = fig.querySelector('img.sw-alt');
        window.__fade = null;
        const mo = new MutationObserver(() => {
          getComputedStyle(twin).opacity;                 // the style is brought up to date: the transition exists now
          const a = document.getAnimations().find(x => x.transitionProperty === 'opacity' && x.effect && x.effect.target === twin);
          if (a) { a.pause(); a.currentTime = 0; window.__fade = a; }
          mo.disconnect();
        });
        mo.observe(fig, { attributes: true, attributeFilter: ['class'] });
      });
      if (phone) await p.tap('.fig.sw .light'); else await p.click('.fig.sw .light');
      await p.waitForFunction(() => !!window.__fade, null, { timeout: 5000 });
      await p.waitForTimeout(500);                          // the knob's own 300 ms ends
      const timing = await p.evaluate(() => { const t = window.__fade.effect.getComputedTiming(); return { duration: t.duration, easing: window.__fade.effect.getTiming().easing, from: getComputedStyle(document.querySelector('.fig.sw img.sw-alt')).opacity }; });
      const ops = [];
      for (const t of STEPS) {
        await p.evaluate(t => new Promise(ok => { window.__fade.currentTime = t; requestAnimationFrame(() => requestAnimationFrame(ok)); }), t);
        ops.push(+(await p.evaluate(() => getComputedStyle(document.querySelector('.fig.sw img.sw-alt')).opacity)));
        await shot(`${dir}-${String(t).padStart(3, '0')}`);
      }
      await p.evaluate(() => new Promise(ok => { const a = window.__fade; a.finished.then(() => ok()); a.play(); }));
      await p.waitForTimeout(400);
      await shot(`rest-${dir}`);
      m.dirs.push({ dir, timing, steps: STEPS, opacity: ops, pressed: await p.evaluate(() => document.querySelector('.fig.sw .light').getAttribute('aria-pressed')) });
    }
    m.shifts = await p.evaluate(() => window.__shifts);
    m.errs = errs;
    meta.push(m);
    await ctx.close();
    process.stdout.write('.');
  }
  await browser.close();
  fs.writeFileSync(path.join(out, `meta-${W}x${H}.json`), JSON.stringify(meta, null, 1));
  console.log(' done', meta.length);
})().catch(e => { console.error(e); process.exit(1); });
