// Every built page at the widths that matter (phone 320, 360 and 390; 960 to 1440 around the header's switch to the
// Menu button at 1180): each visible text element against the first solid background behind it, the header's links
// against the edge of the wash they sit on, and sideways scroll.
// node probe-contrast.js  -> any text under 4.5:1, any header link within 24 px of (or past) its wash, any sideways scroll
const { chromium } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
const PAGES = ['home', ...['tropos', 'mantle', 'hemisphere', 'core'].flatMap(p => C.map(c => `${p}-${c}`))];
const WIDTHS = [320, 360, 390, 901, 960, 1024, 1100, 1180, 1181, 1280, 1440, 1920];
(async () => {
  const b = await chromium.launch();
  let fails = 0, tight = 0, sideways = 0, lowest = { c: 99 };
  const ctxs = {};
  for (const w of WIDTHS) ctxs[w] = await b.newContext({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
  for (const name of PAGES) {
    for (const w of WIDTHS) {
      const p = await ctxs[w].newPage();
      await p.route(/\.(webp|jpg|png)$/, r => r.abort());
      await p.goto('file://' + path.join(ROOT, name + '.html'), { waitUntil: 'load' });
      await p.evaluate(() => document.fonts.ready);
      await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
      const res = await p.evaluate(() => {
        const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const v = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; };
        const lum = c => { const f = x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }; return .2126 * f(c.r) + .7152 * f(c.g) + .0722 * f(c.b); };
        const cr = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
        // the first solid ground behind an element: its ancestors' backgrounds, or, for the header (laid over the first
        // screen's wash, not inside it), whatever is under it on the page
        const solid = e => { const c = parse(getComputedStyle(e).backgroundColor); return c && c.a > 0.9 ? c : null; };
        const bgOf = el => {
          const head = el.closest('header.top');
          if (head && !solid(head)) {
            const r = el.getBoundingClientRect();
            for (const e of document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2)) {
              if (head.contains(e)) continue;
              const c = solid(e); if (c) return c;
            }
          }
          for (let e = el; e; e = e.parentElement) { const c = solid(e); if (c) return c; }
          return { r: 18, g: 17, b: 20, a: 1 };
        };
        const out = [];
        for (const el of document.querySelectorAll('body *')) {
          if (!['P', 'A', 'SPAN', 'B', 'H1', 'H2', 'H3', 'LI', 'DT', 'DD', 'SUMMARY', 'FIGCAPTION', 'BLOCKQUOTE', 'SMALL', 'EM'].includes(el.tagName)) continue;
          if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
          const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
          const st = getComputedStyle(el); if (st.visibility === 'hidden' || st.display === 'none') continue;
          if (el.closest('.skip, .menu nav')) continue;
          out.push({ t: el.textContent.trim().slice(0, 40), c: +cr(parse(st.color), bgOf(el)).toFixed(2), size: parseFloat(st.fontSize) });
        }
        // the header's links: each must end at least 24 px inside the wash it sits on
        const field = document.querySelector('.cover-field, .op-field');
        const head = document.querySelector('header.top');
        const edge = Math.min(field ? field.getBoundingClientRect().right : innerWidth, head ? head.getBoundingClientRect().right : innerWidth);
        const links = [...document.querySelectorAll('header.top .nav.main a, header.top .menu summary, header.top .brand')].filter(a => a.offsetParent);
        const near = links.map(a => [a.textContent.trim() || 'brand', Math.round(edge - a.getBoundingClientRect().right)]).filter(([, g]) => g < 24 && field && getComputedStyle(field).display !== 'contents');
        return { out, near, over: document.documentElement.scrollWidth - innerWidth };
      });
      const low = res.out.filter(r => r.c < 4.5);
      fails += low.length;
      for (const r of res.out) if (r.c < lowest.c) lowest = { ...r, page: name, w };
      if (low.length) console.log(name, w, 'UNDER 4.5:', JSON.stringify(low.slice(0, 4)));
      if (res.near.length) { tight++; console.log(name, w, 'HEADER NEAR THE WASH EDGE:', JSON.stringify(res.near)); }
      if (res.over > 0) { sideways++; console.log(name, w, 'SIDEWAYS', res.over); }
      await p.close();
    }
  }
  console.log(`pages ${PAGES.length} x widths ${WIDTHS.length}: text under 4.5:1: ${fails}; headers near the wash edge: ${tight}; sideways scroll: ${sideways}`);
  console.log('lowest pair:', JSON.stringify(lowest));
  await b.close();
})();
