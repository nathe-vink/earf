const { chromium } = require('playwright'); const out = process.argv[2];
(async () => { const b = await chromium.launch();
  for (const [w, h] of [[1440, 900], [1024, 768], [390, 844], [360, 740]]) { const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); await p.goto('http://127.0.0.1:8821/', { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    const r = await p.evaluate(() => { const lastLine = el => { const words = []; const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n; const rg = document.createRange();
          while ((n = tw.nextNode())) { const re = /\S+/g; let m; while ((m = re.exec(n.data))) { rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length); const rr = rg.getClientRects()[0]; if (rr) words.push([m[0], Math.round(rr.top)]); } }
          const tops = [...new Set(words.map(x => x[1]))]; const last = words.filter(x => x[1] === tops[tops.length - 1]).map(x => x[0]); return { lines: tops.length, last: last.join(' ') }; };
        const q = document.querySelector('#about .sec-label'), t = document.querySelector('#about .about-text'), s = document.querySelector('#about');
        const rb = e => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top + scrollY), Math.round(b.right), Math.round(b.bottom + scrollY)]; };
        const A = rb(q), B = rb(t); const overlap = !(A[2] <= B[0] || B[2] <= A[0] || A[3] <= B[1] || B[3] <= A[1]);
        return { quote: lastLine(q), text: lastLine(t), quoteBox: A, textBox: B, section: rb(s), overlap, over: document.documentElement.scrollWidth - innerWidth }; });
    console.log(w + 'x' + h, JSON.stringify(r));
    const el = await p.$('#about'); await el.scrollIntoViewIfNeeded(); await el.screenshot({ path: `${out}/m6-about-${w}.png` }); await p.close(); }
  await b.close(); })();
