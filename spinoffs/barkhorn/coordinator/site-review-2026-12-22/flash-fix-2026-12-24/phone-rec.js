// Real-speed phone recording of color switches on Hemisphere, scrolled down to the color chips as a phone user would be.
// usage: node rec_phone.js <base-url> <outdir>
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [base, outdir] = [process.argv[2], process.argv[3]];
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, reducedMotion: 'no-preference' });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const page = await ctx.newPage();
  const seq = ['ember', 'dust', 'ice', 'smoke', 'fog'];
  for (const c of seq) { await page.goto(`${base}/hemisphere/${c}`, { waitUntil: 'load' }); await page.waitForTimeout(400); }   // warm: every picture cached
  await page.goto(`${base}/hemisphere/ember`, { waitUntil: 'load' }); await page.waitForTimeout(1000);
  const cdp = await ctx.newCDPSession(page);
  const frames = []; let n = 0;
  cdp.on('Page.screencastFrame', async f => {
    const file = `${outdir}/f${String(n++).padStart(5, '0')}.jpg`;
    fs.writeFileSync(file, Buffer.from(f.data, 'base64')); frames.push({ ts: f.metadata.timestamp, file });
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch (e) {}
  });
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, everyNthFrame: 1 });
  const presses = [], scrolls = [];
  for (let i = 1; i < seq.length; i++) {
    const y = await page.evaluate(() => {   // bring both chip rows into view, bottom row 24 px above the screen's bottom edge
      const chips = document.querySelectorAll('nav.chips a'); const last = chips[chips.length - 1].getBoundingClientRect();
      window.scrollBy(0, Math.max(0, last.bottom - innerHeight + 24)); return scrollY; });
    scrolls.push(y);
    await page.waitForTimeout(700);
    const t = Date.now() / 1000; presses.push({ t, to: seq[i] });
    await page.locator(`nav.chips a[data-c="${seq[i]}"]`).tap();
    await page.waitForURL(`**/hemisphere/${seq[i]}`); await page.waitForLoadState('load'); await page.waitForTimeout(1200);
  }
  await cdp.send('Page.stopScreencast'); await page.waitForTimeout(200);
  fs.writeFileSync(`${outdir}/rec.json`, JSON.stringify({ frames, presses, scrolls }));
  await browser.close();
})();
