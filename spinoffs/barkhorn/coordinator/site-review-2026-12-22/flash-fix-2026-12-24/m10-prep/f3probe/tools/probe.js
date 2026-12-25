// f3probe quick probes (no video). geo: pictures in view at each case's kept place (V0, target colour at S).
// pause: does the hold pause the new layer? A chip switch (desktop core ice->fog at 300) on the given base; prints the
// page timeline (reveal, holdOn/holdOff, ready + new-root animation state, finished) and the opacity samples.
// usage: node probe.js geo <base> <outjson> [headed]   |   node probe.js pause <base> <tag> <warm|cold> [headed]
const { chromium } = require('playwright');
const fs = require('fs');
const { launchOpts } = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8c-critic/tools/real.js');
const init = require('./inst.js');
const [MODE, BASE, A3, A4, A5] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const CASES = require('./cases.json');
const DEV = { d: { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 }, p: { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } };
(async () => {
  const headed = MODE === 'geo' ? A4 === 'headed' : A5 === 'headed';
  const b = await chromium.launch(launchOpts({ headed, display: ':965', extraArgs: ['--force-device-scale-factor=2', '--window-position=0,0'] }));
  if (MODE === 'geo') {
    const out = {};
    for (const [name, c] of Object.entries(CASES)) {
      const ctx = await b.newContext(DEV[c.dev]); await ctx.addInitScript(init);
      const p = await ctx.newPage();
      await p.goto(`${BASE}/${c.piece}/${c.to}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
      await p.evaluate(y => scrollTo(0, y), c.S); await sleep(1200);
      const g = await p.evaluate(() => {
        const imgs = [...document.images].map((i, k) => ({ k, b: i.getBoundingClientRect(), i })).filter(o => o.b.width > 0 && o.b.height > 0 && o.b.bottom > 0 && o.b.top < innerHeight && o.b.right > 0 && o.b.left < innerWidth)
          .map(o => ({ k: o.k, src: (o.i.currentSrc || o.i.src).split('/').pop(), lz: o.i.getAttribute('loading'), dec: o.i.getAttribute('decoding'), r: [o.b.left, o.b.top, o.b.right, o.b.bottom].map(v => Math.round(v * 100) / 100),
            bg: getComputedStyle(o.i).backgroundColor, pbg: getComputedStyle(o.i.parentElement).backgroundColor, c: o.i.complete }));
        const n = document.querySelector('nav.chips').getBoundingClientRect();
        return { sy: scrollY, chipsTop: n.top, docH: document.documentElement.scrollHeight, bodyBg: getComputedStyle(document.body).backgroundColor, imgs };
      });
      out[name] = Object.assign({}, c, g);
      console.log(name, c.dev, c.piece, c.to, 'S', c.S, 'sy', g.sy, 'chipsTop', g.chipsTop.toFixed(2), 'body', g.bodyBg);
      for (const i of g.imgs) console.log('   ', i.k, i.src, i.lz, i.dec, JSON.stringify(i.r), 'bg', i.bg, 'parent', i.pbg);
      await ctx.close();
    }
    fs.writeFileSync(A3, JSON.stringify(out, null, 1));
  } else {
    const TAG = A3, WARM = A4 === 'warm';
    const ctx = await b.newContext(DEV.d); await ctx.addInitScript(init);
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
    const cdp = await ctx.newCDPSession(p);
    if (WARM) { await p.goto(`${BASE}/core/fog`, { waitUntil: 'load' }); await p.evaluate(() => scrollTo(0, 300)); await sleep(800); }
    await p.goto(`${BASE}/core/ice`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    await p.evaluate(() => scrollTo(0, 300)); await sleep(800);
    if (!WARM) { await cdp.send('Network.enable'); await cdp.send('Network.setCacheDisabled', { cacheDisabled: true }); }
    await p.evaluate(() => sessionStorage.setItem('__f3', '[]'));
    const bb = await p.locator('nav.chips a[data-c="fog"] i').boundingBox();
    const t0 = Date.now();
    await p.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.mouse.down(); await sleep(40); await p.mouse.up();
    await p.waitForURL(u => u.pathname === '/core/fog'); await sleep(1500);
    const log = await p.evaluate(() => JSON.parse(sessionStorage.getItem('__f3') || '[]'));
    const rv = log.find(e => e.ev === 'pagereveal' && e.p === '/core/fog'); const T = rv ? rv.t : t0;
    for (const e of log) { if (e.ev === 'samples') continue; console.log(TAG, (e.t - T).toFixed(1).padStart(7), e.p, e.ev, JSON.stringify(Object.assign({}, e, { p: undefined, t: undefined, ev: undefined })).slice(0, 300)); }
    const s = log.find(e => e.ev === 'samples');
    if (s) console.log(TAG, 'samples [ms from reveal, opacity, playState, currentTime, vt-wait, sy, chipsTop, loaded/inview]:\n' + s.S.slice(0, 40).map(x => '   ' + [(x[0] - T).toFixed(1), x[1], x[2], x[3], x[4], x[5], x[6], x[7]].join(' ')).join('\n'));
    console.log(TAG, 'errs', errs.length, errs.join(' | ').slice(0, 300), 'cls', await p.evaluate(() => document.documentElement.className + '|' + document.documentElement.getAttribute('style')));
  }
  await b.close();
})().catch(e => { console.error('ERR', e && e.stack || e); process.exit(1); });
