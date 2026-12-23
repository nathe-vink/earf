// The header's turn across the pages of one visit (one tab, so one sessionStorage), and the visits without the opening.
// node multipage.js <base url> <out.json>
// Each step: the page, whether the opening played, the header's state per drawn frame (the sampler), and for a turning
// header the pose against the clock the opening left (frame = floor((ms since 1970 - zero) * 30 / 1000) mod 40).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [base, out] = process.argv.slice(2);
const SAMPLER = path.join(__dirname, '..', 'tools', 'sampler.js');
const monoJ = bp => { const m = /([\d.]+)% ([\d.]+)%/.exec(bp || ''); return m ? Math.round(+m[2] * 3 / 100) * 10 + Math.round(+m[1] * 9 / 100) : null; };
async function look(page, label, ms = 2000) {
  await page.waitForTimeout(ms);
  const r = await page.evaluate(() => ({ url: location.pathname, cls: document.documentElement.className, rec: window.__rec,
    ss: (() => { try { return { opened: sessionStorage.getItem('earf-opened'), turn: sessionStorage.getItem('earf-turn') }; } catch (e) { return null; } })(),
    nav: (performance.getEntriesByType('navigation')[0] || {}).type, paint: (performance.getEntriesByType('paint').find(p => p.name === 'first-paint') || {}).startTime,
    sheets: performance.getEntriesByType('resource').filter(e => /spin\.webp|globe-frames/.test(e.name)).map(e => e.name.replace(location.origin, '')) }));
  const S = r.rec.s, zero = +(r.ss && r.ss.turn) || 0;
  const opening = S.some(s => s.fl);
  const turning = S.filter(s => s.brand && s.brand.includes('spinning') && s.spin && s.spin.vis === 'visible' && s.tg && s.tg.vis !== 'hidden');
  const res = { label, url: r.url, nav: r.nav, opening, first_paint_ms: r.paint && +r.paint.toFixed(1), ss: r.ss, sheets: r.sheets, frames: S.length,
    turning_frames: turning.length, first_turning_ms: turning.length ? +turning[0].ts.toFixed(1) : null, brand: S.length ? S[S.length - 1].brand : null };
  if (turning.length > 2) {
    const js = turning.map(s => monoJ(s.spin.bp));
    let mism = 0, maxoff = 0;
    turning.forEach((s, i) => { const want = ((Math.floor((r.rec.origin + s.ts - zero) * 30 / 1000) % 40) + 40) % 40; const off = ((js[i] - want) % 40 + 40) % 40;
      const d = Math.min(off, 40 - off); if (d) mism++; maxoff = Math.max(maxoff, d); });
    let un = [js[0]];
    for (let i = 1; i < js.length; i++) { let st = ((js[i] - js[i - 1]) % 40 + 40) % 40; if (st > 20) st -= 40; un.push(un[i - 1] + st); }
    const t = turning.map(s => s.ts);
    res.pace_fps = +((un[un.length - 1] - un[0]) / ((t[t.length - 1] - t[0]) / 1000)).toFixed(2);
    res.pose_vs_clock = { frames: turning.length, off_by_one_or_more: mism, max_off: maxoff };
    res.steps = { backward: un.slice(1).filter((u, i) => u < un[i]).length, over_two: un.slice(1).filter((u, i) => u - un[i] > 2).length };
  }
  console.log(JSON.stringify(res));
  return res;
}
(async () => {
  const browser = await chromium.launch();
  const all = {};
  const ctxOf = async o => { const c = await browser.newContext(Object.assign({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }, o || {}));
    await c.addInitScript({ path: SAMPLER }); return c; };
  // 1. a visit that starts at the home: the opening, then other pages by their links, home again, a reload, one more page
  {
    const ctx = await ctxOf(); const page = await ctx.newPage(); const steps = [];
    await page.goto(base + '/', { waitUntil: 'load' }); steps.push(await look(page, 'home, first page of the visit', 5000));
    await Promise.all([page.waitForNavigation(), page.click('body > header.top nav.main a[href^="tropos"]')]); steps.push(await look(page, 'Tropos by the header link (white on Ember)'));
    await Promise.all([page.waitForNavigation(), page.goto(base + '/mantle-dust.html')]); steps.push(await look(page, 'Mantle in Dust (ink header)'));
    await Promise.all([page.waitForNavigation(), page.click('body > header.top a.brand')]); steps.push(await look(page, 'home again by the logo'));
    await page.reload({ waitUntil: 'load' }); steps.push(await look(page, 'home, reloaded'));
    await Promise.all([page.waitForNavigation(), page.goto(base + '/core-fog.html')]); steps.push(await look(page, 'Core in Fog after the reload'));
    all.visit_from_home = steps; await ctx.close();
  }
  // 2. a visit that starts at a product page, then the home by the logo
  {
    const ctx = await ctxOf(); const page = await ctx.newPage(); const steps = [];
    await page.goto(base + '/hemisphere-ice.html', { waitUntil: 'load' }); steps.push(await look(page, 'Hemisphere in Ice, first page of the visit'));
    await Promise.all([page.waitForNavigation(), page.click('body > header.top a.brand')]); steps.push(await look(page, 'home by the logo', 3000));
    all.visit_from_product = steps; await ctx.close();
  }
  // 3. reduced motion, and a phone
  for (const [k, o] of [['reduced_motion', { reducedMotion: 'reduce' }], ['phone_390', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }]]) {
    const ctx = await ctxOf(o); const page = await ctx.newPage(); const steps = [];
    await page.goto(base + '/', { waitUntil: 'load' }); steps.push(await look(page, 'home', 3000));
    await Promise.all([page.waitForNavigation(), page.goto(base + '/tropos-ember.html')]); steps.push(await look(page, 'Tropos in Ember'));
    all[k] = steps; await ctx.close();
  }
  fs.writeFileSync(out, JSON.stringify(all, null, 1));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
