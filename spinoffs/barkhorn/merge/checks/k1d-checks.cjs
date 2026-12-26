// K1d: (1) Stop between #about-h and the inserted expect target (the HTML held right after #about-h): CDP stopLoading and
// window.stop(); the page must be revealed and usable (a logo click navigates), html clean, no errors; against M7C.
// (2) Keyboard arrival: Enter on a chip, then Tab / Shift+Tab: focus moves along the chips, scrollY unchanged; a mouse or
// touch switch sets no focus. DIR_<tree> = site dir; trees served by a local holding server.
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const http = require('http'); const fs = require('fs');
const sleep = ms => new Promise(r => setTimeout(r, ms)); const TREES = process.env.TREES.split(','), res = []; let hold = false;
const ports = {}; TREES.forEach((t, i) => { const dir = process.env['DIR_' + t]; ports[t] = 8970 + i;
  http.createServer((q, r) => { let f = q.url.split('?')[0]; if (/^\/(tropos|mantle|hemisphere|core)\/[a-z]+$/.test(f)) f += '.html'; if (f === '/') f = '/index.html'; let buf; try { buf = fs.readFileSync(dir + f); } catch (e) { r.writeHead(404); return r.end(); }
    const ty = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png' }[f.split('.').pop()] || 'application/octet-stream';
    r.writeHead(200, { 'content-type': ty, 'cache-control': f.endsWith('.html') ? 'no-store' : 'max-age=3600' });
    if (hold && f === '/core/smoke.html') { const i = buf.indexOf('id="about-h"'), c = buf.indexOf('</h2>', i) + 5; r.write(buf.slice(0, c)); setTimeout(() => { try { r.end(buf.slice(c)); } catch (e) {} }, 8000); return; }
    r.end(buf); }).listen(ports[t]); });
const C = (n, ok, info) => { res.push(`${ok ? 'ok  ' : 'FAIL'} ${n}  ${JSON.stringify(info)}`); console.log(res[res.length - 1]); };
(async () => { const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=2'] }));
  for (const t of TREES) for (const how of ['cdp', 'window.stop']) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }); await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', () => { window.__rv = performance.now(); }); });
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p); const errs = []; p.on('pageerror', e => errs.push(e.message));
    const U = s => `http://127.0.0.1:${ports[t]}${s}`; hold = false;
    await p.goto(U('/core/smoke'), { waitUntil: 'load' }); await p.goto(U('/core/ice'), { waitUntil: 'load' }); await sleep(300);
    await p.evaluate(() => scrollTo({ top: 300, behavior: 'instant' })); await sleep(200);
    const o = await p.evaluate(() => { const a = document.querySelector('nav.chips a[href="/core/smoke"]').getBoundingClientRect(); return [a.left + a.width / 2, a.top + a.height / 2]; });
    hold = true; await cdp.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: o[0], y: o[1], button: 'left', buttons: 1, clickCount: 1 }); await cdp.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: o[0], y: o[1], button: 'left', buttons: 0, clickCount: 1 });
    for (let k = 0; k < 100 && !(await p.evaluate(() => location.pathname === '/core/smoke').catch(() => false)); k++) await sleep(20);
    await sleep(500); const pre = await p.evaluate(() => [document.readyState, window.__rv != null, [...document.querySelectorAll('link[rel=expect]')].map(l => l.getAttribute('href')).join(' ')]).catch(e => ['?', e.message.slice(0, 40)]);
    if (how === 'cdp') await cdp.send('Page.stopLoading'); else await p.evaluate(() => window.stop());
    await sleep(800); hold = false;
    const st = await p.evaluate(() => [document.readyState, window.__rv != null, document.documentElement.getAttribute('style'), [...document.querySelectorAll('link[rel=expect]')].map(l => l.getAttribute('href')).join(' '), !!performance.getEntriesByName('first-paint')[0], scrollY]).catch(e => ['?', e.message]);
    const lg = await p.evaluate(() => { const a = document.querySelector('header a.brand'); if (!a) return null; const r = a.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }).catch(() => null);
    let nav = '-'; if (lg) { await p.evaluate(() => scrollTo(0, 0)); const l2 = await p.evaluate(() => { const r = document.querySelector('header a.brand').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }); await p.mouse.click(l2[0], l2[1]); await sleep(1200); nav = await p.evaluate(() => location.pathname).catch(() => '?'); }
    C(`Stop (${how}) between #about-h and the target, ${t}`, st[1] === true && st[4] === true && st[2] === null && nav === '/' && !errs.length, { before: pre, after: { readyState: st[0], revealed: st[1], style: st[2], expect: st[3], painted: st[4], sy: st[5] }, logo: nav, errs: errs.length });
    await ctx.close(); }
  hold = false;
  for (const t of TREES) for (const kind of ['enter-tab', 'enter-shifttab', 'mouse-tab', 'touch']) {
    const ph = kind === 'touch'; const ctx = await b.newContext(ph ? { viewport: { width: 390, height: 664 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p); const U = s => `http://127.0.0.1:${ports[t]}${s}`;
    await p.goto(U('/hemisphere/ember'), { waitUntil: 'load' }); await sleep(300);
    await p.evaluate(() => { const n = document.querySelector('nav.chips'); scrollTo({ top: n.getBoundingClientRect().top + scrollY - 0.4 * innerHeight, behavior: 'instant' }); }); await sleep(200);
    const o = await p.evaluate(() => { const a = document.querySelector('nav.chips a[href="/hemisphere/dust"]'); const r = a.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });
    if (kind.startsWith('enter')) { await p.evaluate(() => document.querySelector('nav.chips a[href="/hemisphere/dust"]').focus({ preventScroll: true })); await p.keyboard.press('Enter'); }
    else if (kind === 'mouse-tab') { await p.mouse.click(o[0], o[1]); }
    else { await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: o[0], y: o[1], radiusX: 6, radiusY: 6, force: 1, id: 1 }] }); await sleep(40); await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    for (let k = 0; k < 100 && !(await p.evaluate(() => location.pathname === '/hemisphere/dust' && document.readyState === 'complete').catch(() => false)); k++) await sleep(20);
    await sleep(700); const desc = () => p.evaluate(() => { const a = document.activeElement; return [a ? (a.getAttribute('href') || a.tagName) : '-', a && a.matches ? a.matches(':focus-visible') : false, scrollY]; });
    const s1 = await desc();
    let s2 = null; if (kind !== 'touch') { await p.keyboard.press(kind === 'enter-shifttab' ? 'Shift+Tab' : 'Tab'); await sleep(200); s2 = await desc(); }
    const ok = kind.startsWith('enter') ? s1[0] === '/hemisphere/dust' && s1[1] && /^\/hemisphere\//.test(s2[0]) && s2[0] !== '/hemisphere/dust' && s2[2] === s1[2] : kind === 'mouse-tab' ? s1[0] === 'BODY' : s1[0] === 'BODY';
    C(`keyboard arrival ${kind}, ${t}`, ok, { afterArrival: s1, afterKey: s2 });
    await ctx.close(); }
  console.log(`FAIL ${res.filter(x => x.startsWith('FAIL')).length} of ${res.length}`); await b.close(); process.exit(0); })();
