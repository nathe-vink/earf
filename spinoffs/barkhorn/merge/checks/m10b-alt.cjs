// K1 alt-text check: every About-row placeholder picture (the .fig.ph pictures of the build at SRCSITE) made to fail
// (its request aborted), on all 32 product pages, desktop 1280x720 and phone 390x844 at ratio 2; the picture's box is
// shot with its ink and halo colours recorded, for m10b-alt.py. TREES=name:port,...  OUT=dir
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const fs = require('fs');
const TREES = process.env.TREES.split(',').map(s => s.split(':')), OUT = process.env.OUT, SRC = process.env.SRCSITE;
const PIECES = ['tropos', 'mantle', 'hemisphere', 'core'], COLS = ['ember', 'poison', 'haze', 'ice', 'acid', 'dust', 'fog', 'smoke'];
(async () => { fs.mkdirSync(OUT, { recursive: true }); const rec = [];
  for (const [vp, w, h, dsf] of [['desk', 1280, 720, 1], ['phone', 390, 844, 2]]) {
    const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=' + dsf] }));
    for (const [tree, port] of TREES) { const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: dsf, isMobile: dsf > 1, hasTouch: dsf > 1 });
      await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
      const p = await ctx.newPage();
      for (const pc of PIECES) for (const c of COLS) {
        const html = fs.readFileSync(`${SRC}/${pc}/${c}.html`, 'utf8');
        const srcs = [...html.matchAll(process.env.HERO ? /<figure class="fig[^"]*\bop-fig\b[^"]*"[^>]*>\s*(?:<[^>]+>\s*)*?<img[^>]*?src="([^"]+)"/g : /<figure class="fig[^"]*\bph\b[^"]*"[^>]*>\s*(?:<[^>]+>\s*)*?<img[^>]*?src="([^"]+)"/g)].map(m => m[1]);
        if (!srcs.length) continue;
        await p.unrouteAll(); await p.route(u => srcs.some(s => u.pathname === s), r => r.abort());
        await p.goto(`http://127.0.0.1:${port}/${pc}/${c}`, { waitUntil: 'load' }); await p.waitForTimeout(150);
        for (const s of srcs) {
          const r = await p.evaluate(s => { const i = [...document.images].find(x => x.getAttribute('src') === s); if (!i) return null; i.scrollIntoView({ block: i.getBoundingClientRect().height > innerHeight - 100 ? 'start' : 'center' }); if (i.getBoundingClientRect().top < 70) scrollBy(0, -70); const b = i.getBoundingClientRect(), cs = getComputedStyle(i), f = getComputedStyle(i.parentElement);
            return { x: b.left, y: b.top, w: b.width, h: b.height, ink: cs.color, halo: (f.getPropertyValue('--ground-halo') || f.getPropertyValue('--ground')).trim(), alt: i.alt.slice(0, 40), broken: i.complete && !i.naturalWidth }; }, s);
          if (!r || !r.w) { rec.push({ tree, vp, page: `${pc}/${c}`, src: s, missing: true }); continue; }
          await p.waitForTimeout(80);
          const r2 = await p.evaluate(s => { const i = [...document.images].find(x => x.getAttribute('src') === s); const b = i.getBoundingClientRect(); return { x: b.left, y: b.top, w: b.width, h: b.height }; }, s);
          const file = `${OUT}/${tree}-${vp}-${pc}-${c}-${s.split('/').pop().replace('.webp', '')}.png`;
          await p.screenshot({ path: file, clip: { x: Math.max(0, r2.x), y: Math.max(0, r2.y), width: Math.min(r2.w, w - Math.max(0, r2.x)), height: Math.min(r2.h, Math.min(220, h - Math.max(0, r2.y))) } });
          rec.push(Object.assign({ tree, vp, page: `${pc}/${c}`, src: s, file, dsf }, r)); } }
      await ctx.close(); }
    await b.close(); }
  fs.writeFileSync(`${OUT}/rec.json`, JSON.stringify(rec, null, 0)); console.log('shots', rec.filter(r => r.file).length, 'missing', rec.filter(r => r.missing).length); })();
