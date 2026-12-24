// node cmp.cjs <refDir> <mineDir> <out> : every mockup page against its new address, full page, at rest, 1440x900 and 390x844
const { chromium } = require('playwright'); const fs = require('fs'); const { execFileSync } = require('child_process');
const A = require('./serve.cjs')(process.argv[2], 8141), B = require('./serve.cjs')(process.argv[3], 8142); const out = process.argv[4]; fs.mkdirSync(out, { recursive: true });
const P = ['tropos', 'mantle', 'hemisphere', 'core'], C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'], DEF = { tropos: 'dust', mantle: 'dust', hemisphere: 'ice', core: 'dust' };
const pairs = [['/', '/']].concat(...P.map(p => C.map(c => [`/${p}-${c}.html`, `/${p}/${c}`])), P.map(p => [`/${p}.html`, `/${p}/${DEF[p]}`]));
const only = process.argv[5] ? new RegExp(process.argv[5]) : null;
(async () => { const b = await chromium.launch(); const res = [];
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const pg = await ctx.newPage(); const errs = []; pg.on('pageerror', e => errs.push(e.message));
    const shot = async (url, f) => { await pg.goto(url, { waitUntil: 'load' });
      await pg.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); }
        document.querySelectorAll('img[loading=lazy]').forEach(i => { i.loading = 'eager'; }); await Promise.race([Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))), new Promise(r => setTimeout(r, 8000))]); await Promise.all([...document.images].map(i => i.decode ? i.decode().catch(() => {}) : 0)); scrollTo(0, 0); await document.fonts.ready; });
      await pg.mouse.move(0, h - 1); await pg.waitForTimeout(400); await pg.screenshot({ path: f, fullPage: true }); };
    for (const [ra, rb] of pairs) { if (only && !only.test(rb)) continue;
      const n = (rb === '/' ? 'home' : rb.slice(1).replace('/', '-')) + '-' + w, fa = `${out}/${n}-a.png`, fb = `${out}/${n}-b.png`;
      await shot(`http://localhost:8141${ra}`, fa); await shot(`http://localhost:8142${rb}`, fb);
      const ae = require('child_process').spawnSync('compare', ['-metric', 'AE', fa, fb, `${out}/${n}-d.png`]).stderr.toString();
      const sz = execFileSync('identify', ['-format', '%wx%h ', fa, fb]).toString().trim();
      res.push([n, ae.trim(), sz]); console.log(n, ae.trim(), sz);
      if (ae.trim() === '0') { fs.unlinkSync(fa); fs.unlinkSync(fb); fs.unlinkSync(`${out}/${n}-d.png`); } }
    console.log('errors', w, JSON.stringify([...new Set(errs)])); await ctx.close(); }
  fs.writeFileSync(`${out}/result.json`, JSON.stringify(res)); await b.close(); A.close(); B.close(); })();
