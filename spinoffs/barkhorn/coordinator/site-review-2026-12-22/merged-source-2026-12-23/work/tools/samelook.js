// Do the http pages (site/, home at '/') look exactly like the version the owner saw (e77/merge, opened from disk)?
// Full-page screenshots of both after the mockup's own header turn has finished, then a pixel count of differences.
// node samelook.js <e77 dir> <http base> <outdir> <page>... ('home' = home.html there, '/' here)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [E77, BASE, OUT, ...pages] = process.argv.slice(2);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const browser = await chromium.launch();
  for (const [w, h, tag] of [[1440, 900, 'desk'], [390, 844, 'phone']]) {
    for (const pg of pages) {
      for (const [src, url] of [['e77', `file://${E77}/${pg === 'home' ? 'home' : pg}.html`], ['http', `${BASE}/${pg === 'home' ? '' : pg + '.html'}`]]) {
        const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
        await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });   // no opening: the page as it rests
        const p = await ctx.newPage();
        await p.goto(url, { waitUntil: 'load' });
        await p.evaluate(async () => {
          await document.fonts.ready;
          const hgt = () => document.documentElement.scrollHeight;
          for (let y = 0; y < hgt(); y += Math.round(innerHeight * 0.7)) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
          await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 4000); })));
          scrollTo(0, 0); await new Promise(r => setTimeout(r, 2200));      // the mockup's once-turn (1.5 s) has ended
        });
        await p.screenshot({ path: path.join(OUT, `${pg}-${tag}-${src}.png`), fullPage: true });
        await ctx.close();
      }
    }
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
