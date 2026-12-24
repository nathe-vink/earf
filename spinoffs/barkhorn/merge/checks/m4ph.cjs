const { chromium } = require('playwright'); const out = process.argv[2]; const port = process.argv[3] || 8823;
(async () => { const b = await chromium.launch(); const res = [];
  for (const w of [320, 360, 369, 370, 390, 430, 768, 900]) for (const c of ['ember', 'fog', 'smoke']) {
    const ctx = await b.newContext({ viewport: { width: w, height: 800 }, deviceScaleFactor: 1, hasTouch: true });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); const p = await ctx.newPage();
    await p.goto(`http://127.0.0.1:${port}/core/${c}`, { waitUntil: 'load' }); await p.waitForTimeout(400);
    const r = await p.evaluate(() => { const f = document.querySelector('.op-fig'), L = f.querySelector('.light'), C = f.querySelector('.fn'); const rb = e => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
      const lh = parseFloat(getComputedStyle(C).lineHeight); const pad = parseFloat(getComputedStyle(C).paddingTop) + parseFloat(getComputedStyle(C).paddingBottom);
      const words = L.querySelector('.light-name').getBoundingClientRect(), first = document.createRange(); first.selectNodeContents(C); const fr = first.getClientRects()[0];
      return { light: rb(L), cap: rb(C), capLines: Math.round((C.getBoundingClientRect().height - pad) / lh), wordsTop: Math.round(words.top), capFirstLineTop: Math.round(fr.top), blk: getComputedStyle(L).backgroundColor === getComputedStyle(C).backgroundColor }; });
    res.push([w, c, r]); console.log(w, c, JSON.stringify(r));
    if ((c === 'fog' || c === 'smoke') && (w === 320 || w === 360)) { await p.evaluate(() => scrollTo(0, 0)); await p.screenshot({ path: `${out}/m4-core-${c}-${w}.png` }); }
    if (c === 'ember' && w === 390) { await p.focus('.fig.sw .light'); await p.keyboard.press('Shift+Tab'); await p.keyboard.press('Tab'); await p.waitForTimeout(200); await p.screenshot({ path: `${out}/m4-core-ember-390-switch-focused.png` }); }
    await ctx.close(); }
  await b.close(); })();
