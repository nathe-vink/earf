// item 4: a second chip press at +N ms after the new page is revealed must go on to the third colour
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const port = process.env.PORT || 8821, PH = !!process.env.PHONE;
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const res = [];
  for (const d of (process.env.DELAYS || '40,120,200,280').split(',').map(Number)) for (const sc of [0, 1]) for (let rep = 0; rep < +(process.env.REPS || 3); rep++) {
    const ctx = await b.newContext({ viewport: PH ? { width: 390, height: 844 } : { width: 1440, height: 900 }, hasTouch: PH, isMobile: PH });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', e => { if (e.viewTransition && window.__rev) window.__rev(location.pathname); }); });
    await inject(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    let pt = null, revAt = 0, fired = new Promise(r => p.exposeBinding('__rev', (s, path) => { revAt = Date.now(); r(path); }));
    await p.goto(`http://127.0.0.1:${port}/tropos/ember`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    if (sc) await p.evaluate(() => { const r = document.querySelector('nav.chips').getBoundingClientRect(); document.documentElement.style.scrollBehavior = 'auto'; scrollTo(0, Math.max(0, r.top + scrollY - 20)); });
    await p.waitForTimeout(200);
    pt = await p.evaluate(() => { const r = document.querySelector('nav.chips a[href="/tropos/acid"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, top: document.querySelector('nav.chips').getBoundingClientRect().top + scrollY }; });
    const dust = await p.evaluate(() => { const r = document.querySelector('nav.chips a[href="/tropos/dust"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
    if (PH) await p.touchscreen.tap(dust.x, dust.y); else await p.mouse.click(dust.x, dust.y);
    const path = await Promise.race([fired, new Promise(r => setTimeout(() => r(null), 3000))]);
    // on the new page the chips are at the top-of-page position: page is at scroll 0, so the acid chip is at its document position
    const y2 = pt.y + (sc ? (pt.top - 20) : 0) * 0; // same viewport spot if the new page keeps the same layout at scroll 0? computed below
    const wait = d - (Date.now() - revAt); if (wait > 0) await p.waitForTimeout(wait);
    const at = Date.now() - revAt; const q = await p.evaluate(() => { const r = document.querySelector('nav.chips a[href="/tropos/acid"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }).catch(() => null);
    const tgt = q || pt; if (PH) await p.touchscreen.tap(tgt.x, tgt.y); else await p.mouse.click(tgt.x, tgt.y);
    await p.waitForTimeout(1200); res.push([d, sc ? 'scrolled' : 'top', rep, 'revealed ' + path, 'pressed at +' + at, '->', new URL(p.url()).pathname, 'errors ' + errs.length]); await ctx.close(); }
  for (const r of res) console.log(r.join(' ')); const ok = res.filter(r => r[6] === '/tropos/acid').length; console.log('went on:', ok + '/' + res.length); await b.close(); })();
