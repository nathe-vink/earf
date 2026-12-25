// e96/press: a second desktop mouse press during the colour-switch fade, M9 (and variants) against M7C.
// One batch = one headed Chromium on Xvfb :901 (real.js: back/forward cache ON, paint holding ON, channel chromium),
// one context (HTTP cache warm across runs), one page. Desktop 1280x720, dsf 1.
// Per run: [warm: the target colour was opened once per base+piece, scrolled to S, pictures in view decoded]
//   goto start colour, scroll S, settle; pointer to the second target and REST (no motion afterwards);
//   focus the first chip (preventScroll) and press Enter (CDP key) = first activation (t=0);
//   at t=off: mouse press on the second target, held DUR ms (CDP Input.dispatchMouseEvent, or real X11 via a
//   streaming `xdotool -`); then 1.1 s of rest; read the effect (URL, details open, aria-pressed) and the log.
// Init script adds only: pageswap, pagereveal (+ the transition's finished promise) and window-capture listeners for
// pointerdown, mousedown, pointerup, mouseup, click (log only; they never change targeting or default actions).
// usage: node press.js <batch.json> <out.jsonl>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { launchOpts } = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8c-critic/tools/real.js');
const BATCH = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const OUT = process.argv[3];
const DISP = ':901', INPUT = BATCH.input;  // 'cdp' | 'x11'
const now = () => performance.timeOrigin + performance.now();
const sleep = ms => new Promise(r => setTimeout(r, ms));
const r1 = x => x == null ? null : Math.round(x * 10) / 10;
function load1() { return parseFloat(fs.readFileSync('/proc/loadavg', 'utf8').split(' ')[0]); }

function init() {
  try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
  const T = () => performance.timeOrigin + performance.now();
  const L = o => { try { const a = JSON.parse(sessionStorage.getItem('__pl') || '[]'); a.push(o); sessionStorage.setItem('__pl', JSON.stringify(a)); } catch (x) {} };
  const P = () => location.pathname;
  addEventListener('pageswap', e => L({ ev: 'pageswap', p: P(), t: T(), vt: !!e.viewTransition }), true);
  addEventListener('pagereveal', e => {
    const t = e.viewTransition; L({ ev: 'pagereveal', p: P(), t: T(), vt: !!t, sy: scrollY, rs: document.readyState });
    if (t) t.finished.then(() => L({ ev: 'finished', p: P(), t: T() }), () => L({ ev: 'finishedRej', p: P(), t: T() }));
  }, true);
  const desc = n => { if (!n || !n.tagName) return n === document ? 'DOC' : String(n && n.nodeName);
    const a = n.closest ? n.closest('a[href],button,summary') : null;
    return n.tagName + (a ? '<' + a.tagName + (a.getAttribute('data-c') ? ':' + a.getAttribute('data-c') : '') + (a.classList && a.classList.contains('light') ? ':light' : '') + (a.getAttribute('href') && !a.getAttribute('data-c') ? '[' + a.getAttribute('href').slice(0, 30) + ']' : '') + '>' : ''); };
  const avt = () => { try { return document.documentElement.matches(':active-view-transition') ? 1 : 0; } catch (x) { return -1; } };
  for (const ty of ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'click'])
    addEventListener(ty, e => L({ ev: ty, p: P(), t: T(), ts: performance.timeOrigin + e.timeStamp, tg: desc(e.target), tr: e.isTrusted, b: e.button, bs: e.buttons, x: e.clientX, y: e.clientY, avt: avt() }), true);
}

async function settle(p) {   // fonts ready, in-view pictures loaded and decoded
  await p.evaluate(async () => { await document.fonts.ready; const to = ms => new Promise(r => setTimeout(r, ms));
    for (const i of document.images) { const r = i.getBoundingClientRect(); if (r.width > 0 && r.bottom > 0 && r.top < innerHeight) { for (let k = 0; k < 60 && !i.complete; k++) await to(25); await Promise.race([i.decode().catch(() => {}), to(1500)]); } } });
}

