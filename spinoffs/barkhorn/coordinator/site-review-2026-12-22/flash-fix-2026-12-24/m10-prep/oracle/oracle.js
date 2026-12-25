// oracle.js (m10-oracle): Chromium's OWN touch adjustment at rest on EARF product pages, against JavaScript ports.
// usage: node oracle.js --tree <site dir> --port <p> --emu <file that defines adj>[,<file>...] --out <json> [--quick]
//        [--sample <sample.json>] [--taps <results.json>] [--only <comma list of tap ids>] [--mode prevent|observe]
// For each tap (page, viewport, scroll, x, y, radius): load the page directly (no transition), scroll, wait for load,
// fonts, in-view pictures and 500 ms; run every adj(x, y, w, h) with what the pointerdown will report (x, y as float32,
// w = h = 2 x radius), then dispatch CDP touchStart/touchEnd with radiusX = radiusY = radius and record the click's
// composedPath()[0], its closest control (a[href],button,summary,label,input,select,textarea,[tabindex]) or 'none'
// (no click or no control), and the pointerdown's x, y, width, height and target. The click and mousedown are
// cancelled at window capture (no navigation, toggle or focus; window is not a DOM node, so this does not change what
// Chromium adjusts to). The scroll is put back before every tap. Gate launch (real.js), headless, phone at ratio 2.
// --taps replays the taps of an earlier results file (same pages, viewports, scroll offsets, points and radii).
const fs = require('fs'), path = require('path'), cp = require('child_process');
const L = require('./lib.js');
const A = process.argv.slice(2), arg = (k, d) => { const i = A.indexOf('--' + k); return i < 0 ? d : (A[i + 1] && !A[i + 1].startsWith('--') ? A[i + 1] : true); };
const TREE = arg('tree'), PORT = Number(arg('port')), OUT = arg('out'), QUICK = !!arg('quick', false), MODE = arg('mode', 'prevent');
const EMUS = String(arg('emu', '')).split(',').filter(Boolean);
const SAMPLE = JSON.parse(fs.readFileSync(arg('sample', path.join(__dirname, 'sample.json')), 'utf8'));
const REPLAY = arg('taps', null), ONLY = arg('only', null);
if (!TREE || !PORT || !OUT || !EMUS.length) { console.error('usage: node oracle.js --tree <site dir> --port <p> --emu <file>[,<file>] --out <json> [--quick] [--sample f] [--taps f] [--only ids]'); process.exit(2); }
const PIDS = path.join(__dirname, 'pids.txt');
const BASE = 'http://127.0.0.1:' + PORT;
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

