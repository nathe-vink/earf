// the Core switch clears the lamp and the caption: under the button's box (with 6 px around it), the picture without the
// button must be its plain ground; and the button must not touch the caption. Lit and unlit, eight colors, four sizes.
const { chromium } = require('playwright'); const fs = require('fs'); const OUT = process.argv[2]; fs.mkdirSync(OUT, { recursive: true });
const C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
(async () => { const b = await chromium.launch(); const out = [];
  for (const [w, h, notch] of [[1440, 900], [390, 844], [320, 640], [844, 390, 44], [390, 844, 44]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await ctx.newPage();
    if (notch) await p.route('**/assets/site.css*', async r => { const res = await r.fetch(); await r.fulfill({ response: res, body: (await res.text()).replace(/env\(safe-area-inset-(left|right), 0px\)/g, notch + 'px') }); });
    for (const c of C) { await p.goto(`http://127.0.0.1:8821/core/${c}`, { waitUntil: 'load' }); await p.waitForTimeout(2000);
      for (const state of ['on', 'off']) {
        if (state === 'off') { await p.click('.fig.sw .light'); await p.waitForTimeout(500); }
        const g = await p.evaluate(() => { const f = document.querySelector('.op-fig'); f.scrollIntoView(); const r = e => { const b = e.getBoundingClientRect(); return { x: b.left, y: b.top + scrollY, w: b.width, h: b.height }; };
          return { light: r(f.querySelector('.light')), cap: r(f.querySelector('.fn')), img: r(f.querySelector('img')), vw: innerWidth }; });
        await p.addStyleTag({ content: '.light{visibility:hidden!important}' });
        const I = g.img, L0 = g.light, ix0 = Math.max(I.x, L0.x - 6), iy0 = Math.max(I.y, L0.y - 6), ix1 = Math.min(I.x + I.w, L0.x + L0.w + 6), iy1 = Math.min(I.y + I.h, L0.y + L0.h + 6);
        const pad = 6, L = g.light, clip = (ix1 > ix0 && iy1 > iy0) ? { x: ix0, y: iy0, width: ix1 - ix0, height: iy1 - iy0 } : { x: Math.max(0, L.x - pad), y: Math.max(0, L.y - pad), width: Math.min(g.vw, L.x + L.w + pad) - Math.max(0, L.x - pad), height: L.h + 2 * pad };
        const tag = `${w}x${h}${notch ? 'n' + notch : ''}-${c}-${state}`;
        await p.screenshot({ path: `${OUT}/${tag}.png`, clip, fullPage: true });
        const off = tag;
        const capGap = Math.max(g.cap.x - (L.x + L.w), L.x - (g.cap.x + g.cap.w), g.cap.y - (L.y + L.h), L.y - (g.cap.y + g.cap.h));
        const inPic = !(L.x + L.w <= g.img.x || L.x >= g.img.x + g.img.w || L.y + L.h <= g.img.y || L.y >= g.img.y + g.img.h);   // (now: the button over the picture at all)
        await p.evaluate(() => document.querySelectorAll('style').forEach(s => { if (s.textContent.includes('.light{visibility')) s.remove(); }));
        out.push({ size: `${w}x${h}${notch ? ' notch ' + notch : ''}`, c, state, notPlainPx: off, capGapPx: Math.round(capGap), inPicture: inPic, rightMargin: Math.round(g.img.x + g.img.w - (L.x + L.w)) }); } }
    await ctx.close(); }
  fs.writeFileSync(`${OUT}/runs.json`, JSON.stringify(out)); const bad = out.filter(r => r.capGapPx < 0);
  console.log(JSON.stringify(out.filter((r, i) => i % 2 === 0).map(r => [r.size, r.c, r.notPlainPx, r.capGapPx, r.rightMargin])));
  console.log('runs', out.length, 'failing', bad.length, JSON.stringify(bad.slice(0, 8))); await b.close(); })();
