// the first picture failing: its alt text against what is painted behind it, every product page at 1440 and 390.
// The pictures are blocked; the box is shot with the alt text in its ink, then with the text made transparent; the
// pixels that differ are the text (and the broken-image icon); contrast = ink against the median of the second shot there
const { chromium } = require('playwright'); const fs = require('fs'); const out = process.argv[2]; const port = process.argv[3] || 8821; fs.mkdirSync(out, { recursive: true });
const P = ['tropos', 'mantle', 'hemisphere', 'core'], C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
(async () => { const b = await chromium.launch(); const rows = [];
  for (const [w, h] of [[1440, 900], [390, 844]]) { const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    await ctx.route(/\/img\/.*\.(webp|jpg|png)(\?|$)/, r => r.abort());
    const p = await ctx.newPage();
    for (const pr of P) for (const c of C) { await p.goto(`http://127.0.0.1:${port}/${pr}/${c}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
      const box = await p.evaluate(() => { const i = document.querySelector('.op-fig > img:first-child'); i.scrollIntoView({ block: 'start' }); const r = i.getBoundingClientRect();
        return { x: Math.max(0, r.left), y: Math.max(0, r.top), w: Math.min(innerWidth, r.right) - Math.max(0, r.left), h: Math.min(innerHeight, r.bottom) - Math.max(0, r.top), ink: getComputedStyle(i).color }; });
      const clip = { x: box.x, y: box.y, width: Math.floor(box.w), height: Math.floor(Math.min(box.h, 400)) };
      const tag = `${pr}-${c}-${w}`; await p.screenshot({ path: `${out}/${tag}-a.png`, clip });
      await p.addStyleTag({ content: '.op-fig > img:first-child { color: transparent !important; }' }); await p.waitForTimeout(50);
      await p.screenshot({ path: `${out}/${tag}-b.png`, clip }); rows.push({ tag, ink: box.ink }); }
    await ctx.close(); }
  fs.writeFileSync(`${out}/rows.json`, JSON.stringify(rows)); await b.close(); })();
