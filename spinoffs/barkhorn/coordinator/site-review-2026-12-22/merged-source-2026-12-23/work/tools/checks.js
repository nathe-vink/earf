// One visit under given conditions: did the opening play, what does the header globe do, which globe files were fetched,
// and when the first picture finished loading. Also hovers the header's logo to see whether anything turns.
// node checks.js <url> <tag> <outdir> [--w=1440] [--h=900] [--dark] [--reduce] [--seen] [--throttle=kbps,latency] [--hover]
//                [--first=<selector of the first picture>] [--wait=3500]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const [url, tag, out] = args;
const opt = k => { const a = args.find(x => x === `--${k}` || x.startsWith(`--${k}=`)); return a === undefined ? undefined : (a.includes('=') ? a.slice(a.indexOf('=') + 1) : true); };
const W = +(opt('w') || 1440), H = +(opt('h') || 900), WAIT = +(opt('wait') || 3500);
const FIRST = opt('first') || '.cover-fig > img, .hero-photo img';
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, colorScheme: opt('dark') ? 'dark' : 'light', reducedMotion: opt('reduce') ? 'reduce' : 'no-preference' });
  await ctx.addInitScript({ path: path.join(__dirname, 'sampler.js') });
  await ctx.addInitScript(sel => {
    window.__first = null; window.__cls = new Set(); window.__theme = [];
    const tick = () => { const de = document.documentElement; if (de) de.classList.forEach(c => window.__cls.add(c));
      const m = document.querySelector('meta[name="theme-color"]'); const v = m ? m.content : null;
      if (window.__theme[window.__theme.length - 1] !== v) window.__theme.push(v);
      const im = document.querySelector(sel); if (!window.__first && im && im.complete && im.naturalWidth) window.__first = performance.now();
      requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  }, FIRST);
  if (opt('seen')) await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const page = await ctx.newPage();
  if (opt('throttle')) {
    const [kbps, lat] = String(opt('throttle')).split(',').map(Number);
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: lat, downloadThroughput: kbps * 1024 / 8, uploadThroughput: kbps * 1024 / 8 });
  }
  if (opt('preload')) {   // test only: live's head preload for the first picture, injected into the served page
    await page.route(u => new URL(u).pathname === '/', async r => { const res = await r.fetch(); const body = await res.text();
      const n = body.replace('<link rel="stylesheet" href="site.css">', `<link rel="preload" as="image" href="${opt('preload')}" fetchpriority="high">\n<link rel="stylesheet" href="site.css">`);
      if (n === body) throw new Error('no stylesheet link'); await r.fulfill({ response: res, body: n }); });
  }
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  const fetched = [];
  page.on('request', r => { const u = r.url(); if (/globe|spin/.test(u)) fetched.push(u.replace(/^.*\/(img|brand)\//, '$1/')); });
  await page.goto(url, { waitUntil: 'load' });
  await page.waitForTimeout(WAIT);
  let hover = null;
  if (opt('hover')) {
    const b = await page.$('header.top .brand');
    const before = await page.evaluate(() => window.__rec.s.length);
    if (b) { const bb = await b.boundingBox(); await page.mouse.move(bb.x + 10, bb.y + bb.height / 2); await page.waitForTimeout(1800); }
    hover = await page.evaluate(n => { const s = window.__rec.s.slice(n);
      return { frames: s.length, spinVisible: s.filter(x => x.spin && x.spin.vis === 'visible').length,
        spinPositions: [...new Set(s.map(x => x.spin && x.spin.bp))].length, brandClasses: [...new Set(s.map(x => x.brand))] }; }, before);
  }
  const res = await page.evaluate(sel => {
    const s = window.__rec.s, last = s[s.length - 1] || {};
    const firstRes = performance.getEntriesByType('resource').find(r => { const im = document.querySelector(sel); return im && r.name === im.currentSrc; });
    const brand = document.querySelector('header.top .brand'), mark = brand && brand.querySelector('.mark, .globe');
    const pic = brand && brand.querySelector('.mark picture img, .mark > img');
    return {
      classesSeen: [...window.__cls], themeColor: window.__theme,
      splashShown: s.some(x => x.sp), flyerShown: s.some(x => x.fl),
      headerSpinVisibleFrames: s.filter(x => x.spin && x.spin.vis === 'visible').length,
      headerSpinPositions: [...new Set(s.map(x => x.spin && x.spin.bp).filter(Boolean))].length,
      headerColourTilePositions: [...new Set(s.map(x => x.tg && x.tg.bp).filter(Boolean))].length,
      brandClass: brand && brand.className, markBox: mark && (r => [r.left, r.top, r.width, r.height])(mark.getBoundingClientRect()),
      stillShown: pic ? (getComputedStyle(pic).visibility + ' ' + pic.currentSrc.replace(/^.*\//, '')) : (mark ? getComputedStyle(mark).backgroundImage.slice(0, 60) : null),
      groundColours: [...new Set(s.map(x => x.sp && x.sp.bg).filter(Boolean))],
      firstPicture: sel && document.querySelector(sel) ? document.querySelector(sel).currentSrc.replace(/^.*\//, '') : null,
      firstPictureCompleteMs: window.__first, firstPictureResponseEndMs: firstRes ? firstRes.responseEnd : null,
      frames: s.length,
    };
  }, FIRST);
  await page.screenshot({ path: path.join(out, `${tag}.png`), clip: { x: 0, y: 0, width: Math.min(W, 960), height: Math.min(H, 300) } });
  await browser.close();
  const r = { tag, url, W, H, ...res, fetched: [...new Set(fetched)], hover, errors };
  fs.writeFileSync(path.join(out, `${tag}.json`), JSON.stringify(r, null, 1));
  console.log(JSON.stringify(r));
})().catch(e => { console.error(e); process.exit(1); });
