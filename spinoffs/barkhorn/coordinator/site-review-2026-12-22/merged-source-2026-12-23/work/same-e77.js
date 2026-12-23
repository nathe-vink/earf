// node same-e77.js : (e80/merge's copy of e78/b-chips' same.js) every part of each product page other than the picker's
// chips, shot element by element in the approved mockup (e77/merge) and in this merged build (1440x900 and 390x844,
// pictures blocked in both so nothing loads late), and compared pixel for pixel. The picker's label row ("Color ... Ice")
// is compared too. Prints any part that differs.
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..', '..', 'e77', 'merge');   // the approved mockup
const MINE = path.resolve(__dirname, '..');                                  // this merged build
const C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
const P = ['tropos', 'mantle', 'hemisphere', 'core'];
const OPTS = ['merged'];
const PARTS = ['header.top', '.crumbs', '.op-main > .label', '.op-name', '.op-facts', '.picker .row', '.ask', '.op-foot', '.op-fig',
               '.p-about', '.specs', '.p-colors', '.family', '#contact', 'footer.foot', '.colorbar'];
(async () => {
  const b = await chromium.launch();
  let n = 0, bad = [];
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    const shoot = async (dir, page) => {
      const p = await ctx.newPage();
      await p.route(/\.(webp|jpg|png)$/, r => r.abort());
      await p.goto('file://' + path.join(dir, page + '.html'), { waitUntil: 'load' });
      // pictures are hidden in both builds (their files and markup are unchanged): a lazy picture near the fold is
      // otherwise fetched or not depending on where it sits, which says nothing about the page
      await p.addStyleTag({ content: 'img { visibility: hidden !important; }' });
      await p.evaluate(() => document.fonts.ready);
      const out = {};
      for (const s of PARTS) {
        const el = await p.$(s);
        if (!el || !(await el.isVisible())) { out[s] = null; continue; }
        out[s] = await el.screenshot({ animations: 'disabled' });
      }
      await p.close();
      return out;
    };
    for (const prod of P) for (const c of C) {
      const page = `${prod}-${c}`;
      const base = await shoot(ROOT, page);
      for (const o of OPTS) {
        const mine = await shoot(MINE, page);
        for (const s of PARTS) {
          n++;
          if ((base[s] === null) !== (mine[s] === null) || (base[s] && !base[s].equals(mine[s]))) bad.push(`${o} ${page} @${w}: ${s}`);
        }
      }
    }
    await ctx.close();
  }
  await b.close();
  console.log(`parts compared: ${n}; differing: ${bad.length}`);
  const g = {}; for (const x of bad) { const m = x.match(/^(\S+) (\S+) @(\d+): (.*)$/); const k = `${m[1]} @${m[3]} ${m[4]}`; g[k] = (g[k] || 0) + 1; } console.log(JSON.stringify(g, null, 1));
})();
