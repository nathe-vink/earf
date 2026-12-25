// M10 F9: a desktop press between the old page's pageswap and the new page's reveal. Listeners at document start on
// every document log pointerdown/mousedown/mouseup/click (target, time) with pageswap and pagereveal; the press is a
// mouse click on the LIGHT button's spot at +D ms after the chip's click (pageswap comes about 8 ms after it). M10 (cross-document transition) against M7C (none).
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const rows = [];
  for (const [site, port] of [['m10', +(process.env.PORT || 8821)], ['m7c', 8824]]) for (const d of (process.env.DELAYS || '0,10,20,30').split(',').map(Number)) for (let rep = 0; rep < +(process.env.REPS || 2); rep++) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} const L = x => { try { const a = JSON.parse(sessionStorage.getItem('__L') || '[]'); a.push(x); sessionStorage.setItem('__L', JSON.stringify(a)); } catch (e) {} };
      const doc = location.pathname.split('/').pop(); ['pointerdown', 'mousedown', 'mouseup', 'click'].forEach(t => addEventListener(t, e => L(`${Date.now() % 100000} ${doc} ${t} ${e.target.tagName}${e.target.className ? '.' + String(e.target.className).split(' ')[0] : ''}`), true));
      addEventListener('pageswap', () => { L(`${Date.now() % 100000} ${doc} pageswap`); if (window.__sw) window.__sw(); }); addEventListener('pagereveal', e => L(`${Date.now() % 100000} ${doc} pagereveal vt=${!!e.viewTransition}`)); });
    if (site === 'm10') await inject(ctx);
    const p = await ctx.newPage(); let swapped = null; const sw = new Promise(r => { swapped = r; }); await p.exposeBinding('__sw', () => swapped());
    await p.goto(`http://127.0.0.1:${port}/hemisphere/ember`, { waitUntil: 'load' }); await p.waitForTimeout(400);
    await p.evaluate(() => { const n = document.querySelector('button.light'); n.scrollIntoView({ block: 'end' }); }); await p.waitForTimeout(300);
    const lt = await p.evaluate(() => { const r = document.querySelector('button.light').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
    await p.evaluate(() => sessionStorage.setItem('__L', '[]'));
    const ch = await p.evaluate(() => { const r = document.querySelector('nav.chips a[href="/hemisphere/dust"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
    await p.mouse.click(ch.x, ch.y); if (d) await p.waitForTimeout(d);
    await p.mouse.click(lt.x, lt.y); await p.waitForTimeout(1200);
    const L = await p.evaluate(() => JSON.parse(sessionStorage.getItem('__L') || '[]')), light = await p.evaluate(() => document.querySelector('button.light') && document.querySelector('button.light').getAttribute('aria-pressed'));
    rows.push(`${site} +${d} #${rep}: ${L.join(' | ')}  => LIGHT ${light}`); await ctx.close(); }
  console.log(rows.join('\n')); await b.close(); })();
