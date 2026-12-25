// M9 item 4: the pointer moves while the switch commits (Chromium then drops the incoming transition). The new page
// must still land in place on its first frame: chips' viewport top logged on every frame; vt says if the fade ran.
// MODE: move30 (one move 30 ms after the release), glide (moves every 8 ms for 400 ms), still.
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const port = process.env.PORT || 8821, REPS = +(process.env.REPS || 4);
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const sum = {};
  for (const mode of (process.env.MODES || 'still,move30,glide').split(',')) for (const pr of ['tropos/ember>tropos/dust', 'hemisphere/ember>hemisphere/dust']) for (let rep = 0; rep < REPS; rep++) {
    const [from, to] = pr.split('>'); const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__f = [];
      addEventListener('pagereveal', e => { const t0 = performance.now(); window.__vt = !!e.viewTransition; const tick = () => { const n = document.querySelector('nav.chips');
        window.__f.push([Math.round(performance.now() - t0), n ? +n.getBoundingClientRect().top.toFixed(2) : null]); if (performance.now() - t0 < 3000) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }); });
    await inject(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    if (process.env.NET) { const cdp = await ctx.newCDPSession(p); await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 0.75e6 / 8 }); }
    await p.goto(`http://127.0.0.1:${port}/${from}`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    await p.evaluate(() => { const n = document.querySelector('nav.chips'); scrollTo({ top: n.getBoundingClientRect().top + scrollY - 0.2 * innerHeight, behavior: 'instant' }); }); await p.waitForTimeout(250);
    const o = await p.evaluate(to => { const a = document.querySelector(`nav.chips a[href="/${to}"]`).getBoundingClientRect(); return { x: a.left + a.width / 2, y: a.top + a.height / 2, top: +document.querySelector('nav.chips').getBoundingClientRect().top.toFixed(2) }; }, to);
    await p.mouse.move(o.x, o.y); await p.mouse.down(); await p.mouse.up();
    if (mode === 'move30') { await p.waitForTimeout(30); await p.mouse.move(o.x + 40, o.y + 25); }
    if (mode === 'glide') for (let i = 0; i < (process.env.NET ? 120 : 50); i++) { await p.mouse.move(o.x + i * 4, o.y + i * 2); await p.waitForTimeout(8); }
    await p.waitForURL('**/' + to, { timeout: 20000 }); await p.waitForTimeout(process.env.NET ? 4000 : 1000);
    const f = await p.evaluate(() => window.__f), vt = await p.evaluate(() => window.__vt);
    const off = f.filter(x => x[1] === null || Math.abs(x[1] - o.top) > 0.01).length;
    const k = mode; sum[k] = sum[k] || { runs: 0, vt: 0, offFrames: 0, errs: 0 }; sum[k].runs++; sum[k].vt += vt ? 1 : 0; sum[k].offFrames += off; sum[k].errs += errs.length; if (errs.length) console.log('  errors in', mode, pr, rep, JSON.stringify(errs).slice(0, 400));
    await ctx.close(); }
  for (const [k, v] of Object.entries(sum)) console.log(`${k}: runs ${v.runs}, fade ran ${v.vt}, frames with the chips off their old spot ${v.offFrames}, errors ${v.errs}`);
  await b.close(); })();
