// M9 item 1, slow HTML: the new page's HTML comes in pieces. MODE=cut: everything up to just past #about-h at once, the
// rest after STALL ms. MODE=drip: CH bytes every GAP ms. Chips' viewport top logged on every frame of the new page.
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs'); const http = require('http'); const fs = require('fs');
const SITE = process.env.SITE || '/home/user/earf/spinoffs/barkhorn/site', STALL = +(process.env.STALL || 1500), MODE = process.env.MODE || 'cut';
const CH = +(process.env.CH || 1024), GAP = +(process.env.GAP || 40), PH = !!process.env.PHONE, PORT = 8832;
const FROM = process.env.FROM || 'hemisphere/ember', TO = process.env.TO || 'hemisphere/dust';
const srv = http.createServer((q, r) => { let f = q.url.split('?')[0]; if (/^\/(tropos|mantle|hemisphere|core)\/[a-z]+$/.test(f)) f += '.html'; if (f === '/') f = '/index.html';
  let buf; try { buf = fs.readFileSync(SITE + f); } catch (e) { r.writeHead(404); return r.end('no'); }
  const ty = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png', jpg: 'image/jpeg' }[f.split('.').pop()] || 'application/octet-stream';
  r.writeHead(200, { 'content-type': ty });
  if (f === '/slow.js') { setTimeout(() => r.end(buf), STALL); return; }
  if (f === '/' + TO + '.html') {
    if (MODE === 'cut') { const i = buf.indexOf('id="about-h"'), cut = buf.indexOf('</h2>', i) + 5; r.write(buf.slice(0, cut)); setTimeout(() => r.end(buf.slice(cut)), STALL); return; }
    let o = 0; const go = () => { if (o >= buf.length) return r.end(); r.write(buf.slice(o, o + CH)); o += CH; setTimeout(go, GAP); }; go(); return; }
  r.end(buf); }).listen(PORT);
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'], args: PH ? ['--force-device-scale-factor=2'] : [] }); const out = [];
  for (const frac of (process.env.FRACS || '0.5,0.1,0.02').split(',').map(Number)) {
    const ctx = await b.newContext({ viewport: PH ? { width: 390, height: 664 } : { width: 1280, height: 720 }, hasTouch: PH, reducedMotion: process.env.RM ? 'reduce' : 'no-preference' });
    await ctx.addInitScript(MS => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} window.__f = [];
      addEventListener('pagereveal', e => { const t0 = performance.now(); window.__vt = !!e.viewTransition; window.__rv = [Math.round(performance.now()), document.readyState, document.documentElement.outerHTML.length, document.documentElement.scrollHeight]; const tick = () => { const n = document.querySelector('nav.chips');
        window.__f.push([Math.round(performance.now() - t0), n ? +n.getBoundingClientRect().top.toFixed(2) : null, scrollY, document.readyState[0], document.documentElement.style.minHeight || "-", document.documentElement.scrollHeight]); if (performance.now() - t0 < MS) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }); }, STALL + 1500);
    await inject(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(`http://127.0.0.1:${PORT}/${FROM}`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    await p.evaluate(fr => { const n = document.querySelector('nav.chips'); scrollTo({ top: Math.max(0, n.getBoundingClientRect().top + scrollY - fr * innerHeight), behavior: 'instant' }); }, frac);
    await p.waitForTimeout(250);
    const o = await p.evaluate(to => { const a = document.querySelector(`nav.chips a[href="/${to}"]`).getBoundingClientRect(); return { x: a.left + a.width / 2, y: a.top + a.height / 2, top: +document.querySelector('nav.chips').getBoundingClientRect().top.toFixed(2), sy: scrollY }; }, TO);
    if (PH) await p.touchscreen.tap(o.x, o.y); else await p.mouse.click(o.x, o.y);
    await p.waitForURL('**/' + TO); await p.waitForTimeout(STALL + 2000);
    const f = await p.evaluate(() => window.__f), vt = await p.evaluate(() => window.__vt + " reveal " + window.__rv.join("/"));
    const offs = f.filter(x => x[1] === null || Math.abs(x[1] - o.top) > 0.01);
    out.push(`${MODE} frac ${frac} old top ${o.top} sy ${o.sy} vt ${vt} frames ${f.length} off-frames ${offs.length} ${offs.slice(0, 4).map(x => x.join('/')).join(' ')} first ${f[0].join("/")} last ${f[f.length - 1].join('/')} errs ${errs.length}`);
    await ctx.close(); }
  console.log(out.join('\n')); await b.close(); srv.close(); })();
