// node verify.js : every option, all 32 product pages, 16 widths.
//  - sideways scroll; every chip inside the picker, every name and icon inside its chip (or cell), no chip content
//    overflowing; chip height (the tap target) at least 44 px at every width; the links and aria-current unchanged
//  - every label's contrast against the first solid ground behind it (the table: option x page color x chip color),
//    the icon ink against the ground behind the icon, and the ring of the chosen chip against the page
//  - keyboard focus: Tab onto every chip of every color's page (1440 and 390): the ring's style, and its contrast
//    against the page's wash
// writes work/verify.json and prints a summary
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const ROOT = path.resolve(__dirname, '..');
const C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
const P = ['tropos', 'mantle', 'hemisphere', 'core'];
// (e80/merge) an option may be given as label=folder, the folder relative to this build or absolute: the merged build
// is '.', and e78/b-chips' option 3 can be checked the same way from here, nothing written there
const DIR = {};
const OPTS = (process.argv[2] ? process.argv[2].split(',') : ['opt-1-own', 'opt-2-neutral', 'opt-3-swatches']).map(x => { const [k, d] = x.includes('=') ? x.split('=') : [x, x]; DIR[k] = path.resolve(ROOT, d); return k; });
const WIDTHS = [320, 360, 361, 375, 390, 414, 430, 520, 583, 584, 600, 768, 900, 901, 1024, 1100, 1119, 1120, 1180, 1181, 1200, 1250,
                1271, 1272, 1280, 1300, 1366, 1440, 1920];
const LOGO = { white: '#F6F5F2', black: '#1C1A18' };

const inPage = () => {
  const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const v = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return { r: v[0], g: v[1], b: v[2], a: v.length > 3 ? v[3] : 1 }; };
  const hex = h => ({ r: parseInt(h.slice(1, 3), 16), g: parseInt(h.slice(3, 5), 16), b: parseInt(h.slice(5, 7), 16), a: 1 });
  const lum = c => { const f = x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }; return .2126 * f(c.r) + .7152 * f(c.g) + .0722 * f(c.b); };
  const cr = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const solid = e => { const c = parse(getComputedStyle(e).backgroundColor); return c && c.a > 0.9 ? c : null; };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) { const c = solid(e); if (c) return c; } return { r: 18, g: 17, b: 20, a: 1 }; };
  const toHex = c => '#' + [c.r, c.g, c.b].map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();
  return { parse, hex, cr, bgOf, toHex };
};

