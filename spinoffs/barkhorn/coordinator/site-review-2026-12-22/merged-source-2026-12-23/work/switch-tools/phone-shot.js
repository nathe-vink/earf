// The owner's phone picture: Hemisphere in Ember at 390x844 (deviceScaleFactor 2, a touch screen), the first screen with
// the light on, then the switch tapped and the same screen with the light off. node phone-shot.js <url> <outdir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [url, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(url, { waitUntil: 'load' });
  await p.waitForFunction(() => !!document.querySelector('.fig.sw img.sw-alt'), null, { timeout: 15000 });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(600);
  const s0 = await p.evaluate(() => document.querySelector('.fig.sw .light').getAttribute('aria-pressed'));
  await p.screenshot({ path: path.join(out, 'on.png') });
  await p.tap('.fig.sw .light');
  await p.waitForTimeout(900);
  const s1 = await p.evaluate(() => [document.querySelector('.fig.sw .light').getAttribute('aria-pressed'), getComputedStyle(document.querySelector('.fig.sw img.sw-alt')).opacity]);
  await p.screenshot({ path: path.join(out, 'off.png') });
  console.log(JSON.stringify({ before: s0, after: s1, errs }));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
