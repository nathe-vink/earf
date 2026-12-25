// M10 F1: re-run ta() (TA=file, else the page's own) on the taps of oracle files, same pages, sizes and scrolls, no
// touch: compares with the recorded Chromium result. node m10-replay.cjs oracle-*.jsonl
const { chromium } = require('playwright'); const fs = require('fs');
const TA = process.env.TA ? fs.readFileSync(process.env.TA, 'utf8') : null, port = process.env.PORT || 8821, V = JSON.parse(process.env.V || '{}');
const rows = process.argv.slice(2).flatMap(f => fs.readFileSync(f, 'utf8').trim().split('\n').map(l => JSON.parse(l))).filter(r => r.oracle !== 'noclick');
(async () => { const b = await chromium.launch({ channel: 'chromium', args: ['--force-device-scale-factor=' + (process.env.DSF || 2)] }); const groups = {};
  for (const r of rows) (groups[[r.vp, r.piece, r.col, r.sy].join('|')] = groups[[r.vp, r.piece, r.col, r.sy].join('|')] || []).push(r);
  const C = {}, bad = []; let n = 0, maxms = 0; const ctxs = {};
  for (const [k, g] of Object.entries(groups)) { const [vp, piece, col, sy] = k.split('|'); const [w, h] = vp.split('x').map(Number);
    if (!ctxs[vp]) { const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +(process.env.DSF || 2), hasTouch: true }); await c.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); ctxs[vp] = await c.newPage(); }
    const p = ctxs[vp]; await p.goto(`http://127.0.0.1:${port}/${piece}/${col}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.evaluate(y => scrollTo({ top: +y, behavior: 'instant' }), sy); await p.waitForTimeout(200);
    const res = await p.evaluate(([src, taps, V]) => { let ta; if (src) ta = new Function(src + ';return ta')(); else { const h = [...document.scripts].map(s => s.textContent).find(t => t.includes('function ta(')); const a = h.indexOf('function ta('); let dp = 0, i = h.indexOf('{', a); for (; i < h.length; i++) { if (h[i] === '{') dp++; else if (h[i] === '}' && !--dp) break; } ta = new Function(h.slice(a, i + 1) + ';return ta')(); }
      ta.D = 1; ta.X = 'details.menu'; const Q = 'a[href],button,summary,label,input,select,textarea,[tabindex]';
      const D = el => { if (!el) return 'none'; const a = el.closest ? el.closest(Q) : null; return a ? a.tagName + (a.getAttribute('href') ? '[' + a.getAttribute('href') + ']' : '') + (a.className ? '.' + String(a.className).split(' ')[0] : '') + (a.dataset && a.dataset.c ? ':' + a.dataset.c : '') : 'none'; };
      return taps.map(([x, y, r]) => { const t0 = performance.now(); const o = ta(x, y, 2 * r, 2 * r, V); return [o === 0 ? "none" : o ? D(o[0]) : D(document.elementFromPoint(x, y)), performance.now() - t0, o === 0]; }); }, [TA, g.map(r => [r.x, r.y, r.rad]), V]);
    g.forEach((r, i) => { const e = res[i][0], o = r.oracle; maxms = Math.max(maxms, res[i][1]); n++;
      const kk = e === o ? 'agree' : (e !== 'none' && o !== 'none' ? 'different control' : e !== 'none' ? 'control where Chromium has none' : 'none where Chromium has a control');
      C[kk] = (C[kk] || 0) + 1; if (res[i][2]) C.ambiguous = (C.ambiguous || 0) + 1; if (kk !== 'agree') bad.push([kk, r.vp, r.piece, r.col, r.mode, 'sy', r.sy, 'rad', r.rad, r.kind, r.x, r.y, '| raw', r.raw.slice(0, 26), '| chromium', o.slice(0, 32), '| ta', e.slice(0, 32)].join(' ')); }); }
  console.log('taps', n, JSON.stringify(C), 'max ms', maxms.toFixed(1)); for (const x of bad) console.log('  ', x); await b.close(); })();
