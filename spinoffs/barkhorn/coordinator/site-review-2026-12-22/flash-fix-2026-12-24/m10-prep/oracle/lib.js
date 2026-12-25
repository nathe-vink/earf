// m10-oracle shared helpers: the gate's launch (real.js: back/forward cache on, paint holding on), phone contexts at a
// real device ratio of 2, CDP touch taps, and the in-page recorder (window capture listeners only: window is not a DOM
// node, so these listeners do not make anything "respond to tap" in Blink's touch adjustment).
const { chromium } = require('playwright');
const { launchOpts } = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8c-critic/tools/real.js');
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function launchPhone() {
  return chromium.launch(launchOpts({ headed: false, extraArgs: ['--force-device-scale-factor=2'] }));
}
async function phoneCtx(b, w, h) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, reducedMotion: 'no-preference' });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage();
  const s = await ctx.newCDPSession(p);
  return { ctx, p, s };
}
// One tap: touchStart at (x, y) with radiusX/radiusY, hold, touchEnd.
async function tap(s, x, y, rx, ry, hold = 30) {
  await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, radiusX: rx, radiusY: ry == null ? rx : ry, force: 1, id: 1 }] });
  await sleep(hold);
  await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
}

// In-page recorder. mode 'prevent': the click is cancelled and stopped at window capture (no navigation, no toggle, no
// page handler runs); mousedown is cancelled too (no focus change). mode 'observe': nothing is cancelled.
function recorder(mode) {
  const W = window;
  if (W.__orc) return;
  W.__orc = { mode, pd: null, ck: null, n: 0 };
  const Q = 'a[href],button,summary,label,input,select,textarea,[tabindex]';
  addEventListener('pointerdown', e => {
    W.__orc.pd = { x: e.clientX, y: e.clientY, w: e.width, h: e.height, type: e.pointerType, tg: e.composedPath()[0] };
  }, true);
  addEventListener('mousedown', e => { if (W.__orc.mode === 'prevent') e.preventDefault(); }, true);
  addEventListener('click', e => {
    const t = e.composedPath()[0];
    W.__orc.ck = { x: e.clientX, y: e.clientY, ox: e.offsetX, oy: e.offsetY, tg: t, ctl: t && t.closest ? t.closest(Q) : null, tr: e.isTrusted };
    W.__orc.n++;
    if (W.__orc.mode === 'prevent') { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
}

module.exports = { chromium, launchOpts, sleep, launchPhone, phoneCtx, tap, recorder };

// Record this node process and its browser children in pids.txt (the browser is closed by the script itself).
function notePids(tag) {
  const fs = require('fs'), cp = require('child_process');
  let kids = '';
  try { kids = cp.execSync('pgrep -P ' + process.pid).toString().trim().split(/\s+/).join(','); } catch (e) {}
  fs.appendFileSync('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/oracle/pids.txt',
    process.pid + ' node ' + tag + ' (browser children: ' + (kids || 'none') + '; closed by the script)\n');
}
module.exports.notePids = notePids;
