// alt text over its painted background, line boxes from CDP content quads of the text in the img's UA shadow tree.
// a = as is, b = text colour transparent (a text-shadow halo still paints in b, so it counts as background)
const { chromium } = require('playwright'); const fs = require('fs'); const out = process.argv[2]; const port = process.argv[3] || 8821; fs.mkdirSync(out, { recursive: true });
const P = ['tropos', 'mantle', 'hemisphere', 'core'], C = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
const W = (process.env.WIDTHS || '360,390,768,1024,1440,2560').split(',').map(Number);
const ONLY = process.env.ONLY ? new RegExp(process.env.ONLY) : null;
function texts(n, acc) { if (n.nodeType === 3 && n.nodeValue.trim()) acc.push(n.nodeId); for (const k of (n.children || [])) texts(k, acc); for (const k of (n.shadowRoots || [])) texts(k, acc); return acc; }
function findImg(n, pred) { if (pred(n)) return n; for (const k of [...(n.children || []), ...(n.shadowRoots || [])]) { const r = findImg(k, pred); if (r) return r; } return null; }
(async () => { const b = await chromium.launch(); const rows = [];
  for (const w of W) { const h = w <= 400 ? 844 : 900; const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    await ctx.route(/\/img\/.*\.(webp|jpg|png)(\?|$)/, r => r.abort());
    const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
    for (const pr of P) for (const c of C) { const tag = `${pr}-${c}-${w}`; if (ONLY && !ONLY.test(tag)) continue;
      await p.goto(`http://127.0.0.1:${port}/${pr}/${c}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
      if (process.env.EXTRA) await p.addStyleTag({ content: process.env.EXTRA });
      const ink = await p.evaluate(() => { const i = document.querySelector('.op-fig > img:first-child'); i.setAttribute('data-q', '1'); i.scrollIntoView({ block: 'start' }); return getComputedStyle(i).color; });
      await p.waitForTimeout(80);
      const { root } = await cdp.send('DOM.getDocument', { depth: -1, pierce: true });
      const img = findImg(root, n => n.nodeName === 'IMG' && (n.attributes || []).includes('data-q'));
      const ids = texts({ shadowRoots: img.shadowRoots || [] }, []); const quads = [];
      for (const id of ids) { const r = await cdp.send('DOM.getContentQuads', { nodeId: id }); for (const q of r.quads) { const xs = [q[0], q[2], q[4], q[6]], ys = [q[1], q[3], q[5], q[7]]; quads.push([Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]); } }
      const vp = { width: w, height: h };
      await p.screenshot({ path: `${out}/${tag}-a.png`, clip: { x: 0, y: 0, ...vp } });
      const st = await p.addStyleTag({ content: '.op-fig > img:first-child { color: transparent !important; }' }); await p.waitForTimeout(50);
      await p.screenshot({ path: `${out}/${tag}-b.png`, clip: { x: 0, y: 0, ...vp } }); await st.evaluate(e => e.remove());
      const cover = await p.evaluate(() => [...document.querySelectorAll('.light')].filter(e => e.offsetParent || getComputedStyle(e).position === 'fixed').filter(e => getComputedStyle(e).visibility !== 'hidden').map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }));
      rows.push({ tag, ink, quads, cover }); }
    await ctx.close(); }
  fs.writeFileSync(`${out}/rows.json`, JSON.stringify(rows)); await b.close(); })();