// ---------------------------------------------------------------- in-page helpers (installed after each load)
function helpers() {
  if (window.__O) return;
  const CTL = 'a[href],button,summary,label,input,select,textarea,[tabindex]';
  const ctlOf = el => (el && el.closest ? el.closest(CTL) : null);
  const path = el => {
    if (!el || el.nodeType !== 1) return el ? String(el.nodeName) : null;
    const p = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.documentElement; e = e.parentElement) {
      let i = 1; for (let s = e.previousElementSibling; s; s = s.previousElementSibling) i++;
      p.unshift(e.tagName.toLowerCase() + ':nth-child(' + i + ')');
    }
    return 'html>' + p.join('>');
  };
  const desc = el => {
    if (!el) return 'none';
    if (el.nodeType !== 1) return String(el.nodeName);
    let s = el.tagName.toLowerCase();
    if (el.id) s += '#' + el.id;
    if (typeof el.className === 'string' && el.className.trim()) s += '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.');
    if (el.getAttribute('data-c')) s += '[' + el.getAttribute('data-c') + ']';
    const hr = el.getAttribute('href'); if (hr) s += '{' + hr.slice(0, 32) + '}';
    return s;
  };
  // where a control sits on the page, for reading the results
  const kind = c => {
    if (!c) return 'none';
    if (c.closest('nav.chips')) return 'chip';
    if (c.closest('details.menu')) return c.tagName === 'SUMMARY' ? 'menu' : 'menu-link';
    if (c.closest('nav.nav.main')) return 'nav';
    if (c.closest('nav.crumbs')) return 'crumb';
    if (c.matches('a.brand')) return c.closest('footer') ? 'foot-brand' : 'brand';
    if (c.matches('button.light')) return 'light';
    if (c.closest('details.all')) return 'all-specs';
    if (c.matches('.ask a.btn')) return 'order';
    if (c.closest('.lamp-names')) return 'lamp-name';
    if (c.closest('.kin')) return 'kin';
    if (c.matches('a.mail')) return 'mail';
    if (c.closest('.write-side')) return 'write-btn';
    if (c.closest('footer')) return 'foot';
    return 'other';
  };
  // hash + PRNG
  const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h >>> 0; };
  const prng = seed => { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
  const g16 = v => Math.round(v * 16) / 16;
  const vis = () => {
    const out = [], VW = innerWidth, VH = innerHeight;
    document.querySelectorAll(CTL).forEach(c => {
      const r = c.getBoundingClientRect();
      if (!(r.width > 0 && r.height > 0)) return;
      const x0 = Math.max(r.left, 0), x1 = Math.min(r.right, VW), y0 = Math.max(r.top, 0), y1 = Math.min(r.bottom, VH);
      if (!(x1 > x0 && y1 > y0)) return;
      const st = document.elementsFromPoint((x0 + x1) / 2, (y0 + y1) / 2);
      if (!st.some(e => e === c || c.contains(e))) return;
      out.push({ c, r });
    });
    return out;
  };
  const gen = (key, nU, nE, edgeMax) => {
    const rnd = prng(fnv(key)), VW = innerWidth, VH = innerHeight, taps = [];
    for (let i = 0; i < nU; i++) taps.push({ kind: 'uniform', x: g16(rnd() * VW), y: g16(rnd() * VH) });
    const V = vis();
    for (let i = 0, guard = 0; i < nE && V.length && guard < 200; guard++) {
      const { c, r } = V[Math.floor(rnd() * V.length)], e = Math.floor(rnd() * 4), d = rnd() * edgeMax, u = rnd();
      const ax0 = Math.max(r.left, 0), ax1 = Math.min(r.right, VW), ay0 = Math.max(r.top, 0), ay1 = Math.min(r.bottom, VH);
      let x, y;
      if (e === 0) { x = ax0 + u * (ax1 - ax0); y = r.top - d; } else if (e === 1) { x = ax0 + u * (ax1 - ax0); y = r.bottom + d; }
      else if (e === 2) { x = r.left - d; y = ay0 + u * (ay1 - ay0); } else { x = r.right + d; y = ay0 + u * (ay1 - ay0); }
      x = g16(x); y = g16(y);
      if (!(x >= 0 && x < VW && y >= 0 && y < VH)) continue;
      taps.push({ kind: 'edge', x, y, near: desc(c), edge: 'tblr'[e], d: Math.round(d * 100) / 100 }); i++;
    }
    return taps;
  };
  const geom = () => {
    const q = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom, cx: (r.left + r.right) / 2 }; };
    const chips = q('nav.chips'), order = q('.ask a.btn'), light = q('button.light:not([hidden])');
    const cur = location.pathname.split('/')[2];
    const sm = q('nav.chips a[data-c="' + (cur === 'smoke' ? 'fog' : 'smoke') + '"]');
    return { sy: scrollY, chips, order, light, smoke: sm };
  };
  window.__O = { CTL, ctlOf, path, desc, kind, gen, geom, vis };
}

// ---------------------------------------------------------------- server, browser
function startServer() {
  // (ss and netstat are not installed here: try to connect instead)
  const busy = cp.spawnSync('python3', ['-I', '-c', `import socket,sys; s=socket.socket(); sys.exit(0 if s.connect_ex(('127.0.0.1',${PORT}))==0 else 1)`]).status === 0;
  if (busy) { console.error('port ' + PORT + ' is in use; this tool starts its own server'); process.exit(3); }
  const srv = cp.spawn('python3', ['/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/serve.py', TREE, String(PORT)], { stdio: 'ignore' });
  fs.appendFileSync(PIDS, srv.pid + ' serve.py ' + TREE + ' port ' + PORT + ' (started and stopped by oracle.js pid ' + process.pid + ')\n');
  return srv;
}
const waitHttp = async () => { for (let i = 0; i < 100; i++) { try { const r = await fetch(BASE + '/'); if (r.status) return; } catch (e) {} await L.sleep(100); } throw new Error('server did not answer'); };