(async () => {
  const b = await chromium.launch();
  const out = { layout: [], contrast: {}, icon: {}, ring: {}, focus: [], problems: [] };
  for (const o of OPTS) {
    out.contrast[o] = {}; out.icon[o] = {}; out.ring[o] = {};
    for (const w of WIDTHS) {
      const ctx = await b.newContext({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
      for (const prod of P) for (const c of C) {
        const p = await ctx.newPage();
        await p.route(/\.(webp|jpg|png)$/, r => r.abort());
        await p.goto('file://' + path.join(DIR[o], `${prod}-${c}.html`), { waitUntil: 'load' });
        await p.evaluate(() => document.fonts.ready);
        const r = await p.evaluate(([prod, c, LOGO, src]) => {
          const H = eval('(' + src + ')')();
          const pk = document.querySelector('.picker'), pr = pk.getBoundingClientRect();
          const chips = [...pk.querySelectorAll('.chips a')];
          const probs = [];
          const rows = chips.map(a => {
            const ar = a.getBoundingClientRect();
            const nm = a.querySelector('.nm') || a, nr = nm.getBoundingClientRect();
            const ic = a.querySelector('.ic'), icr = ic.getBoundingClientRect();
            const cc = a.dataset.c;
            if (ar.left < pr.left - .5 || ar.right > pr.right + .5) probs.push(`${cc} chip outside the picker`);
            if (nr.left < ar.left - .5 || nr.right > ar.right + .5 || nr.top < ar.top - .5 || nr.bottom > ar.bottom + .5) probs.push(`${cc} name outside its chip`);
            if (icr.left < ar.left - .5 || icr.right > ar.right + .5 || icr.top < ar.top - .5 || icr.bottom > ar.bottom + .5) probs.push(`${cc} icon outside its chip`);
            if (a.scrollWidth > a.clientWidth + 1 || a.scrollHeight > a.clientHeight + 1) probs.push(`${cc} chip content overflows (${a.scrollWidth}x${a.scrollHeight} in ${a.clientWidth}x${a.clientHeight})`);
            if (nm !== a && nm.scrollWidth > nm.clientWidth + 1) probs.push(`${cc} name clipped`);
            if (ar.height < 44) probs.push(`${cc} chip ${ar.height.toFixed(1)} px tall`);
            const st = getComputedStyle(nm);
            const fg = H.parse(st.color), bg = H.bgOf(nm);
            // the icon: its ink from its file, against the ground right behind it
            const ink = /-(white|black)\.svg/.exec(ic.getAttribute('src'))[1];
            const ibg = H.bgOf(ic.parentElement);
            // the check (::after) on the chosen chip: its box from its computed style, rotated 45 degrees, and how far it
            // stays from the name and the icon (a negative distance is an overlap)
            let check = null;
            const ca = getComputedStyle(a, '::after');
            if (a.getAttribute('aria-current') && ca.content !== 'none' && ca.content !== 'normal') {
              const cs = getComputedStyle(a), bw = k => parseFloat(cs['border' + k + 'Width']);
              const cw = parseFloat(ca.width), ch = parseFloat(ca.height);
              let cx, cy;
              if (ca.position === 'absolute') { cx = ar.right - bw('Right') - parseFloat(ca.right) - cw / 2; cy = ar.top + bw('Top') + parseFloat(ca.top) + ch / 2; }
              else { cx = ar.right - bw('Right') - parseFloat(cs.paddingRight) - cw / 2; cy = ar.top + ar.height / 2; }
              cy -= 2;
              const half = (cw + ch) * Math.SQRT1_2 / 2, B = { l: cx - half, r: cx + half, t: cy - half, b: cy + half };
              const sep = R => Math.max(R.left - B.r, B.l - R.right, R.top - B.b, B.t - R.bottom);
              const inside = B.l >= ar.left + bw('Left') - .5 && B.r <= ar.right - bw('Right') + .5 && B.t >= ar.top + bw('Top') - .5 && B.b <= ar.bottom - bw('Bottom') + .5;
              const sq = a.querySelector('i').getBoundingClientRect();   // the icon's box: its colored square in 2
              check = { toName: +sep(nr).toFixed(1), toIcon: +sep(sq).toFixed(1), inside, pos: ca.position };
              if (check.toName < 3 || check.toIcon < 3 || !inside) probs.push(`${cc} check crowds: ${JSON.stringify(check)}`);
            }
            return { c: cc, href: a.getAttribute('href'), cur: a.getAttribute('aria-current'), h: +ar.height.toFixed(1), w: +ar.width.toFixed(1), check,
                     fg: H.toHex(fg), bg: H.toHex(bg), cr: +H.cr(fg, bg).toFixed(2), size: parseFloat(st.fontSize), weight: st.fontWeight,
                     icon: ink, iconBg: H.toHex(ibg), iconCr: +H.cr(H.hex(LOGO[ink]), ibg).toFixed(2), shadow: getComputedStyle(a).boxShadow,
                     ishadow: getComputedStyle(a.querySelector('i')).boxShadow };
          });
          const hrefs = rows.map(x => x.href).join(',');
          const want = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'].map(x => `${prod}-${x}.html`).join(',');
          if (hrefs !== want) probs.push('links changed: ' + hrefs);
          const curs = rows.filter(x => x.cur).map(x => x.c + '=' + x.cur);
          if (curs.join() !== `${c}=page`) probs.push('aria-current: ' + curs.join());
          const field = document.querySelector('.op-main');
          const page = H.bgOf(field);
          return { over: document.documentElement.scrollWidth - innerWidth, pickerW: +pr.width.toFixed(1), pickerH: +pr.height.toFixed(1),
                   rows, probs, page: H.toHex(page), pageInk: H.toHex(H.parse(getComputedStyle(field).color)) };
        }, [prod, c, LOGO, inPage.toString()]);
        if (r.over > 0) r.probs.push('sideways scroll ' + r.over);
        for (const q of r.probs) out.problems.push(`${o} ${prod}-${c} @${w}: ${q}`);
        const ck = r.rows.find(x => x.check);
        out.layout.push({ o, page: `${prod}-${c}`, w, pickerW: r.pickerW, pickerH: r.pickerH, minH: Math.min(...r.rows.map(x => x.h)), minW: Math.min(...r.rows.map(x => x.w)), check: ck ? ck.check : null });
        // the contrast table: the same on every product and width, or it is a problem
        for (const x of r.rows) {
          const k = `${c}|${x.c}`;
          const prev = out.contrast[o][k];
          if (prev && (prev.fg !== x.fg || prev.bg !== x.bg)) out.problems.push(`${o} ${prod}-${c} @${w}: ${x.c} label ${x.fg} on ${x.bg} differs from ${prev.fg} on ${prev.bg}`);
          out.contrast[o][k] = { fg: x.fg, bg: x.bg, cr: x.cr, size: x.size, weight: x.weight };
          out.icon[o][k] = { ink: x.icon, bg: x.iconBg, cr: x.iconCr };
          if (x.cur) out.ring[o][c] = { page: r.page, pageInk: r.pageInk, shadow: x.shadow, ishadow: x.ishadow };
        }
        await p.close();
      }
      await ctx.close();
    }
    // keyboard focus, by Tab, on every chip of each color's Hemisphere page, desktop and phone
    for (const [w, h] of [[1440, 900], [1280, 800], [1024, 768], [390, 844], [320, 700]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
      for (const fp of ['hemisphere', 'tropos']) for (const c of C) {
        const p = await ctx.newPage();
        await p.route(/\.(webp|jpg|png)$/, r => r.abort());
        await p.goto('file://' + path.join(DIR[o], `${fp}-${c}.html`), { waitUntil: 'load' });
        await p.evaluate(() => document.fonts.ready);
        // start from the element before the first chip, then Tab through the eight
        await p.evaluate(() => { const f = document.querySelector('.op-facts .cap'); f.tabIndex = -1; f.focus(); });
        for (let i = 0; i < 8; i++) {
          await p.keyboard.press('Tab');
          const f = await p.evaluate(src => {
            const H = eval('(' + src + ')')();
            const a = document.activeElement;
            if (!a || !a.closest('.chips')) return { notChip: a && a.outerHTML.slice(0, 60) };
            const st = getComputedStyle(a);
            const page = H.bgOf(document.querySelector('.op-main'));
            const oc = H.parse(st.outlineColor);
            return { c: a.dataset.c, cur: !!a.getAttribute('aria-current'), fv: a.matches(':focus-visible'), style: st.outlineStyle, width: st.outlineWidth,
                     offset: st.outlineOffset, color: H.toHex(oc), page: H.toHex(page), cr: +H.cr(oc, page).toFixed(2) };
          }, inPage.toString());
          if (f.notChip) { out.problems.push(`${o} ${fp}-${c} @${w}: Tab ${i + 1} landed on ${f.notChip}`); break; }
          if (!f.fv || f.style === 'none' || parseFloat(f.width) < 2 || f.cr < 3) out.problems.push(`${o} ${fp}-${c} @${w}: weak focus on ${f.c}: ${JSON.stringify(f)}`);
          out.focus.push({ o, page: `${fp}-${c}`, w, ...f });
        }
        await p.close();
      }
      await ctx.close();
    }
  }
  await b.close();
  fs.writeFileSync(path.join(__dirname, process.argv[2] ? `verify-${OPTS.join('+')}.json` : 'verify.json'), JSON.stringify(out, null, 1));
  for (const o of OPTS) {
    const cs = Object.values(out.contrast[o]).map(x => x.cr), is = Object.values(out.icon[o]).map(x => x.cr);
    const L = out.layout.filter(x => x.o === o);
    const fo = out.focus.filter(x => x.o === o);
    const ph = L.filter(x => x.w <= 900);
    console.log(o, `labels: ${cs.length}, lowest ${Math.min(...cs)}`, `| icons lowest ${Math.min(...is)}`,
      `| chip height lowest ${Math.min(...L.map(x => x.minH))} (phones ${Math.min(...ph.map(x => x.minH))})`,
      `| narrowest chip ${Math.min(...L.map(x => x.minW))}`,
      `| picker height at 1440 ${L.find(x => x.w === 1440).pickerH}, at 390 ${L.find(x => x.w === 390).pickerH}`,
      `| focus rings ${fo.length}, lowest ${Math.min(...fo.map(x => x.cr))}`,
      `| check to name/icon, closest ${Math.min(...L.filter(x => x.check).map(x => x.check.toName))}/${Math.min(...L.filter(x => x.check).map(x => x.check.toIcon))}`);
  }
  console.log('problems:', out.problems.length);
  for (const q of out.problems.slice(0, 40)) console.log('  ', q);
})();