(async () => {
  const args = ['--window-position=0,0', '--window-size=1300,900'];
  const b = await chromium.launch(launchOpts({ headed: true, display: DISP, extraArgs: args }));
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1, reducedMotion: 'no-preference' });
  await ctx.addInitScript(init);
  if (BATCH.diag) await ctx.addInitScript(function diag() {   // diagnostic runs only: moves (with buttons), VT ready, frame ticks after reveal
    const T = () => performance.timeOrigin + performance.now();
    const L = o => { try { const a = JSON.parse(sessionStorage.getItem('__pl') || '[]'); a.push(o); sessionStorage.setItem('__pl', JSON.stringify(a)); } catch (x) {} };
    for (const ty of ['pointermove', 'mousemove', 'pointercancel', 'lostpointercapture']) addEventListener(ty, e => L({ ev: ty, p: location.pathname, t: T(), tg: e.target && e.target.tagName, bs: e.buttons, tr: e.isTrusted }), true);
    addEventListener('pagereveal', e => { const t = e.viewTransition; if (!t) return; const t0 = T();
      t.ready.then(() => L({ ev: 'ready', p: location.pathname, t: T() }), () => {});
      const tick = () => { L({ ev: 'raf', p: location.pathname, t: T() }); if (T() - t0 < 160) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }, true);
  });
  const p = await ctx.newPage(); let errs = [];
  p.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 200)); });
  const cdp = await ctx.newCDPSession(p);
  const xdo = spawn('xdotool', ['-'], { env: Object.assign({}, process.env, { DISPLAY: DISP }), stdio: ['pipe', 'ignore', 'pipe'] });
  let xerr = ''; xdo.stderr.on('data', d => xerr += d);
  const X = line => xdo.stdin.write(line + '\n');
  fs.appendFileSync(OUT, JSON.stringify({ kind: 'batch', input: INPUT, chromium: b.version(), xdoPid: xdo.pid, t: Date.now() }) + '\n');
  // calibration (screen -> client) and parking
  let off = null;
  const first = BATCH.runs[0];
  await p.goto(`${first.base}/${first.piece}/${first.from}`, { waitUntil: 'load' });
  if (INPUT === 'x11') {
    await p.evaluate(() => { window.__mm = []; addEventListener('mousemove', e => window.__mm.push([e.clientX, e.clientY, e.screenX, e.screenY])); });
    const pts = [[400, 400], [900, 300], [640, 500]]; const est = [];
    for (const [sx, sy] of pts) { X(`mousemove ${sx} ${sy}`); await sleep(250); const m = await p.evaluate(() => window.__mm[window.__mm.length - 1]); est.push([sx, sy, m]); }
    const ox = est.map(e => e[0] - e[2][0]), oy = est.map(e => e[1] - e[2][1]);
    off = { x: ox[0], y: oy[0], all: est };
    if (!ox.every(v => v === ox[0]) || !oy.every(v => v === oy[0])) throw new Error('calibration not consistent ' + JSON.stringify(est));
    fs.appendFileSync(OUT, JSON.stringify({ kind: 'calib', off }) + '\n');
  } else { X('mousemove 1590 990'); await sleep(100); }   // real pointer parked outside the browser window
  const warm = new Set();
  for (let i = 0; i < BATCH.runs.length; i++) {
    const R = BATCH.runs[i];
    for (let w = 0; w < 300 && load1() > 3; w++) await sleep(1000);
    const la = load1(); errs = [];
    try {
      const U = c => `${R.base}/${R.piece}/${c}`;
      if (!warm.has(R.base + R.piece + R.S)) {   // warm: the target colour first, at the same depth
        await p.goto(U(R.to), { waitUntil: 'load' }); await p.evaluate(y => scrollTo(0, y), R.S); await sleep(250); await settle(p); await sleep(150);
        warm.add(R.base + R.piece + R.S);
      }
      await p.goto(U(R.from), { waitUntil: 'load' });
      await p.evaluate(y => scrollTo(0, y), R.S); await sleep(200); await settle(p); await sleep(150);
      const geo = await p.evaluate(tg => {
        const q = tg === 'chip' ? 'nav.chips a[data-c="smoke"] i' : tg === 'summary' ? 'details.all > summary' : 'button.light';
        const r = document.querySelector(q).getBoundingClientRect();
        const d = document.querySelector('details.all'), l = document.querySelector('button.light');
        return { x: r.left + r.width / 2, y: r.top + r.height / 2, box: [r.left, r.top, r.width, r.height], sy: scrollY, open: d ? d.open : null, light: l ? l.getAttribute('aria-pressed') : null,
          ct: document.querySelector('nav.chips').getBoundingClientRect().top };
      }, R.target);
      const cx = Math.round(geo.x), cy = Math.round(geo.y);
      // rest the pointer over the second target (a 1 px nudge so the page has a hover there), then no motion
      if (INPUT === 'x11') { X(`mousemove ${cx + off.x + 1} ${cy + off.y}`); await sleep(40); X(`mousemove ${cx + off.x} ${cy + off.y}`); }
      else { await cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: cx + 1, y: cy, button: 'none', buttons: 0 }); await sleep(40); await cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: cx, y: cy, button: 'none', buttons: 0 }); }
      await sleep(300);
      await p.evaluate(c => { const a = document.querySelector(`nav.chips a[data-c="${c}"]`); a.focus({ preventScroll: true }); sessionStorage.setItem('__pl', '[]'); }, R.to);
      await sleep(50);
      // first activation: Enter on the focused chip (not awaited, so the press time is not held up by acks)
      const tAct = now();
      const kp = p.keyboard.press('Enter').catch(e => 'kerr ' + e);
      let wait = tAct + R.off - now(); if (wait > 1) await sleep(wait - 1); while (now() < tAct + R.off) {}
      const tDown = now(); let ackDown = null, ackUp = null, tUp = null;
      if (INPUT === 'x11') { X('mousedown 1'); }
      else cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: cx, y: cy, button: 'left', buttons: 1, clickCount: 1 }).then(() => ackDown = now(), e => ackDown = 'err ' + e);
      wait = tDown + R.dur - now(); if (wait > 1) await sleep(wait - 1); while (now() < tDown + R.dur) {}
      tUp = now();
      if (INPUT === 'x11') { X('mouseup 1'); }
      else cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: cx, y: cy, button: 'left', buttons: 0, clickCount: 1 }).then(() => ackUp = now(), e => ackUp = 'err ' + e);
      const kres = await kp;
      let tNudge = null;
      if (R.nudge) {   // optional: the pointer moves 4 px right, R.nudge ms after the release (a user moving on)
        const w2 = tUp + R.nudge - now(); if (w2 > 0) await sleep(w2);
        tNudge = now();
        if (INPUT === 'x11') X(`mousemove ${cx + off.x + 4} ${cy + off.y}`);
        else cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: cx + 4, y: cy, button: 'none', buttons: 0 }).catch(() => {});
      }
      let tAgain = null;
      if (R.again) {   // diagnostic: a second real press on the same point, R.again ms after the first release
        const w3 = tUp + R.again - now(); if (w3 > 0) await sleep(w3);
        tAgain = now();
        if (INPUT === 'x11') { X('mousedown 1'); await sleep(R.dur); X('mouseup 1'); }
        else { cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: cx + (R.nudge ? 4 : 0), y: cy, button: 'left', buttons: 1, clickCount: 1 }).catch(() => {}); await sleep(R.dur); cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: cx + (R.nudge ? 4 : 0), y: cy, button: 'left', buttons: 0, clickCount: 1 }).catch(() => {}); }
      }
      await sleep(R.post || 800);
      await p.waitForLoadState('load', { timeout: 5000 }).catch(() => {});
      await sleep(100);
      const st = await p.evaluate(([x, y]) => {
        const d = document.querySelector('details.all'), l = document.querySelector('button.light'), e = document.elementFromPoint(x, y);
        const a = e && e.closest ? e.closest('a[href],button,summary') : null;
        return { u: location.pathname, sy: scrollY, open: d ? d.open : null, light: l ? l.getAttribute('aria-pressed') : null,
          under: e ? e.tagName + (a ? '<' + a.tagName + (a.getAttribute('data-c') ? ':' + a.getAttribute('data-c') : '') + (a.classList.contains('light') ? ':light' : '') + '>' : '') : null,
          log: JSON.parse(sessionStorage.getItem('__pl') || '[]'), hl: history.length };
      }, [cx, cy]);
      const rec = Object.assign({ kind: 'run', i, input: INPUT }, R, { cx, cy, geo, tAct, tDown, tUp, tNudge, tAgain, ackDown, ackUp, kres: kres === undefined ? null : kres, la, errs: errs.slice(), st });
      fs.appendFileSync(OUT, JSON.stringify(rec) + '\n');
      const L = st.log; const rv = L.find(e => e.ev === 'pagereveal' && e.p.endsWith('/' + R.to)); const fin = L.find(e => (e.ev === 'finished' || e.ev === 'finishedRej') && e.p.endsWith('/' + R.to));
      const ck = L.find(e => e.ev === 'click' && e.p.endsWith('/' + R.from));
      const T = x => x == null ? '-' : Math.round(x - tAct);
      const evs = L.filter(e => /^(pointer|mouse)(down|up)$|^click$/.test(e.ev) && e.t > tDown - 5).map(e => `${e.ev.replace('pointer', 'p').replace('mouse', 'm')}:${e.tg}${e.tr ? '' : '*'}@${T(e.t)}/${e.p.split('/')[2].slice(0, 2)}`).join(' ');
      console.log(`${i} ${R.tree} ${R.piece} ${R.target} ${INPUT} d${R.dur} off${R.off} | click@${T(ck && ck.t)} swap@${T((L.find(e => e.ev === 'pageswap' && e.p.endsWith('/' + R.from)) || {}).t)} rev@${T(rv && rv.t)} vt${rv ? +rv.vt : '-'} fin@${T(fin && fin.t)} down@${T(tDown)} | ${st.u} open=${st.open} light=${st.light} | ${evs} ${errs.length ? 'ERRS ' + errs.join('|') : ''}`);
    } catch (e) {
      console.log('RUNERR', i, JSON.stringify(R), String(e && e.stack || e).slice(0, 300));
      fs.appendFileSync(OUT, JSON.stringify(Object.assign({ kind: 'runerr', i, err: String(e).slice(0, 300) }, R)) + '\n');
    }
  }
  if (INPUT === 'x11') X('mousemove 1590 990');
  await sleep(100); xdo.stdin.end();
  await b.close();
  if (xerr) console.log('xdotool stderr:', xerr.slice(0, 500));
})().catch(e => { console.error('FATAL', e && e.stack || e); process.exit(1); });
