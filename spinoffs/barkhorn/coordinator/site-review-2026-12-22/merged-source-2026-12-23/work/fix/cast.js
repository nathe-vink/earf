// One visit, captured frame by frame without loss (CDP screencast) with the per-frame sampler (work/tools/sampler.js).
// node cast.js <url> <outdir> [--dark] [--reduce] [--w=1440] [--h=900] [--fmt=png|jpeg] [--after=3000]
//      [--gone=a,b] (serve site.js with the ground's fade at these offsets, nothing on disk changes) [--seen] [--nocast]
//      [--slow=K] (the page's own clock runs K times slower: performance.now, requestAnimationFrame, setTimeout, every Web
//      Animation and CSS transition, so that the screencast catches every frame on a busy machine; frame times are mapped
//      back to the page's own clock. The network and decoding still run in real time) [--keep=<page ms between saved frames>]
// Writes <outdir>/frames/<n>.<fmt> and <outdir>/cast.json: the sampler's records, every frame's time on the page's clock
// (ms since navigation start), the landing, and the requests.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const url = args[0], out = args[1];
const opt = k => { const a = args.find(x => x === `--${k}` || x.startsWith(`--${k}=`)); return a === undefined ? undefined : (a.includes('=') ? a.split('=').slice(1).join('=') : true); };
const W = +(opt('w') || 1440), H = +(opt('h') || 900), AFTER = +(opt('after') || 3000), FMT = opt('fmt') || 'png', K = +(opt('slow') || 1);
fs.mkdirSync(path.join(out, 'frames'), { recursive: true });
for (const f of fs.readdirSync(path.join(out, 'frames'))) fs.unlinkSync(path.join(out, 'frames', f));
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, colorScheme: opt('dark') ? 'dark' : 'light',
    reducedMotion: opt('reduce') ? 'reduce' : 'no-preference' });
  if (K !== 1) { await ctx.addInitScript(`window.__SLOW = ${K};`); await ctx.addInitScript({ path: path.join(__dirname, '..', 'tools', 'slowmo.js') }); }
  await ctx.addInitScript({ path: path.join(__dirname, '..', 'tools', 'sampler.js') });
  if (opt('seen')) await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const page = await ctx.newPage();
  if (opt('sitejs')) {          // serve this file as site.js (e.g. the builder's version, for a before and after); nothing on disk changes
    const body = fs.readFileSync(opt('sitejs'), 'utf8');
    await page.route('**/site.js', r => r.fulfill({ status: 200, contentType: 'text/javascript; charset=utf-8', body }));
  }
  if (opt('gone')) {
    await page.route('**/site.js', async r => { const res = await r.fetch(); const body = await res.text();
      const n = body.replace(/const GONE = \[[^\]]*\];/, `const GONE = [${opt('gone')}];`);
      if (n === body) throw new Error('GONE line not found'); await r.fulfill({ response: res, body: n }); });
  }
  const reqs = [];
  page.on('requestfinished', r => { const t = r.timing(); reqs.push({ url: r.url().replace(/^https?:\/\/[^/]+/, ''), start: t.startTime, end: t.responseEnd }); });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const frames = [], writes = [];
  let cdp = null;
  if (!opt('nocast')) {
    cdp = await ctx.newCDPSession(page);
    // --keep=<ms>: save a frame only if it is at least this much page time after the last one saved (a slowed page sends
    // far more frames than a video needs)
    const KEEP = +(opt('keep') || 0) * K / 1000; let lastKept = -1e9;
    cdp.on('Page.screencastFrame', f => {
      cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
      if (f.metadata.timestamp - lastKept < KEEP) return;
      lastKept = f.metadata.timestamp;
      const n = frames.length, name = `${String(n).padStart(5, '0')}.${FMT === 'png' ? 'png' : 'jpg'}`;
      frames.push({ n, ts: f.metadata.timestamp, name });
      writes.push(fs.promises.writeFile(path.join(out, 'frames', name), Buffer.from(f.data, 'base64')));
    });
    await cdp.send('Page.startScreencast', Object.assign({ format: FMT, everyNthFrame: 1, maxWidth: W, maxHeight: H }, FMT === 'jpeg' ? { quality: 100 } : {}));
  }
  await page.goto(url, { waitUntil: 'commit' });
  const t0 = Date.now();
  while (Date.now() - t0 < 12000 * K) {           // until the opening is over (no ground, no flyer), or 1.5 s for a page without one
    await page.waitForTimeout(50);
    const st = await page.evaluate(() => ({ intro: document.documentElement.classList.contains('intro'), ready: document.readyState,
      fl: !!document.querySelector('.flyer'), sp: !!document.querySelector('.splash') })).catch(() => null);
    if (st && st.ready === 'complete' && !st.intro && !st.fl && !st.sp && Date.now() - t0 > 300 * K) break;
  }
  await page.waitForTimeout(AFTER * K);
  if (cdp) await cdp.send('Page.stopScreencast');
  await Promise.all(writes);
  const rec = await page.evaluate(() => window.__rec);
  const slow = await page.evaluate(() => window.__slowInfo || null);
  const extra = await page.evaluate(() => ({ cls: document.documentElement.className, ss: (() => { try { return { opened: sessionStorage.getItem('earf-opened'), turn: sessionStorage.getItem('earf-turn') }; } catch (e) { return null; } })(),
    theme: (document.querySelector('meta[name="theme-color"]') || {}).content || null,
    res: performance.getEntriesByType('resource').map(r => ({ name: r.name.replace(location.origin, ''), start: r.startTime, end: r.responseEnd })) }));
  const origin = rec.origin;
  const pageMs = real => slow ? slow.t0 + (real - slow.t0) / slow.k : real;
  const list = frames.map(f => ({ n: f.n, name: f.name, ms: pageMs(f.ts * 1000 - origin) }));
  const land = (rec.s.find(s => s.fl && s.sp === null && s.fl.box) || {}).ts || null;
  fs.writeFileSync(path.join(out, 'cast.json'), JSON.stringify({ url, W, H, dark: !!opt('dark'), gone: opt('gone') || null, fmt: FMT, slow, land, rec, frames: list, reqs, errs, extra }));
  await browser.close();
  console.log(JSON.stringify({ out, frames: list.length, first: list[0] && +list[0].ms.toFixed(1), last: list.length && +list[list.length - 1].ms.toFixed(1), land, samples: rec.s.length, errs: errs.slice(0, 5), end: extra }));
})().catch(e => { console.error(e); process.exit(1); });
