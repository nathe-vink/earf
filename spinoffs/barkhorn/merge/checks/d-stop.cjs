// item 2: stop the chip navigation right after pageswap; the page must be left unmoved
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const port = process.env.PORT || 8821;
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const res = [];
  for (const W of [{ width: 1440, height: 900 }, { width: 390, height: 844 }]) for (const mode of ['sync', 't0', 't8', 'cdp0', 'cdp8', 't16', 't20']) {
    const ctx = await b.newContext({ viewport: W }); await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    await inject(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    const cdp = await ctx.newCDPSession(p); let fired = 0;
    await p.exposeBinding('__swapped', async () => { fired = 1; if (mode.startsWith('cdp')) { const n = +mode.slice(3); if (n) await new Promise(r => setTimeout(r, n)); await cdp.send('Page.stopLoading'); } });
    await p.goto(`http://127.0.0.1:${port}/tropos/ember`, { waitUntil: 'load' }); await p.waitForTimeout(300); await p.evaluate(() => scrollTo(0, 700)); await p.waitForTimeout(200);
    await p.evaluate(mode => addEventListener('pageswap', () => { if (mode === 'sync') window.stop(); else if (mode[0] === 't') setTimeout(() => window.stop(), +mode.slice(1)); else window.__swapped(); }), mode);
    await p.click('nav.chips a[href="/tropos/dust"]'); await p.waitForTimeout(900);
    const st = await p.evaluate(() => ({ url: location.pathname, y: scrollY, tf: document.body.style.transform, oa: document.documentElement.style.overflowAnchor + '|' + document.body.style.overflowAnchor })).catch(e => ({ err: e.message }));
    res.push([W.width, mode, JSON.stringify(st), errs.length]); await ctx.close(); }
  for (const r of res) console.log(r.join('  ')); await b.close(); })();
