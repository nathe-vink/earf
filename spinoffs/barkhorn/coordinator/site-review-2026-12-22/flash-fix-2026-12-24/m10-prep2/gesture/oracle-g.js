// oracle-g.js (gesture-path oracle): Chromium's OWN touch adjustment at rest on EARF product pages that have NO pointer
// or touch listener (the gesture path), against JavaScript ports. A copy of m10-oracle's oracle.js (e95/oracle) with a
// gesture mode: the recorder installs NO pointerdown listener (only window click and mousedown capture listeners, which
// do not switch Chromium to the pointerdown path: calib-g.json A/B), and each page load is checked with CDP
// DOMDebugger.getEventListeners (window, document subtree, every element) before and after its taps.
// usage: node oracle-g.js --tree <site dir> --port <p> --emu <file>[,<file>...] --out <json> [--sample sample-g.json]
//        [--repro <results.json>] [--taps <results.json>] [--only t1,t2] [--quick] [--mode prevent|observe]
//        [--rec gesture|pointer] [--label <name>] [--pages /core/ice@390x664,/tropos/ember]
//   --pages  only these page groups (page@viewport or page). Each tap record has ms: { pre, tap, res, quiet } timings.
//   --emu    each file defines adjG(x, y, w, h, opts) (emu-g.js) or adj(x, y, w, h) (emu.js); called with what a
//            pointerdown would report: x, y = float32 of the CDP point, w = 2 radiusX, h = 2 radiusY.
//   --repro  add the repro taps (kind 'repro': heroTap, aboveLight, gapTap) of an earlier results file, replayed exactly.
//   --taps   replay exactly the taps of an earlier results file (all, or --only ids); no new taps.
//   --rec pointer  adds the old recorder's window pointerdown listener (Chromium then takes the pointerdown path).
// Per tap: the page loaded directly (about:blank first), load, fonts, LIGHT's twin picture, in-view pictures, 500 ms,
// a stable layout; scroll (put back before every tap); run the ports; CDP touchStart (radiusX, radiusY, force 1), 30 ms,
// touchEnd; record the click's composedPath()[0], its closest control or 'none', clientX/Y and offsetX/Y; the click and
// mousedown are cancelled at window capture (prevent mode), so a page's taps run in one load.
const fs = require('fs'), path = require('path');
const L = require('./lib-g.js');
const A = process.argv.slice(2), arg = (k, d) => { const i = A.indexOf('--' + k); return i < 0 ? d : (A[i + 1] && !A[i + 1].startsWith('--') ? A[i + 1] : true); };
const TREE = arg('tree'), PORT = Number(arg('port')), OUT = arg('out'), QUICK = !!arg('quick', false), MODE = arg('mode', 'prevent');
const REC = arg('rec', 'gesture'), LABEL = arg('label', path.basename(String(OUT || ''), '.json'));
const EMUS = String(arg('emu', '')).split(',').filter(Boolean);
const SAMPLE = JSON.parse(fs.readFileSync(arg('sample', path.join(__dirname, 'sample-g.json')), 'utf8'));
const REPLAY = arg('taps', null), ONLY = arg('only', null), REPRO = arg('repro', null);
if (!TREE || !PORT || !OUT || !EMUS.length) { console.error('usage: node oracle-g.js --tree <site dir> --port <p> --emu <file>[,<file>] --out <json> [--repro f] [--taps f] [--only ids] [--quick]'); process.exit(2); }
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
    const q = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
    return { sy: scrollY, chips: q('nav.chips'), order: q('.ask a.btn'), light: q('button.light:not([hidden])'), smoke: q('nav.chips a[data-c="smoke"]'), fog: q('nav.chips a[data-c="fog"]') };
  };
  window.__O = { CTL, ctlOf, path, desc, kind, gen, geom, vis };
}
// The recorder. gesture: window click + mousedown capture listeners only. pointer: also the old window pointerdown one.
function recorder([mode, rec]) {
  const W = window;
  if (W.__orc) return;
  W.__orc = { mode, rec, pd: null, ck: null, n: 0 };
  const Q = 'a[href],button,summary,label,input,select,textarea,[tabindex]';
  if (rec === 'pointer') addEventListener('pointerdown', e => { W.__orc.pd = { x: e.clientX, y: e.clientY, w: e.width, h: e.height, type: e.pointerType, tg: e.composedPath()[0] }; }, true);
  addEventListener('mousedown', e => { if (W.__orc.mode === 'prevent') e.preventDefault(); }, true);
  addEventListener('click', e => {
    const t = e.composedPath()[0];
    W.__orc.ck = { x: e.clientX, y: e.clientY, ox: e.offsetX, oy: e.offsetY, tg: t, ctl: t && t.closest ? t.closest(Q) : null, tr: e.isTrusted, detail: e.detail };
    W.__orc.n++;
    if (W.__orc.mode === 'prevent') { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
}

async function settle(p) {
  await p.evaluate(async () => {
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    if (document.readyState !== 'complete') await new Promise(r => addEventListener('load', r, { once: true }));
    await document.fonts.ready;
    if (document.querySelector('.fig.sw[data-twin]')) for (let i = 0; i < 40 && !document.querySelector('.fig.sw img.sw-alt'); i++) await sleep(100);
    for (let i = 0; i < 60; i++) {
      // (rendered pictures only: a lazy picture that is not rendered, e.g. img/rc/core-row.webp, never loads and would hold
      // every settle for 6 s)
      const pend = [...document.images].filter(im => { const r = im.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > -innerHeight && r.top < 2 * innerHeight && !im.complete; });
      if (!pend.length) break; await sleep(100);
    }
    await sleep(500);
    for (let i = 0; i < 20; i++) {
      const sig = () => { const c = document.querySelector('nav.chips'); return [document.documentElement.scrollHeight, c ? c.getBoundingClientRect().top : 0, scrollY].join(','); };
      const a = sig(); await sleep(150); if (sig() === a) break;
    }
  });
}
async function quiet(p) {
  await p.evaluate(async () => {
    const sleep = ms => new Promise(r => setTimeout(r, ms));
    for (let i = 0; i < 60; i++) {
      const run = document.getAnimations().filter(a => a.playState === 'running' && a.effect && isFinite(a.effect.getComputedTiming().endTime));
      if (!run.length) return; await sleep(25);
    }
  });
}
const shapeOf = r => Array.isArray(r) ? { rx: r[0], ry: r[1], key: r[0] + '/' + r[1] } : { rx: r, ry: r, key: String(r) };

// ---------------------------------------------------------------- plan
function plan() {
  const groups = new Map();
  const grp = (page, vw, vh) => { const k = page + '|' + vw + 'x' + vh; if (!groups.has(k)) groups.set(k, { page, vw, vh, fixed: [], gen: false }); return groups.get(k); };
  const fixedOf = t => ({ id: t.id, page: t.page, vw: t.vw, vh: t.vh, sy: t.sy, scroll: t.scroll, kind: t.kind, x: t.x, y: t.y, r: t.r, rx: t.rx == null ? t.r : t.rx, ry: t.ry == null ? t.r : t.ry, near: t.near, edge: t.edge, d: t.d, rep: t.rep });
  if (REPLAY) {
    const R = JSON.parse(fs.readFileSync(REPLAY, 'utf8'));
    let taps = R.taps.map(fixedOf);
    if (ONLY) { const s = new Set(String(ONLY).split(',')); taps = taps.filter(t => s.has(t.id)); }
    taps.forEach(t => grp(t.page, t.vw, t.vh).fixed.push(t));
    return [...groups.values()];
  }
  const S = QUICK ? Object.assign({}, SAMPLE, SAMPLE.quick) : SAMPLE;
  for (const [vw, vh] of S.viewports) for (const pc of S.pieces) for (const co of S.colours) grp('/' + pc + '/' + co, vw, vh).gen = true;
  if (REPRO && !QUICK) {
    const R = JSON.parse(fs.readFileSync(REPRO, 'utf8'));
    R.taps.filter(t => t.kind === 'repro').forEach(t => { const f = fixedOf(t); f.id = 'R' + t.id; grp(t.page, t.vw, t.vh).fixed.push(f); });
  }
  let out = [...groups.values()];
  if (arg('pages', null)) { const ps = String(arg('pages')).split(','); out = out.filter(g => ps.includes(g.page + '@' + g.vw + 'x' + g.vh) || ps.includes(g.page)); }
  out.forEach(g => { if (g.gen) Object.assign(g, { scrolls: S.scrolls, radii: S.radii, nU: S.uniform, nE: S.edge, edgeMax: S.edgeMax }); });
  return out;
}

// ---------------------------------------------------------------- main
(async () => {
  const t0 = Date.now();
  const srv = L.startServer(TREE, PORT);
  let b = null;
  const results = { meta: { tool: 'gesture-path oracle oracle-g.js', tree: TREE, port: PORT, emus: EMUS, mode: MODE, rec: REC, quick: QUICK, replay: REPLAY, repro: REPRO, sample: SAMPLE, started: new Date().toISOString(), proofs: [] }, taps: [] };
  const emuSrc = EMUS.map(f => ({ name: path.basename(f, '.js'), src: fs.readFileSync(f, 'utf8') }));
  let n = 0;
  try {
    await L.waitHttp(BASE);
    b = await L.launchPhone('oracle-g.js ' + LABEL);
    results.meta.browser = b.version();
    const groups = plan();
    for (const g of groups) {
      const { ctx, p, s } = await L.phoneCtx(b, g.vw, g.vh);
      await p.goto('about:blank');
      await p.goto(BASE + g.page, { waitUntil: 'load' });
      await settle(p);
      // the page's own listeners at rest, before ours
      const proof0 = await L.listenerProof(s);
      await p.evaluate(helpers);
      await p.evaluate(recorder, [MODE, REC]);
      for (const e of emuSrc) await p.evaluate(`window.__emus = window.__emus || {}; window.__emus[${JSON.stringify(e.name)}] = (function(){\n${e.src}\n;return typeof adjG === 'function' ? adjG : adj;})();`);
      const maxY = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight);
      const jobs = [];
      if (g.gen) for (const sc of g.scrolls) {
        let sy = 0;
        if (sc === 'chips') sy = await p.evaluate(() => { const c = document.querySelector('nav.chips'); return c ? Math.round(c.getBoundingClientRect().top + scrollY) : 0; });
        else if (sc === 'mid') sy = Math.round(1.5 * g.vh); else if (sc === 'deep') sy = 3 * g.vh;
        sy = Math.max(0, Math.min(sy, maxY));
        jobs.push({ sy, scroll: sc, gen: true });
      }
      if (g.fixed.length) {
        const bySy = new Map(); g.fixed.forEach(t => { if (!bySy.has(t.sy)) bySy.set(t.sy, []); bySy.get(t.sy).push(t); });
        for (const [sy, ts] of bySy) jobs.push({ sy, scroll: ts[0].scroll, taps: ts });
      }
      let pageTaps = 0;
      for (const job of jobs) {
        await p.evaluate(sy => scrollTo(0, sy), job.sy);
        await settle(p);
        const sy = await p.evaluate(() => scrollY);
        const geo = await p.evaluate(() => window.__O.geom());
        let taps = job.taps || [];
        if (job.gen) for (const r of g.radii) {
          const sh = shapeOf(r);
          const key = [SAMPLE.seed, g.page, g.vw + 'x' + g.vh, job.scroll, sh.key].join('|');
          const ts = await p.evaluate(a => window.__O.gen(...a), [key, g.nU, g.nE, g.edgeMax]);
          ts.forEach(t => taps.push(Object.assign(t, { r: sh.key, rx: sh.rx, ry: sh.ry })));
        }
        for (const t of taps) {
          n++; pageTaps++;
          const id = t.id || ('t' + n);
          const fx = Math.fround(t.x), fy = Math.fround(t.y), w = Math.fround(2 * t.rx), h = Math.fround(2 * t.ry);
          const tmA = Date.now();
          const pre = await p.evaluate(([sy, x, y, w, h, names]) => {
            if (scrollY !== sy) scrollTo(0, sy);
            window.__pre = {}; const o = { sy: scrollY };
            for (const nm of names) {
              const q = performance.now(); let el = null, err = null;
              try { el = window.__emus[nm](x, y, w, h); } catch (e) { err = String(e && e.stack || e).slice(0, 300); }
              window.__pre[nm] = el; o[nm] = { ms: Math.round((performance.now() - q) * 10) / 10, err };
            }
            window.__orc.pd = null; window.__orc.ck = null;
            return o;
          }, [job.sy, fx, fy, w, h, emuSrc.map(e => e.name)]);
          const tm0 = Date.now();
          await L.tap(s, fx, fy, t.rx, t.ry);
          let ck = false;
          for (let i = 0; i < 60 && !ck; i++) { await L.sleep(i < 10 ? 5 : 10); ck = await p.evaluate(() => !!window.__orc.ck); }
          const tmP = Date.now();
          const res = await p.evaluate(names => {
            const O = window.__O, o = window.__orc, ck = o.ck, pd = o.pd;
            const ctl = ck ? ck.ctl : null, tg = ck ? ck.tg : null;
            const out = {
              chrome: { click: !!ck, tg: O.desc(tg), tgPath: O.path(tg), ctl: O.desc(ctl), ctlKind: O.kind(ctl), ctlPath: ctl ? O.path(ctl) : null, cx: ck ? ck.x : null, cy: ck ? ck.y : null, ox: ck ? ck.ox : null, oy: ck ? ck.oy : null, detail: ck ? ck.detail : null,
                pd: pd ? { x: pd.x, y: pd.y, w: pd.w, h: pd.h, type: pd.type, tg: O.desc(pd.tg) } : null },
              syAfter: scrollY, emu: {}
            };
            for (const nm of names) {
              const el = window.__pre[nm], ec = O.ctlOf(el);
              out.emu[nm] = { tg: O.desc(el), tgPath: O.path(el), ctl: O.desc(ec), ctlKind: O.kind(ec), sameTg: el === tg, sameCtl: ec === ctl };
            }
            return out;
          }, emuSrc.map(e => e.name));
          for (const nm of emuSrc.map(e => e.name)) Object.assign(res.emu[nm], pre[nm]);
          const rec = Object.assign({ id, page: g.page, vw: g.vw, vh: g.vh, scroll: job.scroll, sy: pre.sy }, t, { id, fx, fy, w, h, geo: job.gen ? undefined : geo }, res);
          if (rec.syAfter !== rec.sy) rec.scrollMoved = true;
          const tm1 = Date.now();
          await quiet(p);
          rec.ms = { pre: tm0 - tmA, tap: tmP - tm0, res: tm1 - tmP, quiet: Date.now() - tm1 };
          results.taps.push(rec);
        }
        log(LABEL, g.page, g.vw + 'x' + g.vh, job.scroll, 'sy', sy, 'taps so far', n);
      }
      // the page's listeners after its taps (our recorder's window click/mousedown listeners are expected)
      const proof1 = await L.listenerProof(s);
      const pr = { page: g.page, vp: g.vw + 'x' + g.vh, taps: pageTaps, before: { types: proof0.types, pointerOrTouch: proof0.pointerOrTouch, elements: proof0.elements }, after: { types: proof1.types, pointerOrTouch: proof1.pointerOrTouch, elements: proof1.elements } };
      results.meta.proofs.push(pr);
      if (proof0.pointerOrTouch.length || (REC === 'gesture' && proof1.pointerOrTouch.length)) log('WARNING pointer/touch listeners on', g.page, JSON.stringify(proof0.pointerOrTouch), JSON.stringify(proof1.pointerOrTouch));
      await ctx.close();
    }
  } catch (e) {
    results.error = String(e && e.stack || e);
    console.error('ERR', e);
  } finally {
    if (b) await b.close().catch(() => {});
    L.stopServer(srv, PORT);
  }
  results.meta.finished = new Date().toISOString();
  results.meta.seconds = Math.round((Date.now() - t0) / 1000);
  results.summary = summarize(results.taps, emuSrc.map(e => e.name));
  results.summary.proofs = { loads: results.meta.proofs.length, pointerOrTouchBefore: results.meta.proofs.reduce((a, q) => a + q.before.pointerOrTouch.length, 0), pointerOrTouchAfter: results.meta.proofs.reduce((a, q) => a + q.after.pointerOrTouch.length, 0) };
  fs.writeFileSync(OUT, JSON.stringify(results, null, 1));
  log('wrote', OUT, results.taps.length, 'taps', results.meta.seconds, 's', JSON.stringify(results.summary.byEmu), JSON.stringify(results.summary.proofs));
  process.exit(results.error ? 1 : 0);
})();

// ---------------------------------------------------------------- comparison
function summarize(taps, names) {
  const S = { taps: taps.length, chromeNoClick: taps.filter(t => !t.chrome.click).length, scrollMoved: taps.filter(t => t.scrollMoved).length, byEmu: {}, examples: {} };
  for (const nm of names) {
    const c = { agreeCtl: 0, agreeExact: 0, wrongCtl: 0, extra: 0, missed: 0, errors: 0 };
    const ex = { wrongCtl: [], extra: [], missed: [], exactOnly: [] };
    for (const t of taps) {
      const e = t.emu[nm]; if (!e) continue;
      if (e.err) c.errors++;
      const eh = e.ctl !== 'none', ch = t.chrome.ctl !== 'none';
      let k;
      if (e.sameCtl) { c.agreeCtl++; k = null; if (e.sameTg) c.agreeExact++; else if (ex.exactOnly.length < 25) ex.exactOnly.push(brief(t, nm)); }
      else if (eh && ch) k = 'wrongCtl'; else if (eh && !ch) k = 'extra'; else k = 'missed';
      if (k) { c[k]++; if (ex[k].length < 40) ex[k].push(brief(t, nm)); }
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
