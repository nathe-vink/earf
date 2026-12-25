// how far from a control's edge does Chromium's touch adjustment still reach, per radius (CDP touch), at rest
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ channel: 'chromium', args: ['--force-device-scale-factor=2'] });
  const ctx = await b.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: +(process.env.DSF || 2), hasTouch: true });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('click', e => { window.__hit = e.target.closest('summary,a,button') ? 'Y' : 'n'; e.preventDefault(); e.stopImmediatePropagation(); }, true); });
  const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
  await p.goto('http://127.0.0.1:8821/core/ember', { waitUntil: 'load' }); await p.waitForTimeout(300);
  const r = await p.evaluate(() => { const s = document.querySelector('details.all > summary'); s.scrollIntoView({ block: 'center' }); const r = s.getBoundingClientRect(); return { r: [r.left, r.top, r.right, r.bottom], dpr: devicePixelRatio }; });
  console.log('summary', r.r.map(v => v.toFixed(2)).join(','), 'dpr', r.dpr);
  for (const [rad, d0, d1] of (process.env.SET ? JSON.parse(process.env.SET) : [])) { let last = null; const row = [];
    const ds = []; for (let d = d0; d <= d1 + 1e-9; d += 0.125) { ds.push(d); await p.evaluate(() => { window.__hit = null; }); const SIDE = process.env.SIDE || 'R'; const x = SIDE === 'R' ? r.r[2] + d : SIDE === 'L' ? r.r[0] - d : (r.r[0] + r.r[2]) / 2, y = SIDE === 'T' ? r.r[1] - d : SIDE === 'B' ? r.r[3] + d : (r.r[1] + r.r[3]) / 2;
      await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, radiusX: rad, radiusY: rad, id: 1 }] }); await new Promise(q => setTimeout(q, 30)); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
      await p.waitForTimeout(80); const h = await p.evaluate(() => window.__hit); row.push(h || '-'); await p.waitForTimeout(300); }
    console.log('radius', rad, 'from', d0, 'step 1/8:', row.join('')); }
  await b.close(); })();
