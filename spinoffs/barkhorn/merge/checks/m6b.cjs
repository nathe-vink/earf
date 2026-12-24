// the About paragraph: its columns, each column's last line, and its reading width
const { chromium } = require('playwright'); const out = process.argv[2];
(async () => { const b = await chromium.launch();
  for (const [w, h] of [[1920, 1080], [1440, 900], [1280, 800], [1100, 800], [1024, 768], [390, 844], [360, 740]]) { const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); await p.goto('http://127.0.0.1:8821/', { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    const r = await p.evaluate(() => { const t = document.querySelector('#about .about-text'); const words = []; const tw = document.createTreeWalker(t, NodeFilter.SHOW_TEXT); let n; const rg = document.createRange();
      while ((n = tw.nextNode())) { const re = /\S+/g; let m; while ((m = re.exec(n.data))) { rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length); const rr = rg.getClientRects()[0]; if (rr) words.push([m[0], Math.round(rr.left), Math.round(rr.top)]); } }
      const tr = t.getBoundingClientRect(), mid = tr.left + tr.width / 2; const cols = {};
      for (const [wd, x, y] of words) { const c = getComputedStyle(t).columnCount === '2' && x > mid ? 1 : 0; (cols[c] = cols[c] || []).push([wd, y]); }
      const res = Object.values(cols).map(ws => { const tops = [...new Set(ws.map(x => x[1]))]; const lines = tops.map(tp => ws.filter(x => x[1] === tp).map(x => x[0]).join(' ')); return { lines: lines.length, longest: Math.max(...lines.map(l => l.length)), last: lines[lines.length - 1] }; });
      const lab = document.querySelector('#about .sec-label').getBoundingClientRect();
      return { cols: res, textLeft: Math.round(tr.left), labelLeft: Math.round(lab.left), textRight: Math.round(tr.right), labelRight: Math.round(lab.right), sec: Math.round(document.querySelector('#about').getBoundingClientRect().height), over: document.documentElement.scrollWidth - innerWidth }; });
    console.log(w + 'x' + h, JSON.stringify(r));
    const el = await p.$('#about'); await el.scrollIntoViewIfNeeded(); await el.screenshot({ path: `${out}/m6-about-${w}.png` }); await p.close(); }
  await b.close(); })();
