// Keyboard focus on every chip, as b-chips' focus.js takes it (Tab from the line above the picker, so :focus-visible is
// the real keyboard ring), on all eight colors' Hemisphere and Tropos pages, desktop (1440 x 900) and phone (390 x 844):
// the picker and the ring around it shot in this build and in e78/b-chips' option 3, compared byte for byte. Also
// whether Tab landed on the chip meant and whether the ring shows (:focus-visible, an outline of 2 px or more).
// node focus-all.js <out.json> [<dir for the shots>]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const B3 = path.resolve(ROOT, '..', '..', 'e78', 'b-chips', 'opt-3-swatches');
const C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
const [out, shots] = process.argv.slice(2);
if (shots) fs.mkdirSync(shots, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const res = { compared: 0, same: 0, differing: [], wrongChip: [], noRing: [] };
  for (const [dev, vp] of [['desk', { width: 1440, height: 900 }], ['phone', { width: 390, height: 844 }]]) {
    const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 1 });
    const shoot = async (dir, pg) => {
      const p = await ctx.newPage();
      await p.route(/\.(webp|jpg|png)$/, r => r.abort());
      await p.goto('file://' + path.join(dir, pg), { waitUntil: 'load' });
      await p.evaluate(() => document.fonts.ready);
      const list = [];
      for (let k = 0; k < 8; k++) {
        await p.evaluate(() => { const f = document.querySelector('.op-facts .cap'); f.tabIndex = -1; f.focus(); });
        for (let i = 0; i <= k; i++) await p.keyboard.press('Tab');
        const f = await p.evaluate(() => { const a = document.activeElement; const s = getComputedStyle(a);
          return { c: a.dataset.c, fv: a.matches(':focus-visible'), style: s.outlineStyle, width: parseFloat(s.outlineWidth) }; });
        const y = await p.evaluate(() => document.querySelector('.picker').getBoundingClientRect().top + scrollY);
        await p.evaluate(y => window.scrollTo(0, Math.max(0, y - 100)), y);
        const r = await p.evaluate(() => { const r = document.querySelector('.picker').getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; });
        const pad = 14;
        const buf = await p.screenshot({ clip: { x: r.x - pad, y: r.y - pad, width: r.w + 2 * pad, height: r.h + 2 * pad } });
        list.push({ f, buf });
      }
      await p.close();
      return list;
    };
    for (const prod of ['hemisphere', 'tropos']) for (const c of C) {
      const pg = `${prod}-${c}.html`;
      const [mine, theirs] = [await shoot(ROOT, pg), await shoot(B3, pg)];
      mine.forEach((m, k) => {
        res.compared++;
        if (m.f.c !== C[k]) res.wrongChip.push({ dev, pg, k, got: m.f.c });
        if (!m.f.fv || m.f.style === 'none' || m.f.width < 2) res.noRing.push({ dev, pg, k, f: m.f });
        if (m.buf.equals(theirs[k].buf)) res.same++;
        else res.differing.push({ dev, pg, chip: C[k] });
        if (shots && prod === 'hemisphere' && (k === C.indexOf(c) || k === (C.indexOf(c) + 1) % 8)) fs.writeFileSync(path.join(shots, `${dev}-${c}-focus-${C[k]}.png`), m.buf);
      });
    }
    await ctx.close();
  }
  await b.close();
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
  console.log(`focused chips compared: ${res.compared}; same as option 3: ${res.same}; differing: ${res.differing.length}; Tab on the wrong chip: ${res.wrongChip.length}; no ring: ${res.noRing.length}`);
})().catch(e => { console.error(e); process.exit(1); });
