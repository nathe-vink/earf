// the home's Core card: its picture box, the caption, and the lamp's box as drawn (object-fit cover from the render's lamp bbox)
const { chromium } = require('playwright'); const LB = { x0: 340, x1: 856, y0: 472, y1: 1140, W: 1200, H: 1500 };
(async () => { const b = await chromium.launch(); const rows = [];
  for (const [w, h] of [[901, 800], [1024, 768], [1100, 800], [1180, 800], [1181, 800], [1200, 800], [1280, 800], [1366, 768], [1440, 900], [1536, 864], [1600, 900], [1680, 1050], [1920, 1080], [2560, 1440]]) {
    const p = await b.newPage({ viewport: { width: w, height: h } }); await p.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    await p.goto('http://127.0.0.1:8821/' + (process.argv[2] || ''), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
    const r = await p.evaluate(LB => { const f = document.querySelector('.p4 > .fig'), im = f.querySelector('img'), cap = f.querySelector('.fn');
      const fb = f.getBoundingClientRect(), ib = im.getBoundingClientRect(), cb = cap.getBoundingClientRect(); const cs = getComputedStyle(im);
      const s = Math.max(ib.width / LB.W, ib.height / LB.H); const [px, py] = cs.objectPosition.split(' ').map(v => parseFloat(v) / 100);
      const ox = ib.left + (ib.width - LB.W * s) * px, oy = ib.top + (ib.height - LB.H * s) * py;
      const L = { l: ox + LB.x0 * s, r: ox + LB.x1 * s, t: oy + LB.y0 * s, b: oy + LB.y1 * s };
      return { box: [Math.round(fb.width), Math.round(fb.height)], img: [Math.round(ib.left - fb.left), Math.round(ib.width)], aspect: +(fb.width / fb.height).toFixed(3),
        lampTopRoom: Math.round(L.t - fb.top), lampBottomRoom: Math.round(fb.bottom - L.b), overCaption: Math.round(Math.min(L.r, cb.right) > Math.max(L.l, cb.left) ? L.b - cb.top : -999), capH: Math.round(cb.height), capW: Math.round(cb.width) }; }, LB);
    rows.push([w + 'x' + h, r]); console.log(w + 'x' + h, JSON.stringify(r)); await p.close(); }
  await b.close(); })();
