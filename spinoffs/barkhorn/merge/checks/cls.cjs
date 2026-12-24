// layout shift on load, Core phone pages: the old build (8174) against the new (8821); and the new page with no scripts
const { chromium } = require('playwright'); const A = require('./serve.cjs')(process.argv[2], 8174); const out = process.argv[3];
(async () => { const b = await chromium.launch(); const res = [];
  for (const [tag, base] of [['M6', 'http://localhost:8174'], ['M7', 'http://127.0.0.1:8821']]) for (const c of ['ember', 'fog', 'smoke']) for (const w of [390, 360]) {
    const ctx = await b.newContext({ viewport: { width: w, height: 800 }, deviceScaleFactor: 1 }); await ctx.addInitScript(() => { window.__cls = 0; new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true }); try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await ctx.newPage(); await p.goto(`${base}/core/${c}`, { waitUntil: 'load' }); await p.waitForTimeout(1500);
    res.push([tag, c, w, +(await p.evaluate(() => window.__cls)).toFixed(4)]); await ctx.close(); }
  console.log(JSON.stringify(res));
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, javaScriptEnabled: false }); const p = await ctx.newPage();
  for (const c of ['fog', 'smoke']) { await p.goto(`http://127.0.0.1:8821/core/${c}`, { waitUntil: 'load' }); await p.waitForTimeout(500);
    console.log('no JS', c, JSON.stringify(await p.evaluate(() => { const l = document.querySelector('.fig.sw .light'); const cs = getComputedStyle(l); return { hidden: l.hidden, display: cs.display, visibility: cs.visibility, focusable: l.tabIndex, inA11y: cs.visibility !== 'hidden' }; })));
    await p.screenshot({ path: `${out}/m7-core-${c}-390-noscript.png` }); }
  await b.close(); A.close(); })();
