// K1c: half-built first frames at the kept place. Pictures and fonts warm (the target visited first), then the HTML over
// a slow line (CDP 150 ms / 1.6 Mbps). On every frame from the reveal: which section headings are parsed. After load,
// X = the first of about-h, specs-h, colors-h, family-h, contact-h whose top is at or below the window's bottom (else the
// whole page); a frame is half-built if X (or the page's end) was not parsed yet. Also first paint after responseStart.
// MODE=pause: no throttling; a local server sends the HTML up to just past #about-h, then pauses 2 s.
// TREES=name:port,... RUNS
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const http = require('http'); const fs = require('fs');
const sleep = ms => new Promise(r => setTimeout(r, ms)); const TREES = process.env.TREES.split(',').map(s => s.split(':')), RUNS = +(process.env.RUNS || 3), MODE = process.env.MODE || 'slow';
const CASES = [['desk', 'core', 'ice', 'smoke', 'sy300', 'still'], ['desk', 'hemisphere', 'ember', 'dust', 'sy300', 'moving'], ['desk', 'hemisphere', 'ember', 'dust', 'f0.1', 'still'], ['desk', 'core', 'ice', 'smoke', 'f0.1', 'moving'],
  ['phone', 'hemisphere', 'ember', 'dust', 'f0.4', 'still'], ['phone', 'core', 'ice', 'smoke', 'f0.4', 'still'], ['phone', 'hemisphere', 'ember', 'dust', 'f0.05', 'still'], ['phone', 'mantle', 'ember', 'acid', 'f0.05', 'still']];
let proxy = null;
if (MODE === 'pause') { proxy = {}; for (const [n, p] of TREES) { const dir = process.env['DIR_' + n]; proxy[n] = 8960 + Object.keys(proxy).length;
  http.createServer((q, r) => { let f = q.url.split('?')[0]; if (/^\/(tropos|mantle|hemisphere|core)\/[a-z]+$/.test(f)) f += '.html'; if (f === '/') f = '/index.html'; let buf; try { buf = fs.readFileSync(dir + f); } catch (e) { r.writeHead(404); return r.end(); }
    const ty = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png' }[f.split('.').pop()] || 'application/octet-stream';
    r.writeHead(200, { 'content-type': ty, 'cache-control': f.endsWith('.html') ? 'no-store' : 'max-age=3600' });
    if (f.endsWith('.html') && q.headers['x-pause']) { const i = buf.indexOf('id="about-h"'), c = buf.indexOf('</h2>', i) + 5; r.write(buf.slice(0, c)); setTimeout(() => r.end(buf.slice(c)), 2000); return; }
    r.end(buf); }).listen(proxy[n]); } }
(async () => { const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=2'] })); const out = {};
  for (const [vp, pc, from, to, stand, mv] of CASES) for (let i = 0; i < RUNS; i++) for (const [tree, port0] of TREES) {
    const port = proxy ? proxy[tree] : port0, ph = vp === 'phone';
    const ctx = await b.newContext(ph ? { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__f = [];
      addEventListener('pagereveal', () => { const t0 = performance.now(); window.__t0 = t0; const H = ['about-h', 'specs-h', 'colors-h', 'family-h', 'contact-h'];
        const tick = () => { window.__f.push([Math.round(performance.now() - t0), H.map(h => document.getElementById(h) ? 1 : 0).join(''), !!document.querySelector('footer'), scrollY]); if (window.__f.length < 40) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }); });
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
    if (MODE === 'pause') await p.route('**/' + pc + '/' + to, r => r.continue({ headers: Object.assign({}, r.request().headers(), { 'x-pause': '1' }) }));
    const U = c => `http://127.0.0.1:${port}/${pc}/${c}`;
    await p.goto(U(to), { waitUntil: 'load' }); await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 300) { scrollTo(0, y); await new Promise(r => setTimeout(r, 25)); } });
    await p.goto(U(from), { waitUntil: 'load' }); await sleep(300);
    await p.evaluate(s => { const n = document.querySelector('nav.chips'); scrollTo({ top: s === 'sy300' ? 300 : Math.max(0, n.getBoundingClientRect().top + scrollY - (+s.slice(1)) * innerHeight), behavior: 'instant' }); }, stand); await sleep(250);
    const o = await p.evaluate(h => { const a = document.querySelector(`nav.chips a[href="${h}"]`).getBoundingClientRect(); return [a.left + a.width / 2, a.top + a.height / 2]; }, `/${pc}/${to}`);
    if (MODE !== 'pause') { await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 0.75e6 / 8 }); }
    if (ph) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: o[0], y: o[1], radiusX: 6, radiusY: 6, force: 1, id: 1 }] }); await sleep(40); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    else { await p.mouse.move(o[0], o[1]); await p.mouse.down(); await p.mouse.up(); if (mv === 'moving') for (let k = 0; k < 40; k++) { await p.mouse.move(o[0] + k * 5, o[1] + k * 3); await sleep(8); } }
    let r = null; for (let k = 0; k < 400 && !r; k++) { await sleep(25); r = await p.evaluate(() => document.readyState === 'complete' && window.__f.length >= 40 ? (() => { const H = ['about-h', 'specs-h', 'colors-h', 'family-h', 'contact-h']; let X = -1; for (let i = 0; i < H.length; i++) { const e = document.getElementById(H[i]); if (e && e.getBoundingClientRect().top >= innerHeight) { X = i; break; } }
      const n = performance.getEntriesByType('navigation')[0], fp = performance.getEntriesByName('first-paint')[0]; return { f: window.__f, X, fp: fp ? fp.startTime - n.responseStart : null, rv: window.__t0 - n.responseStart, links: [...document.querySelectorAll('link[rel=expect]')].map(l => l.getAttribute('href')).join(' ') }; })() : null).catch(() => null); }
    const k = `${vp} ${pc} ${from}>${to} ${stand} ${mv}`, e = out[k] = out[k] || {}; const t = e[tree] = e[tree] || { runs: 0, half: 0, frames: 0, fp: [], links: '' };
    t.runs++; if (r) { const need = r.X < 0 ? null : r.X; const half = r.f.filter(x => need === null ? !x[2] : x[1][need] !== '1'); t.half += half.length; t.frames += r.f.length; t.fp.push(r.fp); t.links = r.links; }
    await ctx.close(); }
  const med = a => { const s = a.filter(v => v != null).sort((x, y) => x - y); return s.length ? s[s.length >> 1].toFixed(0) : '-'; };
  for (const [k, e] of Object.entries(out)) console.log(k.padEnd(44), Object.entries(e).map(([t, v]) => `${t}: half-built frames ${v.half}/${v.frames} (${v.runs} runs), first paint ${med(v.fp)} ms, expect [${v.links}]`).join(' | '));
  await b.close(); process.exit(0); })();
