// node heights-chips.js : (e80/merge's copy of e78/b-chips' fix/heights.js) the picker's height and the chips' heights,
// this merged build against b-chips' option 3, over the same 29 widths (Hemisphere in Ice)
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const B3 = path.resolve(ROOT, '..', '..', 'e78', 'b-chips', 'opt-3-swatches');
const W = [320, 360, 361, 375, 390, 414, 430, 520, 583, 584, 600, 768, 900, 901, 1024, 1100, 1119, 1120, 1180, 1181, 1200, 1250, 1271, 1272, 1280, 1300, 1366, 1440, 1920];
(async () => {
  const b = await chromium.launch();
  const rows = [];
  for (const w of W) {
    const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
    const row = [String(w).padStart(4)];
    for (const o of [ROOT, B3]) {
      const p = await ctx.newPage();
      await p.route(/\.(webp|jpg|png)$/, r => r.abort());
      await p.goto('file://' + path.join(o, 'hemisphere-ice.html'));
      await p.evaluate(() => document.fonts.ready);
      row.push(await p.evaluate(() => { const c = document.querySelector('.chips'), pk = document.querySelector('.picker'); const hs = [...c.children].map(a => a.getBoundingClientRect().height); const fs = getComputedStyle(c.querySelector('.nm') || c.querySelector('a')).fontSize; const dir = getComputedStyle(c.querySelector('a')).flexDirection; const cols = getComputedStyle(c).gridTemplateColumns.split(' ').length; return `${c.getBoundingClientRect().height} [${[...new Set(hs)].join(',')}] ${fs} ${dir === 'column' ? 'col' : 'row'} ${cols}c pk${Math.round(pk.getBoundingClientRect().width)}`.padEnd(34); }));
      await p.close();
    }
    console.log(row.join(' | '));
    await ctx.close();
  }
  await b.close();
})();
