// M10b dark-frame A/B, the deciding metric: on cuts (the fade dropped by pointer motion through the commit), the new page's
// first paint after its commit (first-paint minus responseStart) and after its reveal. Desktop Core ice > fog at scroll 300,
// a glide (40 moves every 8 ms) right after the release. Variants interleaved, until N cuts each (or MAX tries each).
// TREES=name:port,... N (16) MAX (70). Prints per variant: cuts/tries, medians, and the load average.
const { chromium } = require('playwright'); const fs = require('fs');
const TREES = (process.env.TREES || 'M10b:8851,D:8852,AD:8853,M7C:8824,M9:8825').split(',').map(s => s.split(':'));
const PC = process.env.PIECE || 'core', FROM = process.env.FROM || 'ice', TO = process.env.TO || 'fog', FRAC = process.env.FRAC, N = +(process.env.N || 16), MAX = +(process.env.MAX || 70), OUT = process.env.OUT;
const psi = () => +/some .*total=(\d+)/.exec(fs.readFileSync('/proc/pressure/cpu', 'utf8'))[1];
const load = () => +fs.readFileSync('/proc/loadavg', 'utf8').split(' ')[0];
(async () => { const b = await chromium.launch(require('./real.js').launchOpts({ headed: !!process.env.HEADED, display: process.env.DISPLAY }));
  const R = Object.fromEntries(TREES.map(([n]) => [n, { tries: 0, cuts: [], fades: 0 }]));
  for (let round = 0; round < MAX; round++) { let more = false;
    for (const [name, port] of TREES) { const r = R[name]; if (r.cuts.length >= N) continue; more = true; r.tries++;
      const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
      await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', e => { window.__rv = performance.now(); window.__vt = !!e.viewTransition; }); });
      const p = await ctx.newPage(); await p.goto(`http://127.0.0.1:${port}/${PC}/${TO}`, { waitUntil: 'load' }); await p.goto(`http://127.0.0.1:${port}/${PC}/${FROM}`, { waitUntil: 'load' }); await p.waitForTimeout(300);
      await p.evaluate(fr => { const n = document.querySelector('nav.chips'); scrollTo({ top: fr ? Math.max(0, n.getBoundingClientRect().top + scrollY - fr * innerHeight) : 300, behavior: 'instant' }); }, FRAC ? +FRAC : 0); await p.waitForTimeout(200);
      const c = await p.evaluate(h => { const r = document.querySelector(`nav.chips a[href="${h}"]`).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, `/${PC}/${TO}`);
      const la = load(), ps0 = psi(); setTimeout(() => { r.__ps = (psi() - ps0) / 1000; }, 400); await p.mouse.move(c[0], c[1]); await p.mouse.down(); await p.mouse.up();
      for (let k = 0; k < 40; k++) { await p.mouse.move(c[0] + k * 5, c[1] + k * 3); await p.waitForTimeout(8); }
      for (let i = 0; i < 200 && !(await p.evaluate(h => location.pathname === h && window.__rv != null, `/${PC}/${TO}`).catch(() => false)); i++) await p.waitForTimeout(20);
      await p.waitForTimeout(800);
      const x = await p.evaluate(() => { const n = performance.getEntriesByType('navigation')[0], f = performance.getEntriesByName('first-paint')[0], fc = performance.getEntriesByName('first-contentful-paint')[0];
        return { fp: f ? f.startTime - n.responseStart : null, fcp: fc ? fc.startTime - n.responseStart : null, rv: window.__rv - n.responseStart, vt: window.__vt }; });
      if (x.vt) r.fades++; else r.cuts.push(Object.assign(x, { la, stall: r.__ps })); await ctx.close(); }
    if (!more) break; }
  const med = a => { const s = a.filter(v => v != null).sort((x, y) => x - y); return s.length ? s[s.length >> 1].toFixed(1) : '-'; };
  for (const [name] of TREES) { const r = R[name], c = r.cuts;
    console.log(`${name.padEnd(5)} cuts ${c.length}/${r.tries}  first paint ${med(c.map(v => v.fp))} ms after commit  (reveal ${med(c.map(v => v.rv))}, first paint - reveal ${med(c.map(v => v.fp - v.rv))}; fcp ${med(c.map(v => v.fcp))})  load ${med(c.map(v => v.la))}, CPU stall in the 400 ms after the press (PSI some) median ${med(c.map(v => v.stall))} ms, cuts with 150 ms or more ${c.filter(v => v.stall >= 150).length}`); }
  if (OUT) fs.writeFileSync(OUT, JSON.stringify(R)); await b.close(); })();
