// Owner clip for the keep-your-place fade: phone-size headed window (real device ratio 2, 390x664, touch, no cursor),
// back/forward cache ON, paint holding ON. Scrolled down to the colors: tap Dust, tap Acid, then Back. x11grab at 60 fps.
// usage: node rec_keep.js <base> <outdir> <rep> <display>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn, execFileSync } = require('child_process');
const T = '/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/ownerclip/tools';
const { launchOpts } = require(T + '/real');
const [BASE, OUT, REP, DISP] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const SW = 1300, SH = 1900;
(async () => {
  const dir = path.join(OUT, `run-${REP}`); fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(launchOpts({ headed: true, display: DISP, extraArgs: ['--force-device-scale-factor=2', '--window-position=0,0', '--window-size=600,900'] }));
  const ctx = await b.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
    const lg = o => { try { const a = JSON.parse(sessionStorage.getItem('__lg') || '[]'); a.push(Object.assign({ p: location.pathname, t: Date.now(), sy: Math.round(scrollY) }, o)); sessionStorage.setItem('__lg', JSON.stringify(a)); } catch (x) {} };
    addEventListener('pageshow', e => lg({ ev: 'show', persisted: e.persisted }), true);
    addEventListener('pagereveal', e => { const t = e.viewTransition; lg({ ev: 'reveal', vt: !!t }); if (t) t.finished.then(() => lg({ ev: 'finished' }), () => lg({ ev: 'finRej' })); }, true); });
  const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p);
  for (const c of ['dust', 'acid', 'ember']) { await p.goto(`${BASE}/hemisphere/${c}`, { waitUntil: 'load' }); await sleep(600); }   // warm: pictures cached
  await p.goto(`${BASE}/hemisphere/ember`, { waitUntil: 'load' }); await sleep(1500);
  const shot = path.join(dir, 'shot.png'); await p.screenshot({ path: shot });
  execFileSync('ffmpeg', ['-v', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-video_size', `${SW}x${SH}`, '-i', `${DISP}+0,0`, '-frames:v', '1', '-y', path.join(dir, 'full.png')]);
  const off = JSON.parse(execFileSync('/usr/bin/python3', ['-I', path.join(T, 'locate.py'), shot, path.join(dir, 'full.png')]).toString());
  const W = 780, H = 1328;
  const y = await p.evaluate(() => { const ch = document.querySelectorAll('nav.chips a'); const last = ch[ch.length - 1].getBoundingClientRect();
    window.scrollBy(0, Math.max(0, last.bottom - innerHeight + 24)); return scrollY; });
  await sleep(800);
  const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-framerate', '60', '-video_size', `${W}x${H}`, '-i', `${DISP}+${off.x},${off.y}`,
    '-t', '6.0', '-c:v', 'libx264rgb', '-preset', 'ultrafast', '-qp', '0', '-y', path.join(dir, 'cap.mkv')], { stdio: ['ignore', 'ignore', 'pipe'] });
  const t0 = Date.now(); await sleep(800);
  const tTap1 = Date.now(); await p.locator('nav.chips a[data-c="dust"]').tap();
  await p.waitForURL('**/hemisphere/dust'); await sleep(1400);
  const tTap2 = Date.now(); await p.locator('nav.chips a[data-c="acid"]').tap();
  await p.waitForURL('**/hemisphere/acid'); await sleep(1400);
  const h = await cdp.send('Page.getNavigationHistory'); const tBack = Date.now();
  await cdp.send('Page.navigateToHistoryEntry', { entryId: h.entries[h.currentIndex - 1].id });
  await new Promise(r => ff.on('exit', r));
  const log = await p.evaluate(() => JSON.parse(sessionStorage.getItem('__lg') || '[]'));
  const st = await p.evaluate(() => ({ u: location.pathname, sy: scrollY }));
  fs.writeFileSync(path.join(dir, 'meta.json'), JSON.stringify({ REP, off, y, t0, tTap1, tTap2, tBack, st, log, chromium: b.version() }, null, 1));
  console.log(REP, 'off', JSON.stringify(off), 'scroll', y, JSON.stringify(st), log.map(x => `${x.p.split('/').pop()}:${x.ev}${x.vt ? '+vt' : ''}${x.persisted ? '+P' : ''}:${x.sy}`).join(' '));
  await b.close();
})().catch(e => { console.error('ERR', e && e.stack || e); process.exit(1); });
