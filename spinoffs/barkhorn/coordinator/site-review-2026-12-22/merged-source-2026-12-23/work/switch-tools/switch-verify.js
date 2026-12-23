// The light switch on every Hemisphere page that has one, in both copies (file:// and http), at each viewport:
// - the button: shown once the script runs, 44 px tall, one width in both states, inside the picture and on the first
//   screen, clear of the footnote, the header, the text column, the lamp and its cord (the judge's boxes in the
//   1200x1500 render: cap and shade x 241-958, y 468-952; cord x 588-611, y 0-470), and nothing else under it
//   (elementsFromPoint over a grid of points in its box); no sideways scroll;
// - it works by click, by tap (phones), by Space and by Enter (Tab from "Make first contact" lands on it), and sets
//   aria-pressed; the picture on show is the only one read out (aria-hidden on the other);
// - the fade: transition events on the twin (opacity, its start to its end), the computed transition, and the knob;
// - the unlit picture is asked for only after the page's load event (its src set, and its resource timing on http);
// - no script errors. A second pass under reduced motion: no transition, the picture changes at once.
// node switch-verify.js <file root> <http base> <out.json>
const { chromium } = require('playwright');
const fs = require('fs');
const [root, base, out] = process.argv.slice(2);
const TINTS = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
let PAGES = [...TINTS.map(t => ['hemisphere-' + t, t]), ['hemisphere', 'ice']];
if (process.env.ONLY_PAGE) PAGES = PAGES.filter(([p]) => process.env.ONLY_PAGE.split(',').includes(p));
let VP = [[1440, 900], [1280, 800], [1280, 720], [1440, 560], [390, 844], [320, 640]];
if (process.env.ONLY_VP) VP = VP.filter(([w, h]) => process.env.ONLY_VP.split(',').includes(`${w}x${h}`));
const INIT = () => {
  window.__tw = []; window.__ev = [];
  const d = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  Object.defineProperty(HTMLImageElement.prototype, 'src', {
    configurable: true, get() { return d.get.call(this); },
    set(v) { if (/-unlit\.webp/.test(v)) window.__tw.push({ t: performance.now(), f: String(v).replace(/^.*\//, '') }); return d.set.call(this, v); } });
  addEventListener('load', e => { if (e.target === document) window.__loadAt = performance.now(); }, { capture: true });
  for (const k of ['transitionrun', 'transitionstart', 'transitionend', 'transitioncancel'])
    addEventListener(k, e => window.__ev.push({ k, t: performance.now(), el: (e.target.className || e.target.tagName) + (e.pseudoElement || ''), p: e.propertyName, et: e.elapsedTime }), { capture: true });
};
const STATE = () => {
  const fig = document.querySelector('.fig.sw'), btn = fig && fig.querySelector('.light');
  if (!btn) return { button: false };
  const first = fig.querySelector('img'), twin = fig.querySelector('img.sw-alt');
  const bb = btn.getBoundingClientRect();
  return { pressed: btn.getAttribute('aria-pressed'), alt: fig.classList.contains('alt'), w: bb.width, h: bb.height,
           firstHidden: first.getAttribute('aria-hidden'), twinHidden: twin && twin.getAttribute('aria-hidden'),
           twinOp: twin && getComputedStyle(twin).opacity, firstOp: getComputedStyle(first).opacity,
           shows: [...btn.querySelectorAll('.w-on, .w-off')].filter(s => getComputedStyle(s).display !== 'none').map(s => s.textContent).join('') };
};
const LAYOUT = () => {
  const fig = document.querySelector('.fig.sw'), btn = fig.querySelector('.light'), im = fig.querySelector('img');
  const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const B = box(btn), F = box(fig), I = box(im);
  const inter = (a, c) => Math.max(0, Math.min(a[2], c[2]) - Math.max(a[0], c[0])) * Math.max(0, Math.min(a[3], c[3]) - Math.max(a[1], c[1]));
  const gap = (a, c) => Math.max(c[0] - a[2], a[0] - c[2], c[1] - a[3], a[1] - c[3]);
  const q = im.getBoundingClientRect(), [px, py] = getComputedStyle(im).objectPosition.split(' ').map(v => parseFloat(v) / 100);
  const s = Math.max(q.width / 1200, q.height / 1500), ox = q.x + (q.width - 1200 * s) * px, oy = q.y + (q.height - 1500 * s) * py;
  const m = (a, c, d, e) => [ox + a * s, oy + c * s, ox + d * s, oy + e * s];
  const others = { fn: fig.querySelector('.fn'), header: document.querySelector('body > header.top'), text: document.querySelector('.op-main'),
                   crumbs: document.querySelector('.crumbs'), picker: document.querySelector('.picker'), ask: document.querySelector('.ask'), foot: document.querySelector('.op-foot') };
  const ov = {};
  for (const [k, e] of Object.entries(others)) if (e) ov[k] = { area: Math.round(inter(B, box(e))), gap: Math.round(gap(B, box(e))) };
  // whatever is painted under the button's box, at a grid of points: only the button, its own parts, the picture(s),
  // the figure and the figure's ancestors may be there
  const ok = new Set([btn, ...btn.querySelectorAll('*'), fig, ...fig.querySelectorAll('img')]);
  for (let a = fig.parentElement; a; a = a.parentElement) ok.add(a);
  const strangers = new Set();
  for (let i = 0; i <= 8; i++) for (let j = 0; j <= 4; j++) {
    const x = B[0] + 1 + (B[2] - B[0] - 2) * i / 8, y = B[1] + 1 + (B[3] - B[1] - 2) * j / 4;
    for (const e of document.elementsFromPoint(x, y)) if (!ok.has(e)) strangers.add(e.tagName.toLowerCase() + (e.className ? '.' + String(e.className).split(' ').join('.') : ''));
  }
  return { btn: B.map(Math.round), inFigure: B[0] >= F[0] - 0.5 && B[2] <= F[2] + 0.5 && B[1] >= F[1] - 0.5 && B[3] <= F[3] + 0.5,
           overPicture: B[0] >= I[0] - 0.5 && B[2] <= I[2] + 0.5 && B[1] >= I[1] - 0.5 && B[3] <= I[3] + 0.5,
           onFirstScreen: B[1] >= 0 && B[3] <= innerHeight && B[0] >= 0 && B[2] <= innerWidth,
           gapLamp: Math.round(gap(B, m(241, 468, 958, 952))), gapCord: Math.round(gap(B, m(588, 0, 611, 470))), others: ov,
           strangers: [...strangers], sideways: document.documentElement.scrollWidth - innerWidth };
};
(async () => {
  const browser = await chromium.launch();
  const res = [];
  const run = async (page, tint, proto, w, h, rm) => {
    const phone = w < 600;
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: phone, hasTouch: phone, reducedMotion: rm ? 'reduce' : 'no-preference' });
    await ctx.addInitScript(INIT);
    const p = await ctx.newPage();
    const errs = [], reqs = [];
    p.on('pageerror', e => errs.push(e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    p.on('requestfailed', r => errs.push('failed ' + r.url().replace(/^.*\//, '')));
    p.on('response', r => { if (/-unlit\.webp$/.test(r.url())) reqs.push({ f: r.url().replace(/^.*\//, ''), status: r.status(), type: r.headers()['content-type'] || null }); });
    const url = proto === 'file' ? `file://${root}/${page}.html` : `${base}/${page}.html`;
    await p.goto(url, { waitUntil: 'load' });
    await p.waitForTimeout(2000);                       // the twin is fetched once the page is idle (1.5 s at most)
    const r = { page, tint, proto, vp: `${w}x${h}`, rm: !!rm };
    r.start = await p.evaluate(STATE);
    if (r.start.button === false) { r.errs = errs; return r; }
    r.twin = await p.evaluate(() => { const t = document.querySelector('.fig.sw img.sw-alt'), f = document.querySelector('.fig.sw');
      return t ? { src: t.currentSrc.replace(/^.*\/((img|img-add)\/rc\/)/, '$1'), w: t.naturalWidth, h: t.naturalHeight, alt: t.alt, named: f.dataset.twin.replace(/^.*\//, '') } : null; });
    r.timing = await p.evaluate(() => {
      const nav = performance.getEntriesByType('navigation')[0];
      const res = performance.getEntriesByType('resource').filter(e => /-unlit\.webp/.test(e.name)).map(e => ({ start: e.startTime, end: e.responseEnd }));
      return { loadAt: window.__loadAt, loadEventEnd: nav && nav.loadEventEnd, srcSet: window.__tw, res };
    });
    r.timing.afterLoad = r.timing.srcSet.length > 0 && r.timing.srcSet.every(s => s.t >= r.timing.loadAt) && r.timing.res.every(e => e.start >= r.timing.loadAt);
    r.layout = await p.evaluate(LAYOUT);
    r.css = await p.evaluate(() => { const t = getComputedStyle(document.querySelector('.fig.sw img.sw-alt')), k = getComputedStyle(document.querySelector('.fig.sw .light-track'), '::after');
      return { fade: [t.transitionProperty, t.transitionDuration, t.transitionTimingFunction].join(' '), knob: [k.transitionProperty, k.transitionDuration].join(' ') }; });
    // presses: each one flips aria-pressed and the picture; the fade's own events, from its start to its end
    const steps = [];
    const press = async (how) => {
      await p.evaluate(() => { window.__ev = []; });
      if (how === 'click') await p.click('.fig.sw .light');
      else if (how === 'tap') await p.tap('.fig.sw .light');
      else await p.keyboard.press(how);
      if (rm) {   // under reduced motion: two frames after the press the picture has already changed
        await p.evaluate(() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(ok)))));
        const st = await p.evaluate(STATE);
        await p.waitForTimeout(400);
        const ev = await p.evaluate(() => window.__ev);
        steps.push({ how, ...st, events: ev.length });
        return;
      }
      await p.waitForTimeout(600);
      const st = await p.evaluate(STATE);
      const ev = await p.evaluate(() => window.__ev);
      const fade = ev.filter(e => /sw-alt/.test(e.el) && e.p === 'opacity');
      const s0 = fade.find(e => e.k === 'transitionstart'), s1 = fade.find(e => e.k === 'transitionend');
      const knob = ev.filter(e => /::after/.test(e.el) && e.k === 'transitionend').map(e => e.p + ' ' + e.et);
      steps.push({ how, ...st, fadeMs: s0 && s1 ? Math.round(s1.t - s0.t) : null, fadeElapsed: s1 ? s1.et : null, knob });
    };
    const hows = phone ? ['tap', 'tap', 'click', 'click'] : ['click', 'click'];
    for (const h of hows) await press(h);
    // keyboard: Tab from "Make first contact" lands on the switch; Space, then Enter
    await p.focus('.ask .btn');
    await p.keyboard.press('Tab');
    r.tabLands = await p.evaluate(() => document.activeElement && document.activeElement.classList.contains('light'));
    r.ring = await p.evaluate(() => { const c = getComputedStyle(document.activeElement); return [c.outlineStyle, c.outlineWidth, document.activeElement.matches(':focus-visible')]; });
    await press('Space'); await press('Enter');
    r.steps = steps;
    r.reqs = reqs; r.errs = errs;
    await ctx.close();
    return r;
  };
  const PROTOS = process.env.ONLY_PROTO ? [process.env.ONLY_PROTO] : ['file', 'http'];
  for (const proto of PROTOS)
    for (const [w, h] of VP)
      for (const [page, tint] of PAGES) {
        const r = await run(page, tint, proto, w, h, false);
        res.push(r); process.stdout.write('.');
      }
  for (const proto of PROTOS)
    for (const [w, h] of [[1440, 900], [390, 844]])
      for (const [page, tint] of PAGES) {
        const r = await run(page, tint, proto, w, h, true);
        res.push(r); process.stdout.write('r');
      }
  await browser.close();
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
  console.log('\nruns', res.length);
})().catch(e => { console.error(e); process.exit(1); });
