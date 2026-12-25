// M10 F3 (B3): real frames on Xvfb (kiosk, x11grab 60 fps lossless) of a chip switch with a placeholder picture in view
// at the kept place. Records: the old page, the switch, the settled new page, then two references at the same place: the
// new page with that picture replaced by a transparent pixel (its placeholder), and the same with the placeholder removed (flat). The picture's
// box (CSS px) and the marks go to marks.json; m10-frames.py classifies the frames in the box.
// OUT, PORT, PHONE, PIECE, FROM, TO, FRAC, MODE = warm | cut | cold | rm
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs'); const { spawn } = require('child_process'); const fs = require('fs');
const OUT = process.env.OUT, port = process.env.PORT || 8821, PH = !!process.env.PHONE, MODE = process.env.MODE || 'warm';
const PIECE = process.env.PIECE || 'hemisphere', FROM = process.env.FROM || 'ember', TO = process.env.TO || 'dust', FRAC = +(process.env.FRAC || 0.1);
fs.mkdirSync(OUT, { recursive: true });
(async () => {
  const b = await chromium.launch(require('./real.js').launchOpts({ headed: true, display: process.env.DISPLAY, extraArgs: ['--kiosk', '--window-position=0,0'].concat(PH ? ['--force-device-scale-factor=2'] : []) }));
  const ctx = await b.newContext(Object.assign(PH ? { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, hasTouch: true } : { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 }, MODE === 'rm' ? { reducedMotion: 'reduce' } : {}));
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', e => console.log('MARK reveal ' + location.pathname + ' vt=' + !!e.viewTransition + ' ' + Date.now())); });
  await inject(ctx);
  const p = await ctx.newPage(); const marks = []; const M = s => marks.push([s, Date.now()]); p.on('console', m => { const t = m.text(); if (t.startsWith('MARK')) { const a = t.split(' '); marks.push([a.slice(1, -1).join(' '), +a[a.length - 1]]); } });
  const cdp = await ctx.newCDPSession(p); await cdp.send('Network.enable');
  const U = `http://127.0.0.1:${port}/${PIECE}/`;
  if (MODE !== 'cold') { await p.goto(U + TO, { waitUntil: 'load' }); await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 300) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } }); await p.waitForTimeout(400); }
  await p.goto(U + FROM, { waitUntil: 'load' }); await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 300) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } }); await p.waitForTimeout(300);
  await p.evaluate(([fr, sy]) => { const n = document.querySelector('nav.chips'); scrollTo({ top: sy !== '' ? +sy : Math.max(0, n.getBoundingClientRect().top + scrollY - fr * innerHeight), behavior: 'instant' }); }, [FRAC, process.env.SY || '']); await p.waitForTimeout(600);
  if (MODE === 'cold') { await cdp.send('Network.clearBrowserCache'); await cdp.send('Network.setCacheDisabled', { cacheDisabled: true }); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 0.75e6 / 8 }); }
  const chip = await p.evaluate(to => { const r = document.querySelector(`nav.chips a[href$="/${to}"]`).getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, TO);
  const W = PH ? [780, 1328] : [1280, 720], Y0 = PH ? 174 : 87;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', '60', '-video_size', `${W[0]}x${W[1]}`, '-i', `${process.env.DISPLAY}+0,${Y0}`, '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'ultrafast', OUT + '/v.mkv']);
  await p.waitForTimeout(1200); M('ref-old');
  await p.waitForTimeout(300); M('press'); const psi = () => +/some .*total=(\d+)/.exec(fs.readFileSync('/proc/pressure/cpu', 'utf8'))[1]; const ps0 = psi(); let stall = null; setTimeout(() => { stall = (psi() - ps0) / 1000; }, 400);
  if (PH) await p.touchscreen.tap(chip.x, chip.y);
  else { await p.mouse.move(chip.x, chip.y); await p.mouse.down(); await p.mouse.up(); if (MODE === 'cut') for (let i = 0; i < 40; i++) { await p.mouse.move(chip.x + i * 5, chip.y + i * 3); await p.waitForTimeout(8); } }
  await p.waitForURL('**/' + TO, { timeout: 20000 }); await p.waitForTimeout(MODE === 'cold' ? 6000 : 1600); M('ref-new');
  const sy = await p.evaluate(() => scrollY);
  const box = await p.evaluate(() => { let best = null; for (const i of document.querySelectorAll('.fact-row .fig > img:first-child')) { const r = i.getBoundingClientRect(); const a = Math.max(0, Math.min(r.right, innerWidth) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, innerHeight) - Math.max(r.top, 0)); if (a > 0 && (!best || a > best.a)) best = { a, src: i.getAttribute('src'), ground: getComputedStyle(i.parentElement).getPropertyValue('--ground').trim(), l: Math.max(r.left, 0), t: Math.max(r.top, 0), r: Math.min(r.right, innerWidth), b: Math.min(r.bottom, innerHeight) }; } return best; });
  await p.waitForTimeout(400);
  // references at the same place: the picture blocked (placeholder), then the placeholder removed (flat)
  if (MODE === 'cold') { await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 }); }
  // the picture answered with a transparent pixel (not blocked: a broken picture draws its icon and alt text)
  const PX = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==', 'base64');
  if (box) { await ctx.route('**/' + box.src.split('/').pop(), r => r.fulfill({ status: 200, contentType: 'image/png', body: PX })); await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
    await p.goto(U + TO, { waitUntil: 'load' }); await p.evaluate(y => scrollTo({ top: y, behavior: 'instant' }), sy); await p.waitForTimeout(1500); M('ref-ph');
    await p.addStyleTag({ content: '.fig.ph > img:first-child { background: none !important; color: transparent !important; }' }); await p.waitForTimeout(800); M('ref-flat'); }
  await p.waitForTimeout(300); ff.stdin.write('q'); await new Promise(r => ff.on('close', r));
  fs.writeFileSync(OUT + '/marks.json', JSON.stringify({ marks, box, sy, PH, MODE, stall, scale: PH ? 2 : 1, W })); await b.close(); })();