async function settle(p, label) {
  // load, fonts, the light switch's twin picture (inserted after load), in-view pictures, 500 ms, then a stable layout
  await p.evaluate(async () => {
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    if (document.readyState !== 'complete') await new Promise(r => addEventListener('load', r, { once: true }));
    await document.fonts.ready;
    if (document.querySelector('.fig.sw[data-twin]')) for (let i = 0; i < 40 && !document.querySelector('.fig.sw img.sw-alt'); i++) await sleep(100);
    for (let i = 0; i < 60; i++) {
      const pend = [...document.images].filter(im => { const r = im.getBoundingClientRect(); return r.bottom > -innerHeight && r.top < 2 * innerHeight && !im.complete; });
      if (!pend.length) break; await sleep(100);
    }
    await sleep(500);
    for (let i = 0; i < 20; i++) {
      const sig = () => { const c = document.querySelector('nav.chips'); return [document.documentElement.scrollHeight, c ? c.getBoundingClientRect().top : 0, scrollY].join(','); };
      const a = sig(); await sleep(150); if (sig() === a) break;
    }
  });
}
async function quiet(p) { // hover transitions started by a tap (e.g. the family tiles' picture scale) run out
  await p.evaluate(async () => {
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    for (let i = 0; i < 60; i++) {
      const run = document.getAnimations().filter(a => a.playState === 'running' && a.effect && isFinite(a.effect.getComputedTiming().endTime));
      if (!run.length) return; await sleep(25);
    }
  });
}

// ---------------------------------------------------------------- plan
function plan() {
  if (REPLAY) {
    const R = JSON.parse(fs.readFileSync(REPLAY, 'utf8'));
    let taps = R.taps.map(t => ({ id: t.id, page: t.page, vw: t.vw, vh: t.vh, sy: t.sy, scroll: t.scroll, kind: t.kind, x: t.x, y: t.y, r: t.r, near: t.near, edge: t.edge, d: t.d, rep: t.rep }));
    if (ONLY) { const s = new Set(String(ONLY).split(',')); taps = taps.filter(t => s.has(t.id)); }
    const groups = new Map();
    taps.forEach(t => { const k = t.page + '|' + t.vw + 'x' + t.vh; if (!groups.has(k)) groups.set(k, { page: t.page, vw: t.vw, vh: t.vh, fixed: [] }); groups.get(k).fixed.push(t); });
    return [...groups.values()];
  }
  const S = QUICK ? Object.assign({}, SAMPLE, SAMPLE.quick) : SAMPLE;
  const groups = [];
  for (const [vw, vh] of S.viewports) for (const pc of S.pieces) for (const co of S.colours) {
    const page = '/' + pc + '/' + co;
    const g = { page, vw, vh, scrolls: S.scrolls, radii: S.radii, nU: S.uniform, nE: S.edge, edgeMax: S.edgeMax, repro: [] };
    if (!QUICK) for (const rp of SAMPLE.repro) if (rp.pieces.includes(pc)) for (const v of rp.viewports) if (v[0] === vw && v[1] === vh) g.repro.push(Object.assign({ sy: v[2] }, rp));
    groups.push(g);
  }
  return groups;
}

