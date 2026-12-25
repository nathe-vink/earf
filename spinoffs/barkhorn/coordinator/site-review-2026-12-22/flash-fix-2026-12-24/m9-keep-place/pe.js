// Q1 probe: does ::view-transition{pointer-events:none} let presses during the fade reach the new page natively?
// usage: node pe.js <out.json> [reps]
const fs = require('fs');
const L = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8d-code/tools/lib.js');
const { sleep, mkctx, getLog, errSum, errCount, launch } = L;
const TREES = { KPE: 'http://127.0.0.1:8971', KP: 'http://127.0.0.1:8972', M7C: 'http://127.0.0.1:8973' };
const [OUT, REPS] = [process.argv[2], +(process.argv[3] || 2)];
const CASES = [];
for (const tree of ['KPE', 'KP', 'M7C']) for (let rep = 0; rep < REPS; rep++) {
  CASES.push({ tree, rep, dev: 'desk', kind: 'click', off: 60 });
  CASES.push({ tree, rep, dev: 'desk', kind: 'click', off: 150 });
  CASES.push({ tree, rep, dev: 'desk', kind: 'hold', off: 180, hold: 110 });
  CASES.push({ tree, rep, dev: 'desk', kind: 'middle', off: 60 });
  CASES.push({ tree, rep, dev: 'desk', kind: 'ctrl', off: 60 });
  CASES.push({ tree, rep, dev: 'phone844', kind: 'menu', off: 60 });
  CASES.push({ tree, rep, dev: 'phone844', kind: 'gap', off: 60 });
  CASES.push({ tree, rep, dev: 'phone844', kind: 'chiptap', off: 60 });
}
async function run(b, c) {
  const { ctx, p, s, E } = await mkctx(b, c.dev);
  const B = TREES[c.tree];
  const [pc, from, to, third] = c.dev === 'desk' ? ['core', 'ice', 'smoke', 'fog'] : ['hemisphere', 'ember', 'dust', 'acid'];
  const second = `/${pc}/${to}`, thirdP = `/${pc}/${third}`;
  let armed = false, tRev = null, info = null;
  await ctx.exposeBinding('__rev', (src, i) => { if (armed && tRev === null && i.path === second) { tRev = Date.now(); info = i; } });
  const pops = []; ctx.on('page', q => pops.push(q));
  const rec = Object.assign({}, c);
  try {
    await p.goto(B + `/${pc}/${from}`, { waitUntil: 'load' }); await sleep(400);
    const g = await p.evaluate(([to, third]) => { const R = e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; };
      const a = document.querySelector(`nav.chips a[data-c="${to}"]`), b3 = document.querySelector(`nav.chips a[data-c="${third}"]`), m = document.querySelector('details.menu summary');
      return { to: R(a), third: R(b3), menu: m ? R(m) : null, sy: scrollY, vh: innerHeight }; }, [to, third]);
    rec.geo = g;
    const ctr = r => [r[0] + r[2] / 2, r[1] + r[3] / 2];
    armed = true;
    if (c.dev === 'desk') { const [x, y] = ctr(g.to); await p.mouse.move(x, y); await p.mouse.click(x, y); }
    else { const [x, y] = ctr(g.to); await p.touchscreen.tap(x, y); }
    for (let i = 0; i < 1500 && tRev === null; i++) await sleep(2);
    if (tRev === null) throw new Error('no reveal');
    rec.revVt = info.vt;
    const w = tRev + c.off - Date.now(); if (w > 0) await sleep(w);
    const [tx, ty] = ctr(g.third);
    if (c.kind === 'click') await p.mouse.click(tx, ty);
    else if (c.kind === 'hold') { await p.mouse.move(tx, ty); await p.mouse.down(); await sleep(c.hold); await p.mouse.up(); }
    else if (c.kind === 'middle') await p.mouse.click(tx, ty, { button: 'middle' });
    else if (c.kind === 'ctrl') { await p.keyboard.down('Control'); await p.mouse.click(tx, ty); await p.keyboard.up('Control'); }
    else if (c.kind === 'menu') { const [mx, my] = ctr(g.menu); await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: mx, y: my, radiusX: 6, radiusY: 6 }] }); await sleep(40); await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    else if (c.kind === 'gap') { const gx = g.third[0] - 4, gy = g.third[1] + g.third[3] / 2; rec.gapPt = [gx, gy];
      await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: gx, y: gy, radiusX: 6, radiusY: 6 }] }); await sleep(40); await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    else if (c.kind === 'chiptap') { await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: tx, y: ty, radiusX: 6, radiusY: 6 }] }); await sleep(40); await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
    await sleep(1500);
    rec.end = await p.evaluate(() => ({ u: location.pathname, sy: Math.round(scrollY), menu: (document.querySelector('details.menu') || {}).open || false, act: document.activeElement ? document.activeElement.nodeName : null })).catch(e => ({ err: String(e).slice(0, 80) }));
    rec.pops = pops.map(q => { try { return new URL(q.url()).pathname; } catch (e) { return q.url(); } });
  } catch (e) { rec.err = String(e).split('\n')[0].slice(0, 160); }
  const Lg = await getLog(p); const S = errSum(Lg, E); rec.n = errCount(S);
  rec.presses = Lg.filter(x => x.p === second && ['pointerdown', 'mousedown', 'mouseup', 'click', 'auxclick'].includes(x.ev)).map(x => `${x.ev}${x.tr ? '' : '(s)'}:${x.tg}@${x.dt}${x.vtA ? 'VT' : ''}`);
  rec.fade2 = Lg.some(x => x.ev === 'fade?' && x.p === second && x.fade);
  const u = (rec.end || {}).u;
  rec.outcome = { click: u === thirdP ? 'went-on' : 'LOST', hold: u === thirdP ? 'went-on' : 'LOST', chiptap: u === thirdP ? 'went-on' : 'LOST',
    middle: rec.pops && rec.pops.length ? 'new-tab' : (u === second ? 'LOST' : 'SAME-TAB ' + u), ctrl: rec.pops && rec.pops.length ? 'new-tab' : (u === thirdP ? 'SAME-TAB' : 'LOST'),
    menu: rec.end && rec.end.menu ? 'menu-open' : 'LOST', gap: u === thirdP || (u && u !== second) ? 'went-on ' + u : 'LOST' }[c.kind];
  if (rec.err) rec.outcome = 'STEPERR ' + rec.err;
  for (const q of pops) await q.close().catch(() => {});
  await ctx.close();
  return rec;
}
(async () => {
  const b = await launch();
  const out = { chromium: b.version(), runs: [] };
  for (const c of CASES) { const r = await run(b, c); out.runs.push(r);
    console.log(`${r.tree.padEnd(4)} ${r.dev.padEnd(8)} ${r.kind.padEnd(7)} +${r.off} r${r.rep} vt=${r.revVt} fade2=${r.fade2} => ${r.outcome}  errs=${r.n} | ${r.presses.join(' ')}`); }
  await b.close();
  fs.writeFileSync(OUT, JSON.stringify(out, null, 1));
  const sum = {}; for (const r of out.runs) { const k = `${r.tree} ${r.kind}`; sum[k] = sum[k] || {}; const o = String(r.outcome).split(' ')[0]; sum[k][o] = (sum[k][o] || 0) + 1; }
  for (const [k, v] of Object.entries(sum)) console.log('SUM', k.padEnd(12), JSON.stringify(v));
})().catch(e => { console.error('FATAL', e && e.stack || e); process.exit(1); });
