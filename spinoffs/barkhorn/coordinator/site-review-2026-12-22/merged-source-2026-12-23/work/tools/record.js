// Records one visit with Playwright's recordVideo and the per-frame sampler.
// node record.js <url> <outdir> [--dark] [--reduce] [--w=1440] [--h=900] [--novideo] [--after=3000] [--max=12000]
//                [--seen] (sessionStorage already says the opening was seen) [--throttle=<kbps>,<latency ms>]
// Writes <outdir>/samples.json (the frames, plus the timing needed to trim the video) and <outdir>/raw.webm.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const url = args[0], out = args[1];
const opt = k => { const a = args.find(x => x === `--${k}` || x.startsWith(`--${k}=`)); return a === undefined ? undefined : (a.includes('=') ? a.split('=')[1] : true); };
const W = +(opt('w') || 1440), H = +(opt('h') || 900), AFTER = +(opt('after') || 3000), MAX = +(opt('max') || 12000);
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await chromium.launch();
  const ctxOpt = { viewport: { width: W, height: H }, deviceScaleFactor: 1, colorScheme: opt('dark') ? 'dark' : 'light',
    reducedMotion: opt('reduce') ? 'reduce' : 'no-preference' };
  if (!opt('novideo')) ctxOpt.recordVideo = { dir: out, size: { width: W, height: H } };
  const ctx = await browser.newContext(ctxOpt);
  await ctx.addInitScript({ path: path.join(__dirname, 'sampler.js') });
  if (opt('seen')) await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const page = await ctx.newPage();
  const tPage = Date.now();
  if (opt('throttle')) {
    const [kbps, lat] = String(opt('throttle')).split(',').map(Number);
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: lat || 40,
      downloadThroughput: kbps * 1024 / 8, uploadThroughput: kbps * 1024 / 8 });
  }
  const console_ = [];
  page.on('console', m => console_.push(`${m.type()}: ${m.text()}`));
  page.on('pageerror', e => console_.push(`pageerror: ${e.message}`));
  const reqs = [];
  page.on('requestfinished', r => { const t = r.timing(); reqs.push({ url: r.url().replace(/^https?:\/\/[^/]+/, ''), start: t.startTime, end: t.responseEnd }); });
  const tNav = Date.now();
  await page.goto(url, { waitUntil: 'commit' });
  // wait for the opening to finish (no splash and no flyer left), then AFTER ms more; or MAX ms if it never ends
  const t0 = Date.now();
  let doneAt = null;
  while (Date.now() - t0 < MAX) {
    await page.waitForTimeout(100);
    const st = await page.evaluate(() => ({ intro: document.documentElement.classList.contains('intro'), ready: document.readyState,
      sp: !!document.querySelector('.splash'), fl: !!document.querySelector('.flyer') })).catch(() => null);
    if (st && st.ready === 'complete' && !st.intro && !st.fl && !st.sp) { doneAt = Date.now(); break; }
    if (st && st.ready === 'complete' && !st.intro && Date.now() - t0 > 1500) { doneAt = Date.now(); break; }
  }
  await page.waitForTimeout(AFTER);
  const rec = await page.evaluate(() => window.__rec);
  const perf = await page.evaluate(() => {
    const e = performance.getEntriesByType('navigation')[0];
    const res = performance.getEntriesByType('resource').map(r => ({ name: r.name.replace(location.origin, ''), start: r.startTime, end: r.responseEnd, size: r.transferSize }));
    const lcp = window.__lcp || null;
    return { nav: e ? { responseEnd: e.responseEnd, domContentLoaded: e.domContentLoadedEventEnd, load: e.loadEventEnd } : null, res, lcp };
  });
  const video = page.video();
  await page.close();
  let vpath = null;
  if (video) { vpath = await video.path(); fs.renameSync(vpath, path.join(out, 'raw.webm')); vpath = path.join(out, 'raw.webm'); }
  await ctx.close(); await browser.close();
  fs.writeFileSync(path.join(out, 'samples.json'), JSON.stringify({ url, W, H, dark: !!opt('dark'), reduce: !!opt('reduce'),
    tPage, tNav, timeOrigin: rec.origin, doneAt, rec, perf, console: console_, reqs }, null, 0));
  console.log(JSON.stringify({ out, frames: rec.s.length, video: vpath, errors: rec.err, console: console_.slice(0, 10), navOffsetMs: rec.origin - tPage }));
})().catch(e => { console.error(e); process.exit(1); });
