// K1 at rest against M8D: full-page shots of 38 routes at desktop 1280x720 and phone 390x844 (ratio 2) after load, fonts
// and every picture decoded; k1-rest.py counts differing pixels. TREES=name:port,... OUT=dir
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const fs = require('fs');
const TREES = process.env.TREES.split(',').map(s => s.split(':')), OUT = process.env.OUT; fs.mkdirSync(OUT, { recursive: true });
const R = ['/', '/tropos', '/mantle', '/lighting', '/contact', '/nope'].concat(...['tropos', 'mantle', 'hemisphere', 'core'].map(p => ['ember', 'poison', 'haze', 'ice', 'acid', 'dust', 'fog', 'smoke'].map(c => `/${p}/${c}`)));
(async () => { for (const [vp, w, h, dsf] of [['desk', 1280, 720, 1], ['phone', 390, 844, 2]]) { const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=' + dsf] }));
  for (const [t, port] of TREES) { const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dsf, isMobile: dsf > 1, hasTouch: dsf > 1, reducedMotion: 'reduce' });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); const p = await ctx.newPage();
    for (const r of R) { await p.goto(`http://127.0.0.1:${port}${r}`, { waitUntil: 'load' });
      await p.evaluate(async () => { await document.fonts.ready; for (const i of document.images) { i.loading = 'eager'; } for (let y = 0; y < document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 15)); } scrollTo(0, 0); await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
      await p.waitForTimeout(400); await p.screenshot({ path: `${OUT}/${t}-${vp}${r.replace(/\//g, '_')}.png`, fullPage: true, animations: 'disabled' }); }
    await ctx.close(); } await b.close(); } })();
