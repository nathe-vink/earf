// (M9) as d-frames.cjs, with CPU=n (CPU throttling, n x) and the phone via PHONE; real frames: headed chromium on Xvfb, x11grab at 60 fps; ember top -> scroll -> chip to dust -> back -> forward
// writes OUT/v.mkv and OUT/marks.json (wall-clock marks); d-frames.py classifies frames
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs'); const { spawn } = require('child_process'); const fs = require('fs');
const OUT = process.env.OUT, port = process.env.PORT || 8821, PH = !!process.env.PHONE; fs.mkdirSync(OUT, { recursive: true });
const W = PH ? { width: 390, height: 664 } : { width: 1280, height: 720 }, Y = +(process.env.Y || 900);
(async () => {
  const b = await chromium.launch({ headless: false, channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: ['--window-position=0,0', `--window-size=${W.width + 40},${W.height + 200}`] });
  const ctx = await b.newContext({ viewport: W, deviceScaleFactor: 1, isMobile: false }); await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
    addEventListener('pageshow', e => console.log('MARK pageshow ' + e.persisted + ' ' + location.pathname + ' ' + Date.now())); addEventListener('pageswap', e => console.log('MARK pageswap ' + location.pathname + ' ' + Date.now())); addEventListener('pagereveal', e => console.log('MARK pagereveal ' + location.pathname + ' ' + Date.now())); });
  await inject(ctx); const p = await ctx.newPage(); if (+process.env.CPU > 1) { const cdp = await ctx.newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: +process.env.CPU }); } const marks = []; const M = s => marks.push([s, Date.now()]);
  p.on('console', m => { const t = m.text(); if (t.startsWith('MARK')) { const a = t.split(' '); marks.push([a.slice(1, -1).join(' '), +a[a.length - 1]]); } });
  await p.goto(`http://127.0.0.1:${port}/tropos/ember`, { waitUntil: 'load' }); await p.waitForTimeout(800);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', '60', '-video_size', `${W.width + 40}x${W.height + 200}`, '-i', process.env.DISPLAY + '+0,0', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'ultrafast', OUT + '/v.mkv']);
  let t0 = 0; ff.stderr.on('data', d => process.stderr.write(d));
  await p.waitForTimeout(1500); M('rec-ref-top'); await p.waitForTimeout(700);
  const yy = await p.evaluate(() => { const r = document.querySelector('nav.chips a[href="/tropos/dust"]').getBoundingClientRect(); const y = Math.max(0, Math.round(r.top + scrollY - 20)); document.documentElement.style.scrollBehavior = 'auto'; scrollTo(0, y); return y; }); M('Y ' + yy); await p.waitForTimeout(700); M('rec-ref-scrolled'); await p.waitForTimeout(500);
  M('click ' + await p.evaluate(() => scrollY)); await p.click('nav.chips a[href="/tropos/dust"]'); await p.waitForTimeout(1500); M('rec-ref-dust'); await p.waitForTimeout(500);
  M('back'); await p.goBack({ waitUntil: 'commit' }); await p.waitForTimeout(1500); M('after-back');
  const sy = await p.evaluate(() => scrollY); M('fwd'); await p.goForward({ waitUntil: 'commit' }); await p.waitForTimeout(1500); M('end');
  ff.stdin.write('q'); await new Promise(r => ff.on('close', r));
  fs.writeFileSync(OUT + '/marks.json', JSON.stringify({ marks, sy, W })); await b.close(); })();
