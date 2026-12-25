// call the page's ta() at rest at given points (phone 390x664 ratio 2): what it returns
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ channel: 'chromium', args: ['--force-device-scale-factor=2'] });
  const ctx = await b.newContext({ viewport: { width: 390, height: +(process.env.VH || 664) }, deviceScaleFactor: 2, hasTouch: true });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage(); await p.goto('http://127.0.0.1:' + (process.env.PORT || 8851) + (process.env.PG || '/hemisphere/dust'), { waitUntil: 'load' }); await p.waitForTimeout(500);
  console.log(await p.evaluate(() => ({ ow: outerWidth, iw: innerWidth, oh: outerHeight, ih: innerHeight, dpr: devicePixelRatio, ua: navigator.userAgentData && navigator.userAgentData.platform })));
  const r = await p.evaluate((sy) => { scrollTo({ top: sy, behavior: 'instant' }); const c = document.querySelector('nav.chips a[href$="/acid"]').getBoundingClientRect(); const sm = document.querySelector('nav.chips a[href$="/smoke"]').getBoundingClientRect(), o = document.querySelector('.ask .btn').getBoundingClientRect(), row = document.querySelector('nav.chips').getBoundingClientRect();
    const pts = { below3: [c.left + c.width / 2, c.bottom + 3, 12], gapL: [c.right + 2, c.top + c.height / 2, 12], b2r12: [sm.left + sm.width / 2, (row.bottom + o.top) / 2, 24], b2r20: [sm.left + sm.width / 2, (row.bottom + o.top) / 2, 40] };
    const out = {}; for (const [k, [x, y, w]] of Object.entries(pts)) { const t0 = performance.now(); let a; try { a = ta(x, y, w, w); } catch (e) { a = 'ERR ' + e.message; } out[k] = [x.toFixed(2), y.toFixed(2), a === null ? 'null' : a === 0 ? '0 (no click)' : typeof a === 'string' ? a : (a[0].closest('a,button,summary') || a[0]).outerHTML.slice(0, 60) + ' @' + a[1] + ',' + a[2], (performance.now() - t0).toFixed(1) + 'ms']; } return out; }, +(process.env.SY || 158));
  console.log(JSON.stringify(r, null, 1)); await b.close(); })();
