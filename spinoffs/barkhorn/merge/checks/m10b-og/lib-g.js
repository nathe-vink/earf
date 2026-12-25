// lib-g.js (gesture-path oracle): the gate's launch (real.js), phone contexts at a real ratio of 2, CDP touch taps
// (with optional touchMoves before the touchEnd), and a CDP proof of which event listeners a page has.
const fs = require('fs'), path = require('path'), cp = require('child_process');
const { chromium } = require('playwright');
// (site lane) the gate's launch, re-created here: channel chromium, back/forward cache on, headless
const launchOpts = ({ headed, extraArgs }) => ({ channel: 'chromium', headless: !headed, ignoreDefaultArgs: ['--disable-back-forward-cache'], args: extraArgs || [] });
const E = __dirname, PIDS = path.join(E, 'pids.txt'), SERVE = path.join(__dirname, '..', 'srv.cjs');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const OPTS = launchOpts({ headed: false, extraArgs: ['--force-device-scale-factor=2'] });
async function launchPhone(tag) {
  const b = await chromium.launch(OPTS);
  let kids = '';
  try { kids = cp.execSync('pgrep -P ' + process.pid).toString().trim().split(/\s+/).join(','); } catch (e) {}
  fs.appendFileSync(PIDS, process.pid + ' node ' + tag + ' (browser children: ' + (kids || 'none') + '; browser closed by the script)\n');
  return b;
}
async function phoneCtx(b, w, h, { opened = true } = {}) {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, reducedMotion: 'no-preference' });
  if (opened) await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage();
  const s = await ctx.newCDPSession(p);
  return { ctx, p, s };
}
// One tap: touchStart at (x, y) with radiusX/radiusY; optional touchMoves [{x, y, rx, ry}] spread over the hold; touchEnd.
async function tap(s, x, y, rx, ry, { hold = 30, moves = [] } = {}) {
  ry = ry == null ? rx : ry;
  await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, radiusX: rx, radiusY: ry, force: 1, id: 1 }] });
  const step = hold / (moves.length + 1);
  for (const m of moves) {
    await sleep(step);
    await s.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: m.x, y: m.y, radiusX: m.rx == null ? rx : m.rx, radiusY: m.ry == null ? (m.rx == null ? ry : m.rx) : m.ry, force: 1, id: 1 }] });
  }
  await sleep(step);
  await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
}
// Every event listener on window, on document and on each element (each element asked on its own), by CDP
// DOMDebugger.getEventListeners. Returns the listener list and the pointer/touch ones.
const PT = /^(pointer|touch|gotpointercapture|lostpointercapture)/;
async function listenerProof(s) {
  const one = async (expr, extra) => {
    const o = await s.send('Runtime.evaluate', { expression: expr, objectGroup: 'lp' });
    return (await s.send('DOMDebugger.getEventListeners', Object.assign({ objectId: o.result.objectId }, extra || {}))).listeners;
  };
  const brief = (where, l) => ({ where, type: l.type, capture: l.useCapture, passive: l.passive, once: l.once, line: l.lineNumber, script: l.scriptId });
  const out = { window: [], document: [], subtree: [], elements: 0, perElement: [] };
  (await one('window')).forEach(l => out.window.push(brief('window', l)));
  (await one('document')).forEach(l => out.document.push(brief('document', l)));
  (await one('document', { depth: -1, pierce: true })).forEach(l => out.subtree.push(brief('subtree node ' + l.backendNodeId, l)));
  const arr = await s.send('Runtime.evaluate', { expression: 'Array.from(document.querySelectorAll("*"))', objectGroup: 'lp' });
  const props = await s.send('Runtime.getProperties', { objectId: arr.result.objectId, ownProperties: true });
  for (const pr of props.result) {
    if (!/^\d+$/.test(pr.name) || !pr.value || !pr.value.objectId) continue;
    out.elements++;
    const ls = (await s.send('DOMDebugger.getEventListeners', { objectId: pr.value.objectId })).listeners;
    ls.forEach(l => out.perElement.push(brief(pr.value.description, l)));
  }
  await s.send('Runtime.releaseObjectGroup', { objectGroup: 'lp' });
  const all = [...out.window, ...out.document, ...out.subtree, ...out.perElement];
  out.pointerOrTouch = all.filter(l => PT.test(l.type));
  out.types = [...new Set(all.map(l => l.where.split(' ')[0] + ':' + l.type))].sort();
  return out;
}
function startServer(dir, port) {
  const busy = cp.spawnSync('python3', ['-I', '-c', `import socket,sys; s=socket.socket(); sys.exit(0 if s.connect_ex(('127.0.0.1',${port}))==0 else 1)`]).status === 0;
  if (busy) throw new Error('port ' + port + ' is in use');
  const srv = cp.spawn('node', [SERVE, dir, String(port)], { stdio: 'ignore' });
  fs.appendFileSync(PIDS, srv.pid + ' serve.py ' + dir + ' port ' + port + ' (started by node pid ' + process.pid + ')\n');
  return srv;
}
function stopServer(srv, port) {
  try { srv.kill('SIGTERM'); } catch (e) {}
  fs.appendFileSync(PIDS, srv.pid + ' serve.py port ' + port + ' stopped (SIGTERM) by node pid ' + process.pid + '\n');
}
async function waitHttp(base) { for (let i = 0; i < 100; i++) { try { const r = await fetch(base + '/'); if (r.status) return; } catch (e) {} await sleep(100); } throw new Error('server did not answer'); }
module.exports = { chromium, OPTS, sleep, launchPhone, phoneCtx, tap, listenerProof, startServer, stopServer, waitHttp, E };
