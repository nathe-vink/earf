// (F1c) previews: footer at 768, /contact at 1024 with Press, core/ember Write at 1440, /privacy's first row. OUT PORT
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const fs = require('fs');
const OUT = process.env.OUT, B = `http://127.0.0.1:${process.env.PORT || 8895}`; fs.mkdirSync(OUT, { recursive: true }); const sleep = ms => new Promise(r => setTimeout(r, ms));
async function go(b, w, h, path) { const ctx = await b.newContext({ viewport: { width: w, height: h } }); await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage(); await p.goto(B + path, { waitUntil: 'load' }); await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 25)); } scrollTo(0, 0); await document.fonts.ready; }); await sleep(300); return [ctx, p]; }
const out = n => { const f = `${OUT}/${n}.png`; return f; };
(async () => { const b = await chromium.launch(launchOpts({})); let ctx, p;
  [ctx, p] = await go(b, 768, 900, '/core/ember'); { const r = await p.evaluate(() => { const a = document.querySelector('footer').getBoundingClientRect(), c = document.querySelector('.colorbar').getBoundingClientRect(); return { y: a.top + scrollY, h: c.bottom - a.top }; });
    await p.screenshot({ path: out('footer-768'), fullPage: true, clip: { x: 0, y: r.y, width: 768, height: r.h } }); } await ctx.close();
  [ctx, p] = await go(b, 1024, 900, '/contact'); await p.check('input[value="EARF: Press"]'); await p.mouse.move(0, 0); await sleep(150); await p.screenshot({ path: out('contact-1024-press'), fullPage: true }); await ctx.close();
  [ctx, p] = await go(b, 1440, 900, '/core/ember'); await p.locator('#contact').screenshot({ path: out('core-ember-write-desktop') }); await ctx.close();
  [ctx, p] = await go(b, 1440, 900, '/privacy'); { const r = await p.evaluate(() => { const e = document.querySelector('.doc-rows .row').getBoundingClientRect(); return { y: e.top + scrollY - 24, h: e.height + 48 }; });
    await p.screenshot({ path: out('privacy-desktop-first-row'), fullPage: true, clip: { x: 0, y: r.y, width: 1440, height: r.h } }); } await ctx.close();
  for (const f of fs.readdirSync(OUT)) console.log(f, (fs.statSync(`${OUT}/${f}`).size / 1e6).toFixed(2) + ' MB'); await b.close(); })();