// ---------------------------------------------------------------- main
(async () => {
  const t0 = Date.now();
  const srv = startServer();
  let b = null;
  const results = { meta: { tool: 'm10-oracle oracle.js', tree: TREE, port: PORT, emus: EMUS, mode: MODE, quick: QUICK, replay: REPLAY, sample: SAMPLE, started: new Date().toISOString() }, taps: [] };
  const emuSrc = EMUS.map(f => ({ name: path.basename(f, '.js'), src: fs.readFileSync(f, 'utf8') }));
  try {
    await waitHttp();
    b = await L.launchPhone(); L.notePids('oracle ' + path.basename(OUT));
    results.meta.browser = b.version();
    const groups = plan();
    let n = 0;
    for (const g of groups) {
      const { ctx, p, s } = await L.phoneCtx(b, g.vw, g.vh);
      await p.goto('about:blank');
      await p.goto(BASE + g.page, { waitUntil: 'load' });
      await p.evaluate(helpers);
      await p.evaluate(L.recorder, MODE);
      for (const e of emuSrc) await p.evaluate(`window.__emus = window.__emus || {}; window.__emus[${JSON.stringify(e.name)}] = (function(){\n${e.src}\n;return adj;})();`);
      await settle(p);
      const maxY = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight);
      // the scroll offsets and taps of this page load
      const jobs = [];
      if (g.fixed) {
        const bySy = new Map(); g.fixed.forEach(t => { if (!bySy.has(t.sy)) bySy.set(t.sy, []); bySy.get(t.sy).push(t); });
        for (const [sy, ts] of bySy) jobs.push({ sy, scroll: ts[0].scroll, taps: ts });
      } else {
        for (const sc of g.scrolls) {
          let sy = 0;
          if (sc === 'chips') sy = await p.evaluate(() => { const c = document.querySelector('nav.chips'); return c ? Math.round(c.getBoundingClientRect().top + scrollY) : 0; });
          else if (sc === 'mid') sy = Math.round(1.5 * g.vh); else if (sc === 'deep') sy = 3 * g.vh;
          sy = Math.max(0, Math.min(sy, maxY));
          jobs.push({ sy, scroll: sc, gen: true });
        }
        for (const rp of g.repro) jobs.push({ sy: Math.min(rp.sy, maxY), scroll: 'repro-' + rp.sy, rep: rp });
      }
      for (const job of jobs) {
        await p.evaluate(sy => scrollTo(0, sy), job.sy);
        await settle(p);
        const sy = await p.evaluate(() => scrollY);
        let taps = job.taps || [];
        if (job.gen) {
          for (const r of g.radii) {
            const key = [SAMPLE.seed, g.page, g.vw + 'x' + g.vh, job.scroll, r].join('|');
            const ts = await p.evaluate(a => window.__O.gen(...a), [key, g.nU, g.nE, g.edgeMax]);
            ts.forEach(t => taps.push(Object.assign(t, { r })));
          }
        } else if (job.rep) {
          const G = await p.evaluate(() => window.__O.geom());
          const rp = job.rep;
          if (rp.name === 'heroTap') {
            for (const r of rp.radii) {
              for (const x of rp.xs) for (const dy of rp.docYs) { const y = dy - sy; if (y >= 0 && y < g.vh) taps.push({ kind: 'repro', rep: 'heroTap', x, y, r }); }
              if (G.light) taps.push({ kind: 'repro', rep: 'aboveLight', x: Math.round(G.light.cx * 16) / 16, y: Math.round((G.light.t - rp.aboveLight) * 16) / 16, r });
            }
          } else if (rp.name === 'gapTap' && G.smoke && G.chips && G.order) {
            const mid = (G.chips.b + G.order.t) / 2;
            for (const r of rp.radii) for (const dy of rp.dys) taps.push({ kind: 'repro', rep: 'gapTap' + (dy ? (dy > 0 ? '+' : '') + dy : ''), x: Math.round(G.smoke.cx * 16) / 16, y: Math.round((mid + dy) * 16) / 16, r });
          }
        }
        for (const t of taps) {
          const id = t.id || ('t' + (n + 1));
          n++;
          const fx = Math.fround(t.x), fy = Math.fround(t.y), w = Math.fround(2 * t.r);
          // the scroll, then the ports (before the tap: the state Chromium adjusts in)
          const pre = await p.evaluate(([sy, x, y, w, names]) => {
            if (scrollY !== sy) scrollTo(0, sy);
            window.__pre = {}; const o = { sy: scrollY };
            for (const nm of names) {
              const q = performance.now(); let el = null, err = null;
              try { el = window.__emus[nm](x, y, w, w); } catch (e) { err = String(e && e.stack || e).slice(0, 300); }
              window.__pre[nm] = el; o[nm] = { ms: Math.round((performance.now() - q) * 10) / 10, err };
            }
            window.__orc.pd = null; window.__orc.ck = null;
            return o;
          }, [job.sy, fx, fy, w, emuSrc.map(e => e.name)]);
          await L.tap(s, fx, fy, t.r, t.r);
          let ck = null;
          for (let i = 0; i < 60 && !ck; i++) { await L.sleep(i < 10 ? 5 : 10); ck = await p.evaluate(() => !!window.__orc.ck); }
          const res = await p.evaluate(names => {
            const O = window.__O, o = window.__orc, ck = o.ck, pd = o.pd;
            const ctl = ck ? ck.ctl : null, tg = ck ? ck.tg : null;
            const out = {
              chrome: { click: !!ck, tg: O.desc(tg), tgPath: O.path(tg), ctl: O.desc(ctl), ctlKind: O.kind(ctl), ctlPath: ctl ? O.path(ctl) : null, cx: ck ? ck.x : null, cy: ck ? ck.y : null, ox: ck ? ck.ox : null, oy: ck ? ck.oy : null,
                pd: pd ? { x: pd.x, y: pd.y, w: pd.w, h: pd.h, type: pd.type, tg: O.desc(pd.tg), same: pd.tg === tg } : null },
              syAfter: scrollY, emu: {}
            };
            for (const nm of names) {
              const el = window.__pre[nm], ec = O.ctlOf(el);
              out.emu[nm] = { tg: O.desc(el), tgPath: O.path(el), ctl: O.desc(ec), ctlKind: O.kind(ec), sameTg: el === tg, sameCtl: ec === ctl };
            }
            return out;
          }, emuSrc.map(e => e.name));
          for (const nm of emuSrc.map(e => e.name)) Object.assign(res.emu[nm], pre[nm]);
          const rec = Object.assign({ id, page: g.page, vw: g.vw, vh: g.vh, scroll: job.scroll, sy: pre.sy }, t, { id, fx, fy, w }, res);
          if (rec.chrome.pd && (rec.chrome.pd.x !== fx || rec.chrome.pd.y !== fy || rec.chrome.pd.w !== w || rec.chrome.pd.h !== w)) rec.pdMismatch = true;
          if (rec.syAfter !== rec.sy) rec.scrollMoved = true;
          results.taps.push(rec);
          await quiet(p);
        }
        log(g.page, g.vw + 'x' + g.vh, job.scroll, 'sy', sy, 'taps so far', n);
      }
      await ctx.close();
    }
  } catch (e) {
    results.error = String(e && e.stack || e);
    console.error('ERR', e);
  } finally {
    if (b) await b.close().catch(() => {});
    try { srv.kill('SIGTERM'); } catch (e) {}
    fs.appendFileSync(PIDS, srv.pid + ' serve.py port ' + PORT + ' stopped (SIGTERM) by oracle.js\n');
  }
  results.meta.finished = new Date().toISOString();
  results.meta.seconds = Math.round((Date.now() - t0) / 1000);
  results.summary = summarize(results.taps, emuSrc.map(e => e.name));
  fs.writeFileSync(OUT, JSON.stringify(results, null, 1));
  log('wrote', OUT, results.taps.length, 'taps', JSON.stringify(results.summary.byEmu));
  process.exit(results.error ? 1 : 0);
})();

