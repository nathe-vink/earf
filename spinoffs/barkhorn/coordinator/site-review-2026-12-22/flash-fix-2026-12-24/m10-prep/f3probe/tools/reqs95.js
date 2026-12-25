// f3probe (f): first visits (no keep record) make the same requests in every variant. Each of the 32 product pages,
// desktop 1280x720 and phone 390x664 (ratio 2, touch), in a fresh context per page: goto, load, +900 ms; the requested
// URLs (path + resource type, sorted) and every error (pageerror, console error, unhandled rejection via the page log).
// Also the html class/style and the loading/decoding attributes of every picture after load (V2 must not flip them).
// usage: node reqs95.js <outjson> <name=base> ...
const { chromium } = require('playwright');
const fs = require('fs');
const { launchOpts } = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8c-critic/tools/real.js');
const init = require('./inst.js');
const [OUTJ, ...TREES] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const PIECES = ['tropos', 'mantle', 'hemisphere', 'core'], COLS = ['acid', 'dust', 'ember', 'fog', 'haze', 'ice', 'poison', 'smoke'];
const DEV = { d: { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 }, p: { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } };
(async () => {
  const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=2'] }));
  const out = {};
  for (const tv of TREES) {
    const [name, base] = tv.split('=');
    for (const dn of ['d', 'p']) for (const pc of PIECES) for (const c of COLS) {
      const ctx = await b.newContext(DEV[dn]); await ctx.addInitScript(init);
      const p = await ctx.newPage(); const errs = [], reqs = [];
      p.on('pageerror', e => errs.push(String(e).slice(0, 160)));
      p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 160)); });
      p.on('request', r => reqs.push(r.url().replace(base, '') + ' ' + r.resourceType()));
      await p.goto(`${base}/${pc}/${c}`, { waitUntil: 'load' }); await sleep(900);
      const st = await p.evaluate(() => ({ cls: document.documentElement.className, hs: document.documentElement.getAttribute('style'),
        imgs: [...document.images].map(i => (i.getAttribute('loading') || '-') + '/' + (i.getAttribute('decoding') || '-')).join(','),
        log: JSON.parse(sessionStorage.getItem('__f3') || '[]').filter(e => ['rej', 'error'].includes(e.ev)) }));
      out[`${name}|${dn}|${pc}/${c}`] = { reqs: reqs.sort(), errs: errs.concat(st.log.map(e => e.ev + ': ' + (e.r || e.m))), cls: st.cls, hs: st.hs, imgs: st.imgs };
      await ctx.close();
    }
    console.log(name, 'done', Object.keys(out).filter(k => k.startsWith(name + '|')).length, 'pages');
  }
  fs.writeFileSync(OUTJ, JSON.stringify(out, null, 1));
  await b.close();
})().catch(e => { console.error('ERR', e && e.stack || e); process.exit(1); });
