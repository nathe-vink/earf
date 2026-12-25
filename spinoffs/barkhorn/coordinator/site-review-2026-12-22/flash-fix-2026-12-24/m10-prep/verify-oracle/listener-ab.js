// verify-oracle: A/B, one variable: a window pointerdown listener (as the oracle's recorder installs) or a passive touchstart one.
// Clicks are recorded by a window click listener only (click/mousedown listeners are present in every variant).
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const { launchOpts } = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8c-critic/tools/real.js');
const V = __dirname, M9 = 'http://127.0.0.1:' + process.argv[2], CAL = 'http://127.0.0.1:' + process.argv[3];
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function tap(s, x, y, r) { await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, radiusX: r, radiusY: r, force: 1, id: 8 }] }); await sleep(30); await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
function rec(v) { window.__r = { ck: null }; addEventListener('click', e => { const t = e.composedPath()[0], c = t && t.closest && t.closest('a[href],button,summary'); window.__r.ck = c ? (c.getAttribute('data-c') || c.id || c.className) : 'no-ctl:' + t.tagName; e.preventDefault(); e.stopImmediatePropagation(); }, true); addEventListener('mousedown', e => e.preventDefault(), true);
  if (v === 'pointerdown') addEventListener('pointerdown', () => {}, true); if (v === 'touchstart-passive') addEventListener('touchstart', () => {}, { capture: true, passive: true }); }
async function ctxOf(b) { const ctx = await b.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); const p = await ctx.newPage(), s = await ctx.newCDPSession(p); return { ctx, p, s }; }
(async () => {
  const b = await chromium.launch(launchOpts({ headed: false, extraArgs: ['--force-device-scale-factor=2'] }));
  let kids = ''; try { kids = require('child_process').execSync('pgrep -P ' + process.pid).toString().trim().split(/\s+/).join(','); } catch (e) {}
  fs.appendFileSync(path.join(V, 'pids.txt'), process.pid + ' node listener-ab.js (browser children: ' + kids + '; closed by the script)\n');
  const out = [];
  try {
    for (const v of ['none', 'pointerdown', 'touchstart-passive', 'none', 'pointerdown']) {
      for (const r of [3, 6, 12]) {
        const { ctx, p, s } = await ctxOf(b);
        await p.goto(CAL + '/', { waitUntil: 'load' }); await p.evaluate(rec, v); await sleep(200);
        let lo = 0, hi = 24;
        for (let k = 0; k < 11; k++) { const d = (lo + hi) / 2; await p.evaluate(() => { window.__r.ck = null; }); await tap(s, 100 - d, 315, r); await sleep(110); const ck = await p.evaluate(() => window.__r.ck); if (ck === 'b') lo = d; else hi = d; }
        out.push({ test: 'reach', listener: v, r, lastHit: lo, firstMiss: hi }); console.log('reach r' + r, ('listener=' + v).padEnd(30), 'last hit d', lo.toFixed(3), 'first miss', hi.toFixed(3));
        await ctx.close();
      }
      for (const [page, gy] of [['/hemisphere/ice', 658.625], ['/core/ice', 652.25]]) {
        const { ctx, p, s } = await ctxOf(b);
        await p.goto('about:blank'); await p.goto(M9 + page, { waitUntil: 'load' });
        await p.evaluate(async () => { await document.fonts.ready; for (let i = 0; i < 40 && !document.querySelector('.fig.sw img.sw-alt'); i++) await new Promise(r => setTimeout(r, 100)); await new Promise(r => setTimeout(r, 600)); });
        await p.evaluate(rec, v); await p.evaluate(() => scrollTo(0, 158)); await sleep(300);
        await tap(s, 329.25, gy, 12); await sleep(400);
        const ck = await p.evaluate(() => window.__r.ck);
        out.push({ test: 'gap r12', listener: v, page, click: ck || 'NO CLICK' }); console.log('gap r12', page.padEnd(16), ('listener=' + v).padEnd(30), '->', ck || 'NO CLICK');
        await ctx.close();
      }
    }
  } finally { await b.close(); }
  fs.writeFileSync(path.join(V, 'listener-ab-results.json'), JSON.stringify(out, null, 1));
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
