// During the opening a wheel or a key does not move the page (the header it lands on scrolls with the page); after it,
// scrolling works as before.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  await p.goto('http://127.0.0.1:8791/', { waitUntil: 'commit' });
  await p.waitForTimeout(400); await p.mouse.move(700, 500); await p.mouse.wheel(0, 700); await p.keyboard.press('PageDown');
  await p.waitForTimeout(300);
  const during = await p.evaluate(() => ({ y: scrollY, intro: document.documentElement.classList.contains('intro') }));
  await p.waitForTimeout(2500);
  const landed = await p.evaluate(() => ({ intro: document.documentElement.classList.contains('intro'), spinning: document.querySelector('header.top .brand').classList.contains('spinning'), y: scrollY }));
  await p.mouse.wheel(0, 700); await p.waitForTimeout(500);
  const after = await p.evaluate(() => scrollY);
  console.log(JSON.stringify({ during, landed, afterWheel: after }));
  await b.close();
})();
