// Lossless frames of one visit (CDP screencast, PNG) with the per-frame sampler, for stills and close looks.
// node screencast.js <url> <outdir> [--dark] [--w=1440] [--h=900] [--until=<ms after the opening ends>]
// Writes <outdir>/frames/<page ms>.png (page time: ms since navigation start) and <outdir>/samples.json.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const url = args[0], out = args[1];
const opt = k => { const a = args.find(x => x === `--${k}` || x.startsWith(`--${k}=`)); return a === undefined ? undefined : (a.includes('=') ? a.split('=')[1] : true); };
const W = +(opt('w') || 1440), H = +(opt('h') || 900), UNTIL = +(opt('until') || 1500), SLOW = +(opt('slow') || 1);
fs.mkdirSync(path.join(out, 'frames'), { recursive: true });
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, colorScheme: opt('dark') ? 'dark' : 'light' });
  if (SLOW !== 1) { await ctx.addInitScript(`window.__SLOW = ${SLOW};`); await ctx.addInitScript({ path: path.join(__dirname, 'slowmo.js') }); }
  await ctx.addInitScript({ path: path.join(__dirname, 'sampler.js') });
  const page = await ctx.newPage();
  if (opt('fade') !== undefined) {      // a test variant of the landing's fade, served in place of site.js (nothing on disk changes)
    await page.route('**/site.js', async r => { const res = await r.fetch(); let body = await res.text();
      const n = body.replace("const FADE = night ? 300 : 120;", `const FADE = ${+opt('fade')};`);
      if (n === body) throw new Error('fade line not found'); await r.fulfill({ response: res, body: n }); });
  }
  const cdp = await ctx.newCDPSession(page);
  const frames = [];
  cdp.on('Page.screencastFrame', async f => {
    frames.push({ ts: f.metadata.timestamp, data: f.data });
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch (e) {}
  });
  await cdp.send('Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: W, maxHeight: H });
  await page.goto(url, { waitUntil: 'commit' });
  const t0 = Date.now();
  while (Date.now() - t0 < 12000 * SLOW) {
    await page.waitForTimeout(100);
    const st = await page.evaluate(() => ({ intro: document.documentElement.classList.contains('intro'), fl: !!document.querySelector('.flyer'), ready: document.readyState })).catch(() => null);
    if (st && st.ready === 'complete' && !st.intro && !st.fl) break;
  }
  await page.waitForTimeout(UNTIL * SLOW);
  await cdp.send('Page.stopScreencast');
  const rec = await page.evaluate(() => window.__rec);
  const slow = await page.evaluate(() => window.__slowInfo || null);
  const origin = rec.origin;
  const list = [];
  for (const f of frames) {
    const real = f.ts * 1000 - origin, ms = slow ? slow.t0 + (real - slow.t0) / slow.k : real;
    const name = `${ms.toFixed(1).padStart(8, '0')}.png`;
    fs.writeFileSync(path.join(out, 'frames', name), Buffer.from(f.data, 'base64'));
    list.push({ ms, name });
  }
  fs.writeFileSync(path.join(out, 'samples.json'), JSON.stringify({ url, W, H, slow, rec, frames: list }));
  await browser.close();
  console.log(JSON.stringify({ out, frames: list.length, first: list[0] && list[0].ms, last: list.length && list[list.length - 1].ms }));
})().catch(e => { console.error(e); process.exit(1); });
