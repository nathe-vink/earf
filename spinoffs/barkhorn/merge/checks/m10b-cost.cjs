// ta() cost: phone 390x664 at ratio RATIO, CPU throttled THROTTLE x, 120 taps near controls on 4 pages; median and max ms
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const sleep = ms => new Promise(r => setTimeout(r, ms));
const R = +(process.env.RATIO || 2), TH = +(process.env.THROTTLE || 4), PORT = process.env.PORT || 8851;
(async () => { const b = await chromium.launch(launchOpts({ extraArgs: ['--force-device-scale-factor=' + R] }));
  const ctx = await b.newContext({ viewport: { width: 390, height: 664 }, deviceScaleFactor: R, isMobile: true, hasTouch: true });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p); const all = [];
  for (const pg of ['hemisphere/dust', 'tropos/ice', 'core/fog', 'mantle/acid']) {
    await p.goto(`http://127.0.0.1:${PORT}/${pg}`, { waitUntil: 'load' }); await sleep(400);
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: TH });
    const t = await p.evaluate(() => { const out = []; let s = 11; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
      for (const sy of [0, document.querySelector('nav.chips').getBoundingClientRect().top + scrollY - 300, 1500]) { scrollTo({ top: sy, behavior: 'instant' });
        const C = [...document.querySelectorAll('nav.chips a, button.light, .ask .btn, details.all > summary, details.menu > summary, a')].map(e => e.getBoundingClientRect()).filter(r => r.width && r.bottom > 0 && r.top < innerHeight);
        for (let k = 0; k < 10 && C.length; k++) { const r = C[Math.floor(rnd() * C.length)]; const x = r.left + rnd() * r.width + (rnd() - .5) * 20, y = r.top + rnd() * r.height + (rnd() - .5) * 20, w = [6, 12, 20, 32][Math.floor(rnd() * 4)];
          const t0 = performance.now(); ta(x, y, w, w); out.push(performance.now() - t0); if (out.length === 1) window.__first = out[0]; } } return [out, window.__first]; }).then(([o, f]) => { console.log("first call", f.toFixed(1)); return o; });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 }); all.push(...t); }
  all.sort((a, b) => a - b); console.log(`ratio ${R} cpu x${TH}: ta() ${all.length} calls, median ${all[all.length >> 1].toFixed(1)} ms, p90 ${all[Math.floor(all.length * .9)].toFixed(1)}, max ${all[all.length - 1].toFixed(1)}`); await b.close(); })();
