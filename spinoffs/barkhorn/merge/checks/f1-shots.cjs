// (F1) previews: the form's sections and the new pages, desktop 1440 and phone 390. OUT=dir PORT=site port
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const fs = require('fs');
const OUT = process.env.OUT, PORT = process.env.PORT || 8893, ONLY = process.env.ONLY; fs.mkdirSync(OUT, { recursive: true });
const SHOTS = [
  ['core-ember-opener-desktop', '/core/ember', 'desk', '.opener'],
  ['core-ember-write-desktop', '/core/ember', 'desk', '#contact'],
  ['core-ember-opener-phone', '/core/ember', 'phone', '.opener'],
  ['core-ember-write-phone', '/core/ember', 'phone', '#contact'],
  ['core-fog-write-desktop', '/core/fog', 'desk', '#contact'],
  ['contact-desktop', '/contact', 'desk', null],
  ['contact-phone', '/contact', 'phone', null],
  ['home-write-desktop', '/', 'desk', '#contact'],
  ['privacy-desktop', '/privacy', 'desk', null],
  ['sent-desktop', '/sent', 'desk', null],
];
(async () => { const b = await chromium.launch(launchOpts({}));
  for (const [name, path, dev, sel] of SHOTS) { if (ONLY && !name.includes(ONLY)) continue;
    const ctx = await b.newContext(dev === 'phone' ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await ctx.newPage(); await p.goto(`http://127.0.0.1:${PORT}${path}`, { waitUntil: 'load' }); await p.waitForTimeout(800);
    await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } scrollTo(0, 0); await document.fonts.ready; });
    await p.waitForTimeout(400);
    const f = `${OUT}/${name}.png`;
    if (sel) await p.locator(sel).first().screenshot({ path: f }); else await p.screenshot({ path: f, fullPage: true });
    console.log(name, (fs.statSync(f).size / 1e6).toFixed(2) + ' MB'); await ctx.close(); }
  await b.close(); })();
