// (F1d) preview: /contact at 1440 after a send with text and no topic (the radios invalid). OUT PORT
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const fs = require('fs');
const OUT = process.env.OUT; fs.mkdirSync(OUT, { recursive: true });
(async () => { const b = await chromium.launch(launchOpts({})); const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); const p = await ctx.newPage();
  await p.route('https://api.web3forms.com/**', r => r.abort());
  await p.goto(`http://127.0.0.1:${process.env.PORT}/contact`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
  await p.fill('#f-name', 'Ada Park'); await p.fill('#f-email', 'ada@example.com'); await p.fill('#f-message', 'A question about press pictures.');
  await p.click('button[type="submit"]'); await p.waitForTimeout(300); await p.mouse.move(0, 0);
  await p.locator('#contact').screenshot({ path: `${OUT}/contact-1440-no-topic.png` }); console.log((fs.statSync(`${OUT}/contact-1440-no-topic.png`).size / 1e6).toFixed(2), 'MB'); await b.close(); })();
