// Q2 probe: keep-place alignment. Does the new page's first frame sit at the kept place (chips at the same viewport y)?
// usage: node kpalign.js <outdir> <base> [devs=phone,desk]
const fs = require('fs'), path = require('path');
const L = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8d-code/tools/lib.js');
const { sleep, launch, init } = L;
const [OUT, BASE, DEVS] = [process.argv[2], process.argv[3], (process.argv[4] || 'phone,desk').split(',')];
fs.mkdirSync(OUT, { recursive: true });
const DEV = { phone: { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }, desk: { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 } };
const PAIRS = [['hemisphere', 'ember', 'dust'], ['core', 'ice', 'smoke'], ['tropos', 'haze', 'poison'], ['mantle', 'ember', 'fog']];
function probe() {
  addEventListener('pagereveal', e => { const t = e.viewTransition; window.__pr = { vt: !!t, sy: scrollY };
    if (!t) return;
    t.ready.then(() => { const A = document.getAnimations(); A.forEach(a => { a.pause(); a.currentTime = 0; });
      const q = document.querySelector('nav.chips'); window.__p = { sy: scrollY, chipTop: q ? q.getBoundingClientRect().top : null, n: A.length, names: A.map(a => (a.effect && a.effect.pseudoElement) || '?') }; },
      () => { window.__p = { failed: true }; }); }, true);
}
(async () => {
  const b = await launch();
  const res = [];
  for (const dev of DEVS) for (const [pc, from, to] of PAIRS) {
    // geometry on the start page
    const ctx0 = await b.newContext(DEV[dev]); await ctx0.addInitScript(init); const p0 = await ctx0.newPage();
    await p0.goto(`${BASE}/${pc}/${from}`, { waitUntil: 'load' }); await sleep(300);
    const g = await p0.evaluate(to => { const q = document.querySelector('nav.chips'), a = document.querySelector(`nav.chips a[data-c="${to}"]`); if (!q || !a) return null;
      return { chipsTop: q.getBoundingClientRect().top + scrollY, chipsH: q.getBoundingClientRect().height, docH: document.documentElement.scrollHeight, vh: innerHeight }; }, to);
    await ctx0.close();
    if (!g) { res.push({ dev, pc, from, to, err: 'no chips' }); continue; }
    const maxY = g.docH - g.vh;
    const lo = Math.max(0, Math.ceil(g.chipsTop + g.chipsH - g.vh + 8)), hi = Math.min(maxY, Math.floor(g.chipsTop - 8));
    const depths = [...new Set([lo, Math.round((lo + hi) / 2), hi].filter(y => y >= 0))];
    for (const depth of depths) {
      const ctx = await b.newContext(DEV[dev]); await ctx.addInitScript(init); await ctx.addInitScript(probe); const p = await ctx.newPage();
      const tag = `${dev}-${pc}-${from}-${to}-y${depth}`; const r = { dev, pc, from, to, depth, g };
      try {
        await p.goto(`${BASE}/${pc}/${from}`, { waitUntil: 'load' });
        await p.evaluate(() => Promise.race([Promise.all([...document.images].filter(i => { const r = i.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; }).map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 2500))]));
        await p.evaluate(y => scrollTo(0, y), depth); await sleep(400);
        const a = await p.evaluate(to => { const e = document.querySelector(`nav.chips a[data-c="${to}"]`).getBoundingClientRect(); return { x: e.x + e.width / 2, y: e.y + e.height / 2, chipTop: document.querySelector('nav.chips').getBoundingClientRect().top, sy: scrollY }; }, to);
        r.old = a;
        if (dev === 'desk') await p.mouse.move(a.x, a.y);
        await sleep(200);
        await p.screenshot({ path: path.join(OUT, tag + '-old.png') });
        if (dev === 'desk') await p.mouse.click(a.x, a.y, { noWaitAfter: true }); else await p.touchscreen.tap(a.x, a.y);
        await p.waitForFunction(() => window.__p, null, { timeout: 8000, polling: 'raf' }).catch(() => {});
        r.ready = await p.evaluate(() => ({ p: window.__p || null, pr: window.__pr || null, u: location.pathname })).catch(e => ({ err: String(e).slice(0, 100) }));
        if (r.ready && r.ready.p && !r.ready.p.failed) {
          await p.screenshot({ path: path.join(OUT, tag + '-t0.png') });
          await p.evaluate(() => document.getAnimations().forEach(a => { a.currentTime = 100; })); await sleep(50);
          await p.screenshot({ path: path.join(OUT, tag + '-t100.png') });
          await p.evaluate(() => document.getAnimations().forEach(a => { a.currentTime = 200; })); await sleep(50);
          await p.screenshot({ path: path.join(OUT, tag + '-t200.png') });
          await p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} }));
        }
        await sleep(900);
        await p.evaluate(() => Promise.race([Promise.all([...document.images].filter(i => { const r = i.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; }).map(i => i.decode().catch(() => {}))), new Promise(r => setTimeout(r, 2500))]));
        await sleep(200);
        await p.screenshot({ path: path.join(OUT, tag + '-final.png') });
        r.final = await p.evaluate(() => ({ u: location.pathname, sy: scrollY, chipTop: document.querySelector('nav.chips').getBoundingClientRect().top, kp: sessionStorage.getItem('earf-kp') }));
      } catch (e) { r.err = String(e).split('\n')[0].slice(0, 160); }
      res.push(r); await ctx.close();
      const pp = r.ready && r.ready.p;
      console.log(`${tag.padEnd(36)} oldChip ${r.old ? r.old.chipTop.toFixed(1) : '-'} readyChip ${pp && pp.chipTop != null ? pp.chipTop.toFixed(1) : '-'} readySy ${pp ? pp.sy : '-'} finalChip ${r.final ? r.final.chipTop.toFixed(1) : '-'} finalSy ${r.final ? r.final.sy : '-'} vt=${r.ready && r.ready.pr ? r.ready.pr.vt : '-'} anims=${pp ? pp.n : '-'} ${r.err || ''}`);
    }
  }
  await b.close();
  fs.writeFileSync(path.join(OUT, 'align.json'), JSON.stringify(res, null, 1));
})().catch(e => { console.error('FATAL', e && e.stack || e); process.exit(1); });
