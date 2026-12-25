const { chromium } = require('playwright'); const inject = require('./d-inject.cjs'); const http = require('http'); const fs = require('fs');
// a server that sends the first half of /tropos/dust at once and the rest after STALL ms
const SITE = process.env.SITE || '/home/user/earf/spinoffs/barkhorn/site', STALL = +(process.env.STALL || 5000);
const srv = http.createServer((q, r) => { let f = q.url.split('?')[0]; if (/^\/(tropos|mantle|hemisphere|core)\/[a-z]+$/.test(f)) f += '.html'; if (f === '/') f = '/index.html';
  let buf; try { buf = fs.readFileSync(SITE + f); } catch (e) { r.writeHead(404); return r.end('no'); }
  const ty = f.endsWith('.html') ? 'text/html' : f.endsWith('.css') ? 'text/css' : f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream';
  if (f === '/tropos/dust.html') { r.writeHead(200, { 'content-type': ty }); const cut = buf.indexOf('<body'); r.write(buf.slice(0, cut)); setTimeout(() => r.end(buf.slice(cut)), STALL); return; }
  r.writeHead(200, { 'content-type': ty }); r.end(buf); }).listen(8831);
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('unhandledrejection', e => console.log('UR at ' + location.pathname + ' ' + (e.reason && e.reason.name) + ': ' + (e.reason && e.reason.message)), true); });
  await inject(ctx); const p = await ctx.newPage();
  p.on('console', m => console.log('console', m.type(), m.text())); p.on('pageerror', e => console.log('PAGEERR', e.name, e.message));
  await p.goto('http://127.0.0.1:8831/tropos/ember', { waitUntil: 'load' }); await p.waitForTimeout(300); await p.evaluate(() => scrollTo(0, 400));
  await p.click('nav.chips a[href="/tropos/dust"]'); await p.waitForTimeout(STALL + 1500); console.log('at', p.url(), await p.evaluate(() => [scrollY, document.body.style.transform]));
  await b.close(); srv.close(); })();
