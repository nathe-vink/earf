// pictures that can be in view while the chips row is in view: every product page, widths 320-1920, heights 568-1200
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ channel: 'chromium' }); const all = {};
  const P = ['tropos', 'mantle', 'hemisphere', 'core'], C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
  for (const w of [320, 360, 390, 414, 600, 768, 900, 901, 1024, 1280, 1440, 1920]) { const ctx = await b.newContext({ viewport: { width: w, height: 800 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); const p = await ctx.newPage();
    for (const pc of P) for (const c of C) { await p.goto(`http://127.0.0.1:8821/${pc}/${c}`, { waitUntil: 'load' });
      for (const h of [568, 800, 1200]) { await p.setViewportSize({ width: w, height: h }); await p.waitForTimeout(60);
        const r = await p.evaluate(() => { const n = document.querySelector('nav.chips').getBoundingClientRect(), ct = n.top + scrollY, cb = n.bottom + scrollY, vh = innerHeight, max = document.documentElement.scrollHeight - vh;
          const s0 = Math.max(0, ct - vh), s1 = Math.min(max, cb); const o = [];
          for (const im of document.querySelectorAll('img')) { if (/\.svg/.test(im.currentSrc || im.src)) continue; const r = im.getBoundingClientRect(); if (!r.width || !r.height) continue; const t = r.top + scrollY, bt = r.bottom + scrollY;
            if (t < s1 + vh && bt > s0) { const f = im.closest('figure,.pic,picture,div'); o.push([(im.getAttribute('src') || '').split('/').pop(), im.loading || '', !!(f && getComputedStyle(im).backgroundImage !== 'none'), getComputedStyle(im).objectFit, Math.round(t)]); } }
          return o; });
        for (const [src, ld, ph, fit, t] of r) { const k = `${pc} ${src}`; all[k] = all[k] || { ld, ph, fit, sizes: new Set(), minTop: t }; all[k].sizes.add(`${w}x${h}`); all[k].minTop = Math.min(all[k].minTop, t); } } }
    await ctx.close(); }
  for (const [k, v] of Object.entries(all).sort()) console.log(k.padEnd(48), v.ld.padEnd(5), 'placeholder', v.ph, 'fit', v.fit, 'top', v.minTop, 'sizes', v.sizes.size);
  await b.close(); })();
