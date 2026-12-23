// node shoot.js [all|<page>...]
//   -> shots/<page>-<desk|phone>-<fold|full>.png for home, tropos, mantle, hemisphere, core (Dust), core-fog, core-smoke,
//      shots/logo-sheet.png (desktop, full), shots/tropos-<color>-desk-fold.png for all eight colors,
//      and, for a close look at the marks, shots/logo-sheet-2x.png (the same sheet at deviceScaleFactor 2).
// Every page is checked as it is shot: sideways scroll, broken images, and the header's links ending inside the wash.
const { chromium, devices } = require('playwright');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const SHOTS = path.join(ROOT, 'shots');
const COLORS = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
const MAIN = ['home', 'tropos', 'mantle', 'hemisphere', 'core', 'core-fog', 'core-smoke'];
const arg = process.argv.slice(2);

async function settle(p) {
  await p.evaluate(async () => {
    await document.fonts.ready;
    const h = () => document.documentElement.scrollHeight;
    for (let y = 0; y < h(); y += Math.round(innerHeight * 0.7)) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 90)); }
    window.scrollTo(0, h()); await new Promise(r => setTimeout(r, 200));
    await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 4000); })));
    window.scrollTo(0, 0); await new Promise(r => setTimeout(r, 250));
    // the header's turn runs once as the page opens: shoot the mark at rest
    for (let i = 0; i < 40 && document.querySelector('.brand.turning'); i++) await new Promise(r => setTimeout(r, 100));
  });
}
async function check(p, tag) {
  const r = await p.evaluate(() => {
    const field = document.querySelector('.cover-field, .op-field');
    const edge = field ? field.getBoundingClientRect().right : innerWidth;
    const links = [...document.querySelectorAll('header.top .nav.main a')].filter(a => a.offsetParent);
    const tight = links.map(a => [a.textContent, Math.round(edge - a.getBoundingClientRect().right)]).filter(([, gap]) => gap < 24);
    return {
      over: document.documentElement.scrollWidth - innerWidth,
      broken: [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src.split('/').pop()),
      h: document.documentElement.scrollHeight, tight,
    };
  });
  console.log(tag, 'height', r.h, r.over > 0 ? 'SIDEWAYS ' + r.over : 'no sideways scroll', r.broken.length ? 'BROKEN ' + r.broken.join(',') : '',
              r.tight.length ? 'HEADER LINK OFF THE WASH ' + JSON.stringify(r.tight) : '');
}
(async () => {
  const b = await chromium.launch();
  const desk = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  const phone = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 });
  const pages = arg.length && arg[0] !== 'all' ? arg.filter(a => a !== 'sheet') : MAIN;
  for (const name of pages) {
    for (const [ctx, tag] of [[desk, 'desk'], [phone, 'phone']]) {
      const p = await ctx.newPage();
      await p.goto('file://' + path.join(ROOT, name + '.html'), { waitUntil: 'load' });
      await settle(p);
      await check(p, `${name}-${tag}`);
      await p.screenshot({ path: path.join(SHOTS, `${name}-${tag}-fold.png`) });
      await p.screenshot({ path: path.join(SHOTS, `${name}-${tag}-full.png`), fullPage: true });
      await p.close();
    }
  }
  if (!arg.length || arg[0] === 'all' || arg.includes('sheet')) {
    const p = await desk.newPage();
    await p.goto('file://' + path.join(ROOT, 'logo-sheet.html'), { waitUntil: 'load' });
    await settle(p); await check(p, 'logo-sheet');
    await p.screenshot({ path: path.join(SHOTS, 'logo-sheet.png'), fullPage: true });
    for (const c of COLORS) {
      await p.goto('file://' + path.join(ROOT, `tropos-${c}.html`), { waitUntil: 'load' });
      await settle(p); await check(p, `tropos-${c}`);
      await p.screenshot({ path: path.join(SHOTS, `tropos-${c}-desk-fold.png`) });
    }
    await p.close();
    const desk2 = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
    const q = await desk2.newPage();
    await q.goto('file://' + path.join(ROOT, 'logo-sheet.html'), { waitUntil: 'load' });
    await settle(q);
    await q.screenshot({ path: path.join(SHOTS, 'logo-sheet-2x.png'), fullPage: true });
    await desk2.close();
  }
  await b.close();
})();