// ---------------------------------------------------------------- comparison
function summarize(taps, names) {
  const S = { taps: taps.length, chromeNoClick: taps.filter(t => !t.chrome.click).length, pdMismatch: taps.filter(t => t.pdMismatch).length, scrollMoved: taps.filter(t => t.scrollMoved).length, byEmu: {}, examples: {} };
  for (const nm of names) {
    const c = { agreeCtl: 0, agreeExact: 0, wrongCtl: 0, extra: 0, missed: 0, errors: 0 };
    const ex = { wrongCtl: [], extra: [], missed: [], exactOnly: [] };
    for (const t of taps) {
      const e = t.emu[nm]; if (!e) continue;
      if (e.err) c.errors++;
      const eh = e.ctl !== 'none', ch = t.chrome.ctl !== 'none';
      let k;
      if (e.sameCtl) { c.agreeCtl++; k = null; if (e.sameTg) c.agreeExact++; else if (ex.exactOnly.length < 15) ex.exactOnly.push(brief(t, nm)); }
      else if (eh && ch) k = 'wrongCtl'; else if (eh && !ch) k = 'extra'; else k = 'missed';
      if (k) { c[k]++; if (ex[k].length < 25) ex[k].push(brief(t, nm)); }
    }
    c.agreeCtlPct = Math.round(1e4 * c.agreeCtl / Math.max(1, taps.length)) / 100;
    c.agreeExactPct = Math.round(1e4 * c.agreeExact / Math.max(1, taps.length)) / 100;
    S.byEmu[nm] = c; S.examples[nm] = ex;
  }
  return S;
}
function brief(t, nm) {
  return { id: t.id, page: t.page, vp: t.vw + 'x' + t.vh, sy: t.sy, kind: t.rep || t.kind, x: t.x, y: t.y, r: t.r, chrome: t.chrome.ctl + ' <- ' + t.chrome.tg, emu: t.emu[nm].ctl + ' <- ' + t.emu[nm].tg };
}
