// calcheck-g.js: emu-g.js's adjG against every calibration measurement in calib-g.json, on the same synthetic page
// (no taps: adjG is evaluated in the page). Reach boundaries by the same 11-step search over adjG; moved taps with
// opts.upX/upY; contact-size changes with opts.major; click points with window.__adjDebug (the snapped point).
// usage: node calcheck-g.js [calib-g.json] [out.json]
const fs = require('fs'), path = require('path');
const L = require('./lib-g.js');
const E = L.E, CAL = 'http://127.0.0.1:8983';
const C = JSON.parse(fs.readFileSync(process.argv[2] || path.join(E, 'calib-g.json'), 'utf8'));
const OUT = process.argv[3] || path.join(E, 'calcheck-g.json');
const SRC = fs.readFileSync(path.join(E, 'emu-g.js'), 'utf8');
(async () => {
  const srv = L.startServer(path.join(E, 'calsite'), 8983);
  await L.waitHttp(CAL);
  const b = await L.launchPhone('calcheck-g.js');
  const res = { reach: [], shape: [], move: [], hot: [], android: [] };
  let ok = 0, bad = 0;
  try {
    const { ctx, p } = await L.phoneCtx(b, 390, 664, { opened: false });
    await p.goto(CAL + '/', { waitUntil: 'load' });
    await p.evaluate(`window.adjG = (function(){\n${SRC}\n;return adjG;})();`);
    res.ua = await p.evaluate(() => ({ ua: navigator.userAgent, platform: navigator.userAgentData ? navigator.userAgentData.platform : null, mobile: navigator.userAgentData ? navigator.userAgentData.mobile : null, dpr: devicePixelRatio, maxTouchPoints: navigator.maxTouchPoints }));
    // the same 11-step search as calib-g.js, over adjG; kind 'left': (100 - d, 315), 'top': (130, 300 - d)
    const search = (kind, rx, ry, extra) => p.evaluate(([kind, rx, ry, extra]) => {
      const hit = d => {
        const f = Math.fround, x = kind === 'left' ? 100 - d : 130, y = kind === 'left' ? 315 : 300 - d;
        const o = {};
        if (extra && extra.dx != null) o.upX = f(x + extra.dx);
        if (extra && extra.dy != null) o.upY = f(y + extra.dy);
        if (extra && extra.major != null) o.major = extra.major;
        if (extra && extra.android) o.android = true;
        if (extra && extra.upX0 != null) o.upX = f(x + extra.upX0);
        const el = window.adjG(f(x), f(y), f(2 * rx), f(2 * ry), o);
        return !!el && el.id === 'b';
      };
      let lo = 0, hi = 24;
      for (let k = 0; k < 11; k++) { const d = (lo + hi) / 2; if (hit(d)) lo = d; else hi = d; }
      return { lastHit: lo, firstMiss: hi };
    }, [kind, rx, ry, extra || null]);
    const same = (a, m) => a.lastHit === m.lastHit && a.firstMiss === m.firstMiss;
    for (const m of C.reach || []) {
      const l = await search('left', m.r, m.r), t = await search('top', m.r, m.r);
      const s = same(l, m.left) && same(t, m.top); s ? ok++ : bad++;
      res.reach.push({ r: m.r, measured: [m.left.lastHit, m.left.firstMiss, m.top.lastHit, m.top.firstMiss], adjG: [l.lastHit, l.firstMiss, t.lastHit, t.firstMiss], same: s });
      const a = await search('left', m.r, m.r, { android: true });
      res.android.push({ r: m.r, androidReachLeft: (a.lastHit + a.firstMiss) / 2 });
    }
    for (const m of C.shape || []) {
      const l = await search('left', m.rx, m.ry), t = await search('top', m.rx, m.ry);
      const s = same(l, m.left) && same(t, m.top); s ? ok++ : bad++;
      res.shape.push({ rx: m.rx, ry: m.ry, measured: [m.left.lastHit, m.left.firstMiss, m.top.lastHit, m.top.firstMiss], adjG: [l.lastHit, l.firstMiss, t.lastHit, t.firstMiss], same: s });
    }
    for (const m of C.move || []) {
      let a;
      if (typeof m.r === 'string') { const [r0, r1] = m.r.split('->').map(Number); a = await search('left', r0, r0, { major: 2 * Math.max(r0, r1), upX0: 0.0625 }); }
      else if (m.delta === '+5 then back') a = await search('left', m.r, m.r, { dx: 0 });
      else a = await search(m.axis === 'x' ? 'left' : 'top', m.r, m.r, m.axis === 'x' ? { dx: m.delta } : { dy: m.delta });
      const s = same(a, m.reachFromDown); s ? ok++ : bad++;
      res.move.push({ axis: m.axis, delta: m.delta, r: m.r, measured: [m.reachFromDown.lastHit, m.reachFromDown.firstMiss], adjG: [a.lastHit, a.firstMiss], same: s });
    }
    // click points: Chromium's clientX/Y are floored, offsetX/Y rounded; B's box starts at whole px (100, 300)
    for (const m of C.hot || []) {
      const q = await p.evaluate(([x, y, r]) => { window.__adjDebug = true; const el = window.adjG(Math.fround(x), Math.fround(y), Math.fround(2 * r), Math.fround(2 * r)); const d = window.__adjLast; window.__adjDebug = false; return { tg: el && el.id, snap: d.snap }; }, [m.x, m.y, m.r]);
      const ck = m.ck, sx = q.snap ? q.snap[0] : null, sy = q.snap ? q.snap[1] : null;
      const s = !!ck && q.tg === ck.tg && Math.floor(sx) === ck.x && Math.floor(sy) === ck.y && Math.round(sx - 100) === ck.ox && Math.round(sy - 300) === ck.oy;
      s ? ok++ : bad++;
      res.hot.push({ kind: m.kind, x: m.x, y: m.y, r: m.r, measured: ck, adjGSnap: q.snap, adjGTarget: q.tg, same: s });
    }
    await ctx.close();
  } finally { await b.close().catch(() => {}); L.stopServer(srv, 8983); }
  res.summary = { checks: ok + bad, same: ok, differ: bad };
  fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
  console.log('UA', JSON.stringify(res.ua));
  console.log(JSON.stringify(res.summary), 'android reach (left) by r:', res.android.map(a => a.r + ':' + a.androidReachLeft.toFixed(3)).join(' '));
  for (const k of ['reach', 'shape', 'move', 'hot']) res[k].filter(x => !x.same).forEach(x => console.log('DIFF', k, JSON.stringify(x)));
})().catch(e => { console.error(e); process.exit(1); });
