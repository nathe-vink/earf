// every page at eight sizes: sideways scroll, broken images (every picture asked for), console errors
const { chromium } = require('playwright'); const base = 'http://127.0.0.1:8821';
const C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
const pages = ['/', '/contact', '/nope-not-here', ...['tropos', 'mantle', 'hemisphere', 'core'].flatMap(p => C.map(c => `/${p}/${c}`))];
const sizes = [[360, 740], [390, 844], [768, 1024], [844, 390], [900, 1200], [1024, 768], [1280, 800], [1440, 900]];
(async () => { const b = await chromium.launch(); let loads = 0, side = [], broken = [], errs = [];
  for (const [w, h] of sizes) { const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await ctx.newPage(); let cur = '';
    p.on('pageerror', e => errs.push(`${w}x${h} ${cur} ${e.message}`));
    p.on('console', m => { if (m.type() === 'error' && !(cur === '/nope-not-here' && /404/.test(m.text()))) errs.push(`${w}x${h} ${cur} ${m.text()}`); });
    for (const path of pages) { cur = path; await p.goto(base + path, { waitUntil: 'load' }); loads++;
      const r = await p.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach(i => { i.loading = 'eager'; });
        await Promise.race([Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))), new Promise(r => setTimeout(r, 8000))]);
        return { over: document.documentElement.scrollWidth - innerWidth, broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.currentSrc || i.src) }; });
      if (r.over > 0) side.push(`${w}x${h} ${path} +${r.over}`); r.broken.forEach(x => broken.push(`${w}x${h} ${path} ${x}`)); }
    await ctx.close(); }
  console.log(JSON.stringify({ loads, sideways: side, broken, errors: errs })); await b.close(); })();
