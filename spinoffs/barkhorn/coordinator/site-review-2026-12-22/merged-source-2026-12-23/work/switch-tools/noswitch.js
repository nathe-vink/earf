// Pages without a pair show no switch: every page of the build in both copies (file:// and http), at 1440x900 and
// 390x844: the number of switch buttons and figures with a twin, whether any button is shown, and any request for an
// unlit picture. The nine Hemisphere pages must have exactly one (shown); every other page none.
// node noswitch.js <file root> <http base> <out.json>
const { chromium } = require('playwright');
const fs = require('fs');
const [root, base, out] = process.argv.slice(2);
const pages = fs.readdirSync(root).filter(f => f.endsWith('.html')).map(f => f.slice(0, -5)).sort();
(async () => {
  const browser = await chromium.launch();
  const res = [];
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    for (const proto of ['file', 'http']) {
      for (const pg of pages) {
        const p = await ctx.newPage();
        const unlit = [], errs = [];
        p.on('request', r => { if (/-unlit\.webp/.test(r.url())) unlit.push(r.url().replace(/^.*\//, '')); });
        p.on('pageerror', e => errs.push(e.message));
        const url = proto === 'file' ? `file://${root}/${pg}.html` : `${base}/${pg === 'home' ? '' : pg + '.html'}`;
        await p.goto(url, { waitUntil: 'load' });
        await p.waitForTimeout(1800);
        const r = await p.evaluate(() => ({ buttons: document.querySelectorAll('.light').length, twins: document.querySelectorAll('[data-twin]').length,
          shown: [...document.querySelectorAll('.light')].filter(b => !b.hidden && b.getClientRects().length > 0).length }));
        res.push({ page: pg, proto, vp: `${w}x${h}`, ...r, unlit, errs });
        await p.close();
        process.stdout.write('.');
      }
    }
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
  const hemi = res.filter(r => r.page.startsWith('hemisphere')), other = res.filter(r => !r.page.startsWith('hemisphere'));
  console.log(`\n${res.length} loads. Hemisphere pages (${hemi.length}): one switch shown on`, hemi.filter(r => r.buttons === 1 && r.twins === 1 && r.shown === 1 && r.unlit.length === 1).length,
              `| other pages (${other.length}): no switch and no unlit picture asked for on`, other.filter(r => !r.buttons && !r.twins && !r.unlit.length).length,
              '| script errors:', res.reduce((n, r) => n + r.errs.length, 0));
})().catch(e => { console.error(e); process.exit(1); });
