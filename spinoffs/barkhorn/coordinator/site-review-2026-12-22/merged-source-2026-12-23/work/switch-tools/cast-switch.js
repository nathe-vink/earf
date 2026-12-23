// The switch, recorded for the owner's video: one Hemisphere page, captured frame by frame without loss (CDP PNG
// screencast) with the page's clock slowed --slow times (slowclock.js), so that every drawn frame is caught; frame
// times are mapped back to the page's own clock. The page loads; once its unlit picture is in, the mouse goes to the
// switch and presses it (off), waits 300 ms + 1.5 s of page time, presses again (on), and waits 300 ms + 1 s.
// node cast-switch.js <url> <outdir> [--slow=4] [--w=1440] [--h=900]
// Writes <outdir>/frames/<n>.png and <outdir>/cast.json (frames with their page time, the presses, the button's box).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const url = args[0], out = args[1];
const opt = k => { const a = args.find(x => x.startsWith(`--${k}=`)); return a ? a.split('=')[1] : undefined; };
const K = +(opt('slow') || 4), W = +(opt('w') || 1440), H = +(opt('h') || 900);
fs.mkdirSync(path.join(out, 'frames'), { recursive: true });
for (const f of fs.readdirSync(path.join(out, 'frames'))) fs.unlinkSync(path.join(out, 'frames', f));
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await ctx.addInitScript(`window.__SLOW = ${K};`);
  await ctx.addInitScript({ path: path.join(__dirname, 'slowclock.js') });
  const page = await ctx.newPage();
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const cdp = await ctx.newCDPSession(page);
  const frames = [], writes = [];
  cdp.on('Page.screencastFrame', f => {
    cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
    const n = frames.length, name = `${String(n).padStart(5, '0')}.png`;
    frames.push({ n, ts: f.metadata.timestamp, name });
    writes.push(fs.promises.writeFile(path.join(out, 'frames', name), Buffer.from(f.data, 'base64')));
  });
  await cdp.send('Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: W, maxHeight: H });
  await page.goto(url, { waitUntil: 'load' });
  await page.waitForFunction(() => !!document.querySelector('.fig.sw img.sw-alt'), null, { timeout: 15000 });
  await page.waitForTimeout(1500);
  const btn = await page.evaluate(() => { const r = document.querySelector('.fig.sw .light').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; });
  const cx = btn[0] + btn[2] / 2, cy = btn[1] + btn[3] / 2;
  // the mouse travels to the switch over about 0.7 s of page time (drawn into the video afterwards; nothing on the
  // page reacts to it), then presses
  await page.mouse.move(cx - 330, cy - 250);
  await page.mouse.move(cx, cy, { steps: 20 });
  await page.waitForTimeout(1000 * K);
  await page.mouse.down(); await page.waitForTimeout(90 * K); await page.mouse.up();
  await page.waitForTimeout((300 + 1500) * K);
  await page.mouse.down(); await page.waitForTimeout(90 * K); await page.mouse.up();
  await page.waitForTimeout((300 + 1000 + 300) * K);
  await cdp.send('Page.stopScreencast');
  await Promise.all(writes);
  const info = await page.evaluate(() => ({ slow: window.__slowInfo, presses: window.__presses, pressed: document.querySelector('.fig.sw .light').getAttribute('aria-pressed') }));
  const { t0, k, origin } = info.slow;
  const list = frames.map(f => ({ n: f.n, name: f.name, ms: t0 + (f.ts * 1000 - origin - t0) / k }));
  fs.writeFileSync(path.join(out, 'cast.json'), JSON.stringify({ url, W, H, slow: info.slow, presses: info.presses, button: btn, pressedAtEnd: info.pressed, frames: list, errs }));
  await browser.close();
  console.log(JSON.stringify({ out, frames: list.length, presses: info.presses.map(p => Math.round(p.page)), pressedAtEnd: info.pressed, errs }));
})().catch(e => { console.error(e); process.exit(1); });
