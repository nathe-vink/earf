// forced colors, pictures blocked: the failed picture's box on two sites, pixel for pixel; and its computed text-shadow
const { chromium } = require('playwright'); const { execFileSync } = require('child_process'); const fs = require('fs'); const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const P = ['tropos', 'mantle', 'hemisphere', 'core'], C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
(async () => { const b = await chromium.launch(); const rows = [];
  for (const [w, h] of [[1440, 900], [390, 844]]) { const ctx = await b.newContext({ viewport: { width: w, height: h }, forcedColors: 'active', colorScheme: 'light' });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    await ctx.route(/\/img\/.*\.(webp|jpg|png)(\?|$)/, r => r.abort()); const p = await ctx.newPage();
    for (const pr of P) for (const c of C) { const s = {};
      for (const port of [8822, 8821]) { await p.goto(`http://127.0.0.1:${port}/${pr}/${c}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(120);
        s[port] = await p.evaluate(() => { const i = document.querySelector('.op-fig > img:first-child'); return { ts: getComputedStyle(i).textShadow, col: getComputedStyle(i).color }; });
        await p.screenshot({ path: `${out}/${pr}-${c}-${w}-${port}.png` }); }
      const d = execFileSync('sh', ['-c', `compare -metric AE ${out}/${pr}-${c}-${w}-8822.png ${out}/${pr}-${c}-${w}-8821.png null: 2>&1 || true`]).toString().trim();
      rows.push([`${pr}-${c}-${w}`, d, s[8822].ts, s[8821].ts, s[8821].col]); } await ctx.close(); }
  const bad = rows.filter(r => r[1] !== '0'); console.log('cases', rows.length, 'differ', bad.length, bad.slice(0, 5)); console.log('text-shadow under forced colors (M8c):', [...new Set(rows.map(r => r[3]))], 'colour', [...new Set(rows.map(r => r[4]))]);
  await b.close(); })();
