// Owner clip: what a phone-sized headed window shows when you switch color from partway down (chip), then go back.
// Back/forward cache ON, paint holding ON (real.js). Real device pixel ratio 2 (forced at launch) + 390x664 viewport emulation,
// touch taps, no cursor. The viewport region of the screen is recorded with ffmpeg x11grab at 60 fps.
// usage: node rec_back.js <base> <outdir> <rep> <display> [from=ember] [to=dust] [cpu=1]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn, execFileSync } = require('child_process');
const { launchOpts } = require('./real');
const [BASE, OUT, REP, DISP, FROM = 'ember', TO = 'dust', CPU = '1'] = process.argv.slice(2);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const SW = 1300, SH = 1900;
(async () => {
  const dir = path.join(OUT, `run-${REP}`); fs.mkdirSync(dir, { recursive: true });
  const b = await chromium.launch(launchOpts({ headed: true, display: DISP, extraArgs: ['--force-device-scale-factor=2', '--window-position=0,0', '--window-size=600,900'] }));
  const ctx = await b.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
    addEventListener('pageshow', e => { try { const a = JSON.parse(sessionStorage.getItem('__bf') || '[]'); a.push({ p: location.pathname, t: Date.now(), persisted: e.persisted, sy: scrollY, tf: document.body.style.transform }); sessionStorage.setItem('__bf', JSON.stringify(a)); } catch (x) {} }, true); });
  const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p);
  for (const c of [TO, FROM]) { await p.goto(`${BASE}/hemisphere/${c}`, { waitUntil: 'load' }); await sleep(600); }   // warm: pictures cached
  await p.goto(`${BASE}/hemisphere/${FROM}`, { waitUntil: 'load' }); await sleep(1500);
  // locate the viewport on the screen: match a patch of a CDP screenshot against one full-screen grab
  const shot = path.join(dir, 'shot.png'); await p.screenshot({ path: shot });
  execFileSync('ffmpeg', ['-v', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-video_size', `${SW}x${SH}`, '-i', `${DISP}+0,0`, '-frames:v', '1', '-y', path.join(dir, 'full.png')]);
  const off = JSON.parse(execFileSync('/usr/bin/python3', ['-I', path.join(__dirname, 'locate.py'), shot, path.join(dir, 'full.png')]).toString());
  const W = 780, H = 1328;
  const grab1 = f => execFileSync('ffmpeg', ['-v', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-video_size', `${W}x${H}`, '-i', `${DISP}+${off.x},${off.y}`, '-frames:v', '1', '-y', path.join(dir, f)]);
  grab1('top.png');
  const y = await p.evaluate(() => { const ch = document.querySelectorAll('nav.chips a'); const last = ch[ch.length - 1].getBoundingClientRect();
    window.scrollBy(0, Math.max(0, last.bottom - innerHeight + 24)); return scrollY; });
  await sleep(700); grab1('scrolled.png');
  const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-framerate', '60', '-video_size', `${W}x${H}`, '-i', `${DISP}+${off.x},${off.y}`,
    '-t', '5.2', '-c:v', 'libx264rgb', '-preset', 'ultrafast', '-qp', '0', '-y', path.join(dir, 'cap.mkv')], { stdio: ['ignore', 'ignore', 'pipe'] });
  const t0 = Date.now(); await sleep(700);
  const tTap = Date.now(); await p.locator(`nav.chips a[data-c="${TO}"]`).tap();
  await p.waitForURL(`**/hemisphere/${TO}`); await sleep(1800);
  if (CPU !== '1') await cdp.send('Emulation.setCPUThrottlingRate', { rate: Number(CPU) });
  const h = await cdp.send('Page.getNavigationHistory'); const tBack = Date.now();
  await cdp.send('Page.navigateToHistoryEntry', { entryId: h.entries[h.currentIndex - 1].id });
  await new Promise(r => ff.on('exit', r));
  if (CPU !== '1') await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  await sleep(300); grab1('after.png');
  const log = await p.evaluate(() => JSON.parse(sessionStorage.getItem('__bf') || '[]'));
  const st = await p.evaluate(() => ({ u: location.pathname, sy: scrollY, tf: document.body.style.transform }));
  // the page left (TO) at its top, for the classifier
  fs.writeFileSync(path.join(dir, 'meta.json'), JSON.stringify({ REP, FROM, TO, CPU, off, y, t0, tTap, tBack, st, log, chromium: b.version() }, null, 1));
  console.log(REP, 'cpu', CPU, 'off', JSON.stringify(off), 'scroll', y, JSON.stringify(st), log.filter(x => x.persisted).map(x => `${x.p}:P:${Math.round(x.sy)}:${x.tf || '-'}`).join(' '));
  await b.close();
})().catch(e => { console.error('ERR', e && e.stack || e); process.exit(1); });
