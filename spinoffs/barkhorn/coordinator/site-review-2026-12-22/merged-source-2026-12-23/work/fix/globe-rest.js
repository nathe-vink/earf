// The masked header globe itself, once at rest: this build's product pages against e78/b-chips' option 3, whose site.js
// (e77's) turns the globe once, 1.5 s, after the page loads. Each page is loaded, left 2.5 s, and only the globe's box
// (body > header.top .brand .mark) is shot in both; the two shots are compared byte for byte (PNG, same box).
// node globe-rest.js <out.json>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
const B3 = path.resolve(ROOT, '..', '..', 'e78', 'b-chips', 'opt-3-swatches');
const pages = fs.readdirSync(B3).filter(f => /^(tropos|mantle|hemisphere|core)(-[a-z]+)?\.html$/.test(f)).sort();
(async () => {
  const b = await chromium.launch();
  const res = { compared: 0, same: 0, differing: [] };
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    const shot = async (dir, pg) => {
      const p = await ctx.newPage();
      await p.goto('file://' + path.join(dir, pg), { waitUntil: 'load' });
      await p.evaluate(() => document.fonts.ready);
      await p.waitForTimeout(2500);
      const box = await p.evaluate(() => { const b = document.querySelector('body > header.top .brand .mark').getBoundingClientRect(); return { x: b.left, y: b.top, width: b.width, height: b.height }; });
      const buf = await p.screenshot({ clip: box });
      const cls = await p.evaluate(() => document.querySelector('body > header.top .brand').className);
      await p.close();
      return { buf, box, cls };
    };
    for (let i = 0; i < pages.length; i += 4) {
      await Promise.all(pages.slice(i, i + 4).map(async pg => {
        const [m, t] = [await shot(ROOT, pg), await shot(B3, pg)];
        res.compared++;
        if (m.buf.equals(t.buf) && JSON.stringify(m.box) === JSON.stringify(t.box)) res.same++;
        else res.differing.push({ pg, w, box: [m.box, t.box], cls: [m.cls, t.cls] });
      }));
    }
    await ctx.close();
  }
  await b.close();
  fs.writeFileSync(process.argv[2], JSON.stringify(res, null, 1));
  console.log(`header globes at rest compared: ${res.compared}; same: ${res.same}; differing: ${res.differing.length}`, res.differing.slice(0, 3));
})().catch(e => { console.error(e); process.exit(1); });
