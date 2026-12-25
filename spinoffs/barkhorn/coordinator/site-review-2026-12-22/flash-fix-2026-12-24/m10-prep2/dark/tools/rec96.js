// e96/dark recorder (copy of f3probe rec95.js; changes: display :911 (env DISP), mode gcold = glide with no warm-up of the
// target colour, the computed html/body backgrounds and the load at start/press/end logged, no in-run load wait (the batch
// waits)). Original header follows.
// f3probe recorder: one WARM chip switch per invocation, headed Chromium on Xvfb :965 (real.js: back/forward cache ON,
// paint holding ON), phone at a real ratio of 2 (forced + dsf 2, touch). Warm = the target colour was opened first and
// scrolled to the case depth (its pictures there loaded and decoded), then the start colour, scrolled to S, pictures in
// view loaded and decoded. 60 fps lossless x11grab of the viewport through the press, the switch and ~1.3 s of rest.
// modes: fade (pointer stays on the chip / plain tap), glide (desktop: 40 pointer moves every 10 ms, +6/+4 px, right
//        after the release, through the commit), rm (reducedMotion 'reduce': no fade), time (no video; the page calls
//        decode() on every picture in view at the first frame after reveal and logs when all resolved),
//        holdclick (V1 check: no warm-up of the target, its pictures held 700 ms by CDP Fetch, so the hold runs to its
//        cap; a second mouse click lands during the hold; arg CLICK = chip colour or 'light', DELAY = ms after commit)
// usage: node rec95.js <base> <outdir> <tag> <case> <mode> [CLICK] [DELAY]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn, execFileSync, spawnSync } = require('child_process');
const { launchOpts } = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8c-critic/tools/real.js');
const init = require('./inst.js');
const [BASE, OUT, TAG, CASE, MODE, CLICK = 'smoke', DELAY = '60'] = process.argv.slice(2);
const C = require('./cases.json')[CASE];
const DISP = process.env.DISP || ':911';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const DEV = { d: { dsf: 1, vw: 1280, vh: 720, win: '1300,900', mobile: false }, p: { dsf: 2, vw: 390, vh: 664, win: '600,900', mobile: true } }[C.dev];
const SW = 1600, SH = 2100;
const VIDEO = MODE !== 'time' && MODE !== 'holdclick';
function loadavg() { return parseFloat(fs.readFileSync('/proc/loadavg', 'utf8').split(' ')[0]); }
async function settle(p) {   // in-view pictures loaded and decoded, fonts ready
  await p.evaluate(async () => { await document.fonts.ready; const to = ms => new Promise(r => setTimeout(r, ms));
    for (const i of document.images) { const r = i.getBoundingClientRect(); if (r.width > 0 && r.bottom > 0 && r.top < innerHeight) { for (let k = 0; k < 60 && !i.complete; k++) await to(25); await Promise.race([i.decode().catch(() => {}), to(1500)]); } } });
}
(async () => {
  const loadStart = fs.readFileSync('/proc/loadavg', 'utf8').trim();
  const dir = path.join(OUT, TAG); fs.mkdirSync(dir, { recursive: true });
  const args = ['--window-position=0,0', `--window-size=${DEV.win}`];
  if (DEV.dsf !== 1) args.unshift(`--force-device-scale-factor=${DEV.dsf}`);
  const b = await chromium.launch(launchOpts({ headed: true, display: DISP, extraArgs: args }));
  const ctx = await b.newContext({ viewport: { width: DEV.vw, height: DEV.vh }, deviceScaleFactor: DEV.dsf, isMobile: DEV.mobile, hasTouch: DEV.mobile, reducedMotion: MODE === 'rm' ? 'reduce' : 'no-preference' });
  await ctx.addInitScript(init);
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 200)); });
  const reqs = []; p.on('request', r => reqs.push([Date.now(), r.url().replace(BASE, ''), r.resourceType()]));
  const U = c => `${BASE}/${C.piece}/${c}`;
  if (MODE !== 'holdclick' && MODE !== 'gcold') { await p.goto(U(C.to), { waitUntil: 'load' }); await p.evaluate(y => scrollTo(0, y), C.S); await sleep(300); await settle(p); await sleep(200); }
  await p.goto(U(C.from), { waitUntil: 'load' });
  await p.evaluate(y => scrollTo(0, y), C.S); await sleep(400); await settle(p); await sleep(500);
  const W = DEV.vw * DEV.dsf, H = DEV.vh * DEV.dsf;
  let off = null;
  if (VIDEO) {
    const shot = path.join(dir, 'shot.png'); await p.screenshot({ path: shot });
    const full = path.join(dir, 'full.png');
    execFileSync('ffmpeg', ['-v', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-video_size', `${SW}x${SH}`, '-i', `${DISP}+0,0`, '-frames:v', '1', '-y', full]);
    off = JSON.parse(execFileSync('/usr/bin/python3', ['-I', path.join(__dirname, 'locate.py'), shot, full]).toString());
    fs.unlinkSync(full);
  }
  const grab1 = f => execFileSync('ffmpeg', ['-v', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-video_size', `${W}x${H}`, '-i', `${DISP}+${off.x},${off.y}`, '-frames:v', '1', '-y', path.join(dir, f)]);
  const sel = `nav.chips a[data-c="${C.to}"]`;
  const bb = await p.locator(sel + ' i').boundingBox();
  const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
  if (!DEV.mobile) { await p.mouse.move(cx, cy); await sleep(350); }
  const sy = await p.evaluate(() => scrollY);
  const ct0 = await p.evaluate(() => document.querySelector('nav.chips').getBoundingClientRect().top);
  if (VIDEO) grab1('oldS.png');
  await p.evaluate(m => { sessionStorage.setItem('__f3', '[]'); if (m === 'time') sessionStorage.setItem('__f3dec', '1'); else sessionStorage.removeItem('__f3dec'); }, MODE);
  let cdp = null, held = [];
  if (MODE === 'holdclick' && process.env.NOFETCH !== '1') {   // NOFETCH=1: same press, no request held (control)
    cdp = await ctx.newCDPSession(p);
    await cdp.send('Fetch.enable', { patterns: [{ urlPattern: `*/${C.piece}-${C.to}*.webp*`, requestStage: 'Request' }] });   // the target colour's pictures (hero, unlit, lazy ones), never loaded before
    cdp.on('Fetch.requestPaused', e => { held.push([Date.now(), e.request.url.replace(BASE, '')]); setTimeout(() => cdp.send('Fetch.continueRequest', { requestId: e.requestId }).catch(() => {}), 700); });
  }
  let ff = null, ffDone = null, ferr = '';
  if (VIDEO) {
    ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'info', '-nostats', '-f', 'x11grab', '-draw_mouse', '0', '-framerate', '60', '-video_size', `${W}x${H}`, '-i', `${DISP}+${off.x},${off.y}`,
      '-t', '2.0', '-c:v', 'libx264rgb', '-preset', 'ultrafast', '-qp', '0', '-y', path.join(dir, 'cap.mkv')], { stdio: ['ignore', 'ignore', 'pipe'] });
    ff.stderr.on('data', d => ferr += d); ffDone = new Promise(r => ff.on('exit', r));
    await sleep(600);
  }
  const loadAtPress = fs.readFileSync('/proc/loadavg', 'utf8').trim();
  const tPress = Date.now(); let tUp = null, tCommit = null, tClick = null, clickAt = null;
  if (DEV.mobile) await p.touchscreen.tap(cx, cy);
  else {
    await p.mouse.down(); await sleep(40); await p.mouse.up(); tUp = Date.now();
    if (MODE === 'glide' || MODE === 'gcold') { for (let i = 1; i <= 40; i++) { await p.mouse.move(cx + i * 6, cy + i * 4); await sleep(10); } }
  }
  if (MODE === 'holdclick') {
    await p.waitForURL(u => u.pathname === `/${C.piece}/${C.to}`, { timeout: 15000, waitUntil: 'commit' }); tCommit = Date.now();
    await sleep(Number(DELAY));
    if (CLICK === 'light') { clickAt = await p.evaluate(() => { const r = document.querySelector('button.light').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }); }
    else { clickAt = [cx + (['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'].indexOf(CLICK) - ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'].indexOf(C.to)) * 69.75, cy]; }
    tClick = Date.now(); await p.mouse.move(clickAt[0], clickAt[1]); await p.mouse.down(); await sleep(40); await p.mouse.up();
    await sleep(2500);
  } else await p.waitForURL(u => u.pathname === `/${C.piece}/${C.to}`, { timeout: 15000 });
  const rec = { TAG, CASE, C, MODE, BASE, loadStart, off, W, H, sy, ct0, bb, tPress, tUp, tCommit, tClick, clickAt, CLICK, DELAY, held, loadAtPress, chromium: b.version() };
  if (VIDEO) {
    await ffDone; rec.ferr = ferr.split('\n').filter(l => /error|start:/i.test(l)).join('\n');
    const m = /start: (\d+\.\d+)/.exec(ferr); rec.tStart = m ? Math.round(parseFloat(m[1]) * 10000) / 10 : null;
    grab1('end.png');
  } else await sleep(MODE === 'time' ? 900 : 0);
  // the page at rest: every picture's box (document order index k = the k logged in the page), the chips row
  rec.rest = await p.evaluate(() => ({ u: location.pathname, sy: scrollY, ct: document.querySelector('nav.chips') ? document.querySelector('nav.chips').getBoundingClientRect().top : null,
    chips: (() => { const r = document.querySelector('nav.chips').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })(),
    imgs: [...document.images].map((i, k) => { const r = i.getBoundingClientRect(); return { k, src: (i.currentSrc || i.src || '').split('/').pop(), lz: i.getAttribute('loading'), dec: i.getAttribute('decoding'), c: i.complete, r: [r.left, r.top, r.right, r.bottom] }; }),
    bg: { html: getComputedStyle(document.documentElement).backgroundColor, body: getComputedStyle(document.body).backgroundColor, scheme: getComputedStyle(document.documentElement).colorScheme, main: (() => { const m = document.querySelector('main'); return m ? getComputedStyle(m).backgroundColor : null; })(), docH: document.documentElement.scrollHeight },
    cls: document.documentElement.className, hs: document.documentElement.getAttribute('style'), light: document.querySelector('button.light') ? document.querySelector('button.light').getAttribute('aria-pressed') : null }));
  rec.log = await p.evaluate(() => JSON.parse(sessionStorage.getItem('__f3') || '[]'));
  rec.reqs = reqs.filter(r => r[0] >= tPress - 50);
  rec.errs = errs;
  rec.loadEnd = fs.readFileSync('/proc/loadavg', 'utf8').trim();
  if (VIDEO) {
    const o = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', path.join(dir, 'cap.mkv')]).stdout.toString();
    const ts = o.split(/\s+/).filter(Boolean).map(x => parseFloat(x.replace(/,$/, ''))).sort((a, b) => a - b);
    rec.nframes = ts.length; rec.gaps = [];
    for (let i = 1; i < ts.length; i++) { const d = (ts[i] - ts[i - 1]) * 1000; if (d > 25 || d < 8) rec.gaps.push([i, Math.round(d * 10) / 10]); }
  }
  fs.writeFileSync(path.join(dir, 'meta.json'), JSON.stringify(rec, null, 1));
  const lg = rec.log.filter(e => e.p === `/${C.piece}/${C.to}`), g = n => (lg.find(e => e.ev === n) || {}).t;
  const rv = lg.find(e => e.ev === 'pagereveal') || {};
  const T = x => x ? Math.round(x - tPress) : '-';
  const dec = lg.find(e => e.ev === 'decAll');
  console.log(TAG, CASE, MODE, 'S', sy, 'vt', rv.vt, 'reveal', T(g('pagereveal')), 'holdOn', T(g('holdOn')), 'holdOff', T(g('holdOff')), 'ready', T(g('ready')), 'finished', T(g('finished')),
    dec ? 'decAll+' + dec.fromReveal : '', 'rest', JSON.stringify({ u: rec.rest.u, sy: rec.rest.sy, ct: rec.rest.ct, cls: rec.rest.cls, hs: rec.rest.hs }), 'gaps', rec.gaps ? rec.gaps.length : '-', 'errs', errs.length, errs.join(' | ').slice(0, 200), VIDEO && !rec.tStart ? 'NO-START' : '', 'load', loadStart.split(' ')[0], loadAtPress.split(' ')[0], rec.loadEnd.split(' ')[0], 'bg', JSON.stringify(rec.rest.bg));
  await b.close();
})().catch(e => { console.error('ERR', TAG, e && e.stack || e); process.exit(1); });
