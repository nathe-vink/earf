// K1h: k1g-x11 plus INIT=noblock (HTMLLinkElement.prototype.blocking deleted) or INIT=strip (the inserted #earf-parsed link
// loses its blocking attribute as it is appended), a log at the new page's pagereveal (before the page's own listener) of
// readyState, whether #earf-parsed is attached and whether a keep record exists, page errors, and kind enter1 (one Enter).
// K1e: chip switches with OS-level input (xdotool on the Xvfb display; touch by CDP), headed with the gate's flags, the
// viewport recorded at 60 fps (x11grab) for dark (flat) frames. A local server serves SITE, holding the target page's HTML
// right after #about-h for STALL ms when asked. Cases (CASES env, comma list):
//   stall:<desk|phone>:<ms>      one chip switch (Core ice>smoke desk at 300; Tropos ember>dust phone chips 40%)
//   enter2:<gap ms>              desk: Enter on the Dust chip, then Enter again after gap (focus where it is)
//   dbl:<gap ms>                 desk: X11 double click on the Dust chip (two clicks gap apart)
//   tap2:<gap ms>                phone: CDP double tap on the Dust chip
// Per run: the new page's reveal after responseStart, its final scrollY and chips top against the old page's, focus, and
// the flat frames between the press and 1.5 s after the last stall. OUT=dir (videos), TREE=name
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const http = require('http'); const fs = require('fs');
const { spawn, execFileSync } = require('child_process'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const SITE = process.env.SITE, TREE = process.env.TREE || 'T', OUT = process.env.OUT, PORT = +(process.env.PORT || 8990); fs.mkdirSync(OUT, { recursive: true });
let STALL = 0, TARGET = '', SPLIT = 'about';
http.createServer((q, r) => { let f = q.url.split('?')[0]; if (/^\/(tropos|mantle|hemisphere|core)\/[a-z]+$/.test(f)) f += '.html'; if (f === '/') f = '/index.html'; let buf; try { buf = fs.readFileSync(SITE + f); } catch (e) { r.writeHead(404); return r.end(); }
  const ty = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png' }[f.split('.').pop()] || 'application/octet-stream';
  r.writeHead(200, { 'content-type': ty, 'cache-control': f.endsWith('.html') ? 'no-store' : 'max-age=3600' });
  if (STALL && f === TARGET + '.html') { const i = buf.indexOf(SPLIT === 'about' ? 'id="about-h"' : 'id="specs-h"'), c = SPLIT === 'inspec' ? buf.indexOf('02 &nbsp;Spec', i) + '02 &nbsp;Spec'.length : buf.indexOf('</h2>', i) + 5; r.write(buf.slice(0, c)); setTimeout(() => { try { r.end(buf.slice(c)); } catch (e) {} }, STALL); return; }
  r.end(buf); }).listen(PORT);
const X = (...a) => execFileSync('xdotool', a.map(String));
function flat(file, W, H) { const raw = require('child_process').spawnSync('ffmpeg', ['-loglevel', 'error', '-i', file, '-vf', `scale=${W >> 3}:${H >> 3}`, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], { maxBuffer: 1 << 30 }).stdout;
  const fw = W >> 3, fh = H >> 3, n = Math.floor(raw.length / (fw * fh * 3)); let dark = 0, firstDark = -1;
  for (let i = 0; i < n; i++) { let s = [0, 0, 0], s2 = [0, 0, 0]; const o = i * fw * fh * 3; for (let j = 0; j < fw * fh; j++) for (let c = 0; c < 3; c++) { const v = raw[o + j * 3 + c]; s[c] += v; s2[c] += v * v; }
    const m = fw * fh, sd = [0, 1, 2].map(c => Math.sqrt(Math.max(0, s2[c] / m - (s[c] / m) ** 2))); if ((sd[0] + sd[1] + sd[2]) / 3 < 3) { dark++; if (firstDark < 0) firstDark = i; } }
  return { frames: n, dark, firstDark }; }
(async () => { const rows = [];
  for (const cs of process.env.CASES.split(',')) { const [kind, a1, a2] = cs.split(':'); const RW = kind === 'run' ? cs.split(':') : null;
    const VW = RW ? +RW[1].split('x')[0] : 0, VH = RW ? +RW[1].split('x')[1] : 0;
    const ph = (kind === 'stall' && a1 === 'phone') || kind === 'tap2' || (RW && VW < 500);
    const b = await chromium.launch(launchOpts({ headed: true, display: process.env.DISPLAY, extraArgs: ['--window-position=0,0', RW ? `--window-size=${Math.max(VW + 20, 420)},${VH + 160}` : '--window-size=1300,1560'] }));
    const ctx = await b.newContext(ph ? { viewport: { width: RW ? VW : 390, height: RW ? VH : 664 }, deviceScaleFactor: 2, hasTouch: true } : { viewport: { width: RW ? VW : 1280, height: RW ? VH : 720 } });   // (no isMobile: it stops the mouse events the calibration needs)
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__mm = [];
      addEventListener('mousemove', e => window.__mm.push([e.clientX, e.clientY, e.screenX, e.screenY]), true);
      addEventListener('pagereveal', () => { const t1 = performance.now(), HB = []; const lastEl = () => { let e = document.body; while (e && e.lastElementChild) e = e.lastElementChild; return e; }; const tick = () => { const f = !!document.querySelector('footer'), e = lastEl(), lb = e && e.getBoundingClientRect ? e.getBoundingClientRect().bottom : 0; if (!f && lb < innerHeight - 1) HB.push(Math.round(performance.now() - t1)); if (performance.now() - t1 < 7000 && !f) requestAnimationFrame(tick); else try { sessionStorage.setItem('__hb', JSON.stringify(HB)); } catch (x) {} }; requestAnimationFrame(tick); const n = performance.getEntriesByType('navigation')[0]; try { const L = JSON.parse(sessionStorage.getItem('__rv') || '[]'); L.push([location.pathname, Math.round(performance.now() - n.responseStart), navigation.activation && navigation.activation.navigationType]); sessionStorage.setItem('__rv', JSON.stringify(L)); } catch (x) {} }); });
    await ctx.addInitScript(M => { window.__err = 0; addEventListener('error', () => { try { sessionStorage.setItem('__err', +(sessionStorage.getItem('__err') || 0) + 1); } catch (x) {} }, true); addEventListener('unhandledrejection', () => { try { sessionStorage.setItem('__err', +(sessionStorage.getItem('__err') || 0) + 1); } catch (x) {} });
      if (M === 'noblock') { try { delete HTMLLinkElement.prototype.blocking; } catch (x) {} }
      if (M === 'strip') { const ap = Node.prototype.appendChild; Node.prototype.appendChild = function (n) { if (n && n.tagName === 'LINK' && n.getAttribute('href') === '#earf-parsed') n.removeAttribute('blocking'); return ap.call(this, n); }; }
      addEventListener('pagereveal', () => { try { const L = JSON.parse(sessionStorage.getItem('__pr') || '[]'); L.push([location.pathname, document.readyState, !!document.querySelector('link[href="#earf-parsed"]'), sessionStorage.getItem('earf-keep') != null]); sessionStorage.setItem('__pr', JSON.stringify(L)); } catch (x) {} }); }, process.env.INIT || '');
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
    const [pc, from, to] = RW ? [RW[2], RW[3], RW[4]] : kind === 'stall' ? (a1 === 'phone' ? ['tropos', 'ember', 'dust'] : ['core', 'ice', 'smoke']) : ['hemisphere', 'ember', 'dust'];
    const U = s => `http://127.0.0.1:${PORT}/${pc}/${s}`; STALL = 0; TARGET = `/${pc}/${to}`;
    await p.goto(U(to), { waitUntil: 'load' }); await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 300) { scrollTo(0, y); await new Promise(r => setTimeout(r, 20)); } });
    await p.goto(U(from), { waitUntil: 'load' }); await sleep(300);
    // calibration: client -> screen
    const pts = [[150, 300], [330, 520]], cal = [];
    await p.bringToFront(); X('mousemove', 100, 150); await sleep(300); X('mousemove', 120, 170); await sleep(300);
    for (const [sx, sy] of pts) { X('mousemove', sx, sy); await sleep(300); const m = await p.evaluate(() => window.__mm[window.__mm.length - 1]); if (!m) throw new Error('no mousemove seen'); cal.push([sx, sy, m]); }
    const sc = (cal[1][0] - cal[0][0]) / (cal[1][2][0] - cal[0][2][0]) || 1, ox = cal[0][0] - cal[0][2][0] * sc, oy = cal[0][1] - cal[0][2][1] * sc;
    X('mousemove', 1390, 1590); await sleep(100);
    await p.evaluate(([ph, st]) => { const n = document.querySelector('nav.chips'), t = n.getBoundingClientRect().top + scrollY; scrollTo({ top: st === 'top' ? 0 : st === 'near' ? Math.max(0, t - 0.03 * innerHeight) : st && st[0] === 'f' ? Math.max(0, t - (+st.slice(1)) * innerHeight) : st && st.startsWith('sy') ? +st.slice(2) : ph ? t - 0.4 * innerHeight : 300, behavior: 'instant' }); }, [ph, RW ? RW[5] : null]); await sleep(300);
    const o = await p.evaluate(h => { const a = document.querySelector(`nav.chips a[href="${h}"]`).getBoundingClientRect(); return { x: a.left + a.width / 2, y: a.top + a.height / 2, top: +document.querySelector('nav.chips').getBoundingClientRect().top.toFixed(2), sy: scrollY }; }, `/${pc}/${to}`);
    const vw = RW ? VW : ph ? 390 : 1280, vh = RW ? VH : ph ? 664 : 720, W = Math.round(vw * sc) & ~1, H = Math.round(vh * sc) & ~1;
    const file = `${OUT}/${TREE}-${cs.replace(/:/g, '_')}.mkv`; if (process.env.DBG) console.log('grab', W, H, ox, oy, sc);
    if (kind === 'stall') { STALL = +a2; SPLIT = cs.split(':')[3] || 'about'; }
    if (RW) { const md = RW[6]; if (md === 'slow') { await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 0.75e6 / 8 }); } else if (md !== 'none') { STALL = +RW[7]; SPLIT = md; } }
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', '60', '-video_size', `${W}x${H}`, '-i', `${process.env.DISPLAY}+${Math.round(ox)},${Math.round(oy)}`, '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'ultrafast', file]); const ffDone = new Promise(r => ff.on('close', r));
    await sleep(700);
    const sxy = [Math.round(ox + o.x * sc), Math.round(oy + o.y * sc)];
    const tap = async () => { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: o.x, y: o.y, radiusX: 6, radiusY: 6, force: 1, id: 1 }] }); await sleep(40); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); };
    if (kind === 'stall' || RW) { if (ph) await tap(); else { X('mousemove', sxy[0], sxy[1]); await sleep(60); X('click', 1); } }
    else if (kind === 'enter1') { await p.evaluate(h => document.querySelector(`nav.chips a[href="${h}"]`).focus({ preventScroll: true }), `/${pc}/${to}`); await sleep(50); X('key', 'Return'); }
    else if (kind === 'enter2') { await p.evaluate(h => document.querySelector(`nav.chips a[href="${h}"]`).focus({ preventScroll: true }), `/${pc}/${to}`); await sleep(50); X('key', 'Return'); await sleep(+a1); X('key', 'Return'); }
    else if (kind === 'dbl') { X('mousemove', sxy[0], sxy[1]); await sleep(60); X('click', '--repeat', 2, '--delay', +a1, 1); }
    else if (kind === 'tap2') { await tap(); await sleep(+a1 - 40); await tap(); }
    await sleep((kind === 'stall' ? +a2 : RW ? (+RW[7] || 3000) : 1500) + 1800);
    try { ff.stdin.write('q'); } catch (e) {} await ffDone; X('mousemove', 1390, 1590);
    const st = await p.evaluate(h => { const n = document.querySelector('nav.chips'), a = document.activeElement; return { path: location.pathname, sy: scrollY, top: n ? +n.getBoundingClientRect().top.toFixed(2) : null, focus: a ? (a.getAttribute('href') || a.tagName) : '-', fv: !!(a && a.matches && a.matches(':focus-visible')), rv: JSON.parse(sessionStorage.getItem('__rv') || '[]'), hb: JSON.parse(sessionStorage.getItem('__hb') || '[]').length, pr: JSON.parse(sessionStorage.getItem('__pr') || '[]').slice(-1)[0], err: +(sessionStorage.getItem('__err') || 0), recEnd: sessionStorage.getItem('earf-keep'), lkEnd: document.querySelectorAll('link[href="#earf-parsed"]').length }; }, `/${pc}/${to}`).catch(e => ({ err: e.message.slice(0, 60) }));
    const fl = flat(file, W, H);
    const kept = st.top != null && Math.abs(st.top - o.top) <= 0.1;
    rows.push({ cs, tree: TREE, kept, oldTop: o.top, ...st, dark: fl.dark, frames: fl.frames });
    console.log(`${TREE} ${cs.padEnd(16)} path ${st.path} ${kept ? 'KEPT' : 'top ' + st.top + ' (old ' + o.top + ') sy ' + st.sy} focus ${st.focus}${st.fv ? ':fv' : ''} reveals ${JSON.stringify(st.rv)} dark frames ${fl.dark}/${fl.frames} half-built frames ${st.hb} pagereveal ${JSON.stringify(st.pr)} errors ${st.err} record-after ${st.recEnd} links-after ${st.lkEnd}`);
    await b.close(); }
  fs.writeFileSync(`${OUT}/${TREE}-rows.json`, JSON.stringify(rows)); process.exit(0); })();
