// effect-g.js (gesture-path oracle): does recording change the outcome? Replays a stratified sample of taps from an
// oracle-g.js results file on fresh pages WITHOUT any listener of ours, and judges each tap by its effect only: a
// navigation the page requests (CDP Page.frameRequestedNavigation: links, mailto:, same-URL loads), a same-document
// jump (Page.navigatedWithinDocument: #contact), a details element toggling (the Menu, All specifications), or LIGHT's
// aria-pressed flipping. Each fresh page is checked with DOMDebugger.getEventListeners first (no pointer/touch listener).
// usage: node effect-g.js --tree <site dir> --port <p> --from <results.json> --out <json> [--n 60]
const fs = require('fs'), path = require('path');
const L = require('./lib-g.js');
const A = process.argv.slice(2), arg = (k, d) => { const i = A.indexOf('--' + k); return i < 0 ? d : A[i + 1]; };
const TREE = arg('tree'), PORT = Number(arg('port')), FROM = arg('from'), OUT = arg('out'), N = Number(arg('n', 60));
const BASE = 'http://127.0.0.1:' + PORT;
(async () => {
  const R = JSON.parse(fs.readFileSync(FROM, 'utf8'));
  const by = new Map();
  R.taps.filter(t => t.chrome.click || t.chrome.ctlKind === 'none').forEach(t => { const k = t.chrome.ctlKind; if (!by.has(k)) by.set(k, []); by.get(k).push(t); });
  // also the taps with no click at all, as their own stratum
  const nc = R.taps.filter(t => !t.chrome.click); if (nc.length) by.set('no-click', nc);
  const pick = [], keys = [...by.keys()].sort();
  const step = new Map(keys.map(k => [k, Math.max(1, Math.floor(by.get(k).length / 10))]));
  for (let round = 0; pick.length < N && round < 40; round++) for (const k of keys) { const a = by.get(k), i = round * step.get(k); if (i < a.length && pick.length < N && !pick.includes(a[i])) pick.push(a[i]); }
  const srv = L.startServer(TREE, PORT);
  await L.waitHttp(BASE);
  const b = await L.launchPhone('effect-g.js ' + path.basename(OUT));
  const out = [];
  try {
    for (const t of pick) {
      const { ctx, p, s } = await L.phoneCtx(b, t.vw, t.vh);
      await s.send('Page.enable');
      const navs = [];
      s.on('Page.frameRequestedNavigation', e => navs.push({ how: 'request', url: e.url, reason: e.reason }));
      s.on('Page.navigatedWithinDocument', e => navs.push({ how: 'within', url: e.url }));
      await p.goto('about:blank');
      await p.goto(BASE + t.page, { waitUntil: 'load' });
      await p.evaluate(async sy => {
        const sleep = ms => new Promise(r => setTimeout(r, ms));
        await document.fonts.ready;
        if (document.querySelector('.fig.sw[data-twin]')) for (let i = 0; i < 40 && !document.querySelector('.fig.sw img.sw-alt'); i++) await sleep(100);
        scrollTo(0, sy);
        for (let i = 0; i < 60; i++) { const pend = [...document.images].filter(im => { const r = im.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > -innerHeight && r.top < 2 * innerHeight && !im.complete; }); if (!pend.length) break; await sleep(100); }
        await sleep(500);
      }, t.sy);
      const proof = await L.listenerProof(s);
      const st = () => p.evaluate(() => ({ u: location.href, sy: scrollY, menu: !!(document.querySelector('details.menu') || {}).open, all: !!(document.querySelector('details.all') || {}).open, light: (document.querySelector('button.light') || { getAttribute: () => null }).getAttribute('aria-pressed') })).catch(e => ({ err: String(e).slice(0, 80) }));
      const before = await st();
      const syNow = before.sy;
      navs.length = 0;
      await L.tap(s, Math.fround(t.x), Math.fround(t.y), t.rx == null ? t.r : t.rx, t.ry == null ? t.r : t.ry);
      await L.sleep(1200);
      const after = await st();
      let eff = 'none';
      const n0 = navs[0];
      if (n0) eff = (n0.how === 'within' ? 'jump ' : 'nav ') + n0.url.replace(BASE, '');
      else if (after.menu !== before.menu) eff = 'toggle menu';
      else if (after.all !== before.all) eff = 'toggle all-specs';
      else if (after.light !== before.light) eff = 'toggle light';
      const c = t.chrome, k = c.ctlKind;
      let exp = 'none';
      const hrefM = /\{(.*)\}$/.exec(c.ctl);
      if (!c.click) exp = 'none';
      else if (k === 'menu') exp = 'toggle menu'; else if (k === 'all-specs') exp = 'toggle all-specs'; else if (k === 'light') exp = 'toggle light';
      else if (k !== 'none' && hrefM) { const href = hrefM[1]; exp = href.startsWith('#') ? 'jump ' + t.page + href : 'nav ' + href; }
      const okMatch = exp === eff || (exp.startsWith('nav ') && eff.startsWith('nav ') && eff.slice(4).startsWith(exp.slice(4))) || (exp.startsWith('jump ') && eff.startsWith('jump ') && eff.endsWith(exp.slice(exp.indexOf('#'))));
      out.push({ id: t.id, page: t.page, vp: t.vw + 'x' + t.vh, sy: t.sy, syNow, x: t.x, y: t.y, r: t.r, recorded: c.ctl, kind: k, click: c.click, expected: exp, unrecorded: eff, navs: navs.slice(0, 3), match: okMatch,
        emuG: t.emu['emu-g'] ? t.emu['emu-g'].ctl : null, listeners: proof.types, pointerOrTouch: proof.pointerOrTouch.length });
      console.log(okMatch ? 'SAME' : 'DIFF', t.id, t.page, t.vw + 'x' + t.vh, 'sy', t.sy, 'r', t.r, '|', exp, '|', eff, '| p/t listeners', proof.pointerOrTouch.length);
      await ctx.close();
    }
  } finally {
    await b.close().catch(() => {});
    L.stopServer(srv, PORT);
  }
  const sum = { n: out.length, same: out.filter(o => o.match).length, diff: out.filter(o => !o.match).map(o => o.id), byExpected: {}, pointerOrTouchListeners: out.reduce((a, o) => a + o.pointerOrTouch, 0) };
  out.forEach(o => { const k = o.expected.split(' ').slice(0, 2).join(' ').replace(/\/[a-z]+$/, ''); sum.byExpected[o.kind] = (sum.byExpected[o.kind] || 0) + 1; });
  fs.writeFileSync(OUT, JSON.stringify({ summary: sum, rows: out }, null, 1));
  console.log(JSON.stringify(sum));
})().catch(e => { console.error('ERR', e); process.exit(1); });
