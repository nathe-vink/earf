// K1f: what the page holds at its reveal when the HTML stalls inside the inserted target heading (after "02 &nbsp;Spec")
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const http = require('http'); const fs = require('fs');
const sleep = ms => new Promise(r => setTimeout(r, ms)); const SITE = process.env.SITE; let hold = false;
http.createServer((q, r) => { let f = q.url.split('?')[0]; if (/^\/(core)\/[a-z]+$/.test(f)) f += '.html'; let buf; try { buf = fs.readFileSync(SITE + f); } catch (e) { r.writeHead(404); return r.end(); }
  const ty = { html: 'text/html; charset=utf-8', css: 'text/css', js: 'text/javascript', svg: 'image/svg+xml', webp: 'image/webp', woff2: 'font/woff2', png: 'image/png' }[f.split('.').pop()] || 'application/octet-stream';
  r.writeHead(200, { 'content-type': ty, 'cache-control': f.endsWith('.html') ? 'no-store' : 'max-age=3600' });
  if (hold && f === '/core/smoke.html') { const i = buf.indexOf('id="specs-h"'), c = buf.indexOf('02 &nbsp;Spec', i) + 13; r.write(buf.slice(0, c)); setTimeout(() => { try { r.end(buf.slice(c)); } catch (e) {} }, 4500); return; }
  r.end(buf); }).listen(8985);
(async () => { const b = await chromium.launch(launchOpts()); const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', () => { const n = performance.getEntriesByType('navigation')[0], h = document.getElementById('specs-h'); window.__r = { t: Math.round(performance.now() - n.responseStart), specs: h ? JSON.stringify(h.textContent) : null, links: [...document.querySelectorAll('link[rel=expect]')].map(l => l.getAttribute('href')).join(' '), rs: document.readyState }; }); });
  const p = await ctx.newPage(); await p.goto('http://127.0.0.1:8985/core/smoke', { waitUntil: 'load' }); await p.goto('http://127.0.0.1:8985/core/ice', { waitUntil: 'load' }); await sleep(300);
  await p.evaluate(() => scrollTo({ top: 300, behavior: 'instant' })); await sleep(200); hold = true;
  await p.evaluate(() => document.querySelector('nav.chips a[href="/core/smoke"]').click());
  for (let k = 0; k < 200; k++) { const r = await p.evaluate(() => location.pathname === '/core/smoke' && window.__r).catch(() => null); if (r) { console.log(JSON.stringify(r), 'scrollY', await p.evaluate(() => scrollY)); break; } await sleep(20); }
  await b.close(); process.exit(0); })();
