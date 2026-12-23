// The picker's sizes and positions, this build against e78/b-chips' option 3 (--chips 3), on every product page at the
// 29 widths of b-chips' verify.js (900 px tall, pictures blocked in both so nothing moves late). Per page and width:
// the boxes of the picker, its label row, the chips' grid, each chip, its swatch, its icon and its name, the button and
// the note under the picker, the first screen's text column and picture; the chips' computed look (font, weight,
// gap, padding, swatch height and border, the name's underline, the grid's columns and gaps). Any difference is listed.
// node positions.js <out.json>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const B3 = path.resolve(ROOT, '..', '..', 'e78', 'b-chips', 'opt-3-swatches');
const WIDTHS = [320, 360, 361, 375, 390, 414, 430, 520, 583, 584, 600, 768, 900, 901, 1024, 1100, 1119, 1120, 1180, 1181, 1200, 1250,
                1271, 1272, 1280, 1300, 1366, 1440, 1920];
const pages = fs.readdirSync(B3).filter(f => /^(tropos|mantle|hemisphere|core)(-[a-z]+)?\.html$/.test(f)).sort();
const probe = () => {
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height].map(v => Math.round(v * 100) / 100); };
  const q = s => document.querySelector(s);
  const chips = [...document.querySelectorAll('.chips a')];
  const cs = (e, ks) => { const s = getComputedStyle(e); return ks.map(k => s[k]).join('|'); };
  return {
    picker: r(q('.picker')), row: r(q('.picker .row')), grid: r(q('.chips')), ask: r(q('.ask')), btn: r(q('.ask .btn')), note: r(q('.ask .cap')),
    main: r(q('.op-main')), fig: r(q('.op-fig')), foot: r(q('.op-foot')), docH: document.documentElement.scrollHeight,
    gridStyle: cs(q('.chips'), ['gridTemplateColumns', 'rowGap', 'columnGap']),
    chips: chips.map(a => ({ c: a.dataset.c, a: r(a), i: r(a.querySelector('i')), ic: r(a.querySelector('.ic')), nm: r(a.querySelector('.nm')),
      aStyle: cs(a, ['font', 'fontWeight', 'gap', 'padding', 'flexDirection', 'alignItems', 'textAlign', 'borderTopWidth', 'outlineOffset', 'color']),
      iStyle: cs(a.querySelector('i'), ['height', 'width', 'backgroundColor', 'borderTopWidth', 'borderTopStyle', 'borderTopColor', 'boxShadow']),
      nmStyle: cs(a.querySelector('.nm'), ['textDecorationLine', 'textDecorationThickness', 'textUnderlineOffset', 'whiteSpace', 'fontSize', 'lineHeight']) })),
  };
};
(async () => {
  const b = await chromium.launch();
  const res = { pages: pages.length, widths: WIDTHS.length, compared: 0, differing: [], sample: {} };
  for (const w of WIDTHS) {
    const ctx = await b.newContext({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
    const look = async dir => {
      const out = {};
      await Promise.all([0, 1, 2, 3].map(async k => {
        const p = await ctx.newPage();
        await p.route(/\.(webp|jpg|png)$/, r => r.abort());
        for (let i = k; i < pages.length; i += 4) {
          await p.goto('file://' + path.join(dir, pages[i]), { waitUntil: 'load' });
          await p.evaluate(() => document.fonts.ready);
          out[pages[i]] = await p.evaluate(probe);
        }
        await p.close();
      }));
      return out;
    };
    const mine = await look(ROOT), theirs = await look(B3);
    for (const pg of pages) {
      res.compared++;
      const a = JSON.stringify(mine[pg]), t = JSON.stringify(theirs[pg]);
      if (a !== t) res.differing.push({ page: pg, w, mine: mine[pg], theirs: theirs[pg] });
    }
    const s = mine['hemisphere-ice.html'];
    res.sample[w] = { picker: s.picker, chipH: [...new Set(s.chips.map(c => c.a[3]))], swatchH: [...new Set(s.chips.map(c => c.i[3]))], cols: s.gridStyle.split('|')[0].split(' ').length, btnTop: s.btn[1] };
    await ctx.close();
    process.stdout.write(`${w} `);
  }
  await b.close();
  fs.writeFileSync(process.argv[2], JSON.stringify(res, null, 1));
  console.log(`\npages x widths compared: ${res.compared}; differing: ${res.differing.length}`);
  for (const [w, s] of Object.entries(res.sample)) console.log(String(w).padStart(4), 'picker', s.picker.join(' '), '| chip h', s.chipH.join(','), '| swatch h', s.swatchH.join(','), '| cols', s.cols, '| button top', s.btnTop);
})().catch(e => { console.error(e); process.exit(1); });
