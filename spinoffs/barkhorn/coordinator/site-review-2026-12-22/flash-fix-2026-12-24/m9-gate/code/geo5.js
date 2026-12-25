// controls that pick() can choose (non-zero rect) but that are not hit-testable at their own centre (hidden or covered)
const { TREES, sleep, mkctx, launch } = require('./lib9');
(async () => { const b = await launch();
  for (const [dev, sy] of [['phone844', 0], ['phone844', 165], ['phone', 0], ['desk', 0]]) {
    const { ctx, p } = await mkctx(b, dev); await p.goto(TREES.NEW + '/core/fog', { waitUntil: 'load' }); await p.evaluate(y => scrollTo(0, y), sy); await sleep(300);
    const g = await p.evaluate(() => { const Q = "a[href],button,summary,label,input,select,textarea,[tabindex]:not([tabindex='-1'])"; const out = [];
      for (const e of document.querySelectorAll(Q)) { const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue; if (r.bottom < 0 || r.top > innerHeight) continue;
        const h = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
        if (h && (h === e || e.contains(h))) continue;
        out.push([(e.closest('details.menu') ? 'MENU ' : '') + e.nodeName + ' ' + (e.getAttribute('href') || '') + ' "' + (e.textContent || '').trim().slice(0, 20) + '"', Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom), 'hit=' + (h ? h.nodeName : null)]); }
      return { open: document.querySelector('details.menu') ? document.querySelector('details.menu').open : null, out }; });
    console.log(dev, 'scroll', sy, 'menuOpen', g.open, 'hidden-or-covered controls in view:', g.out.length); for (const x of g.out) console.log('   ', JSON.stringify(x));
    await ctx.close(); }
  await b.close(); })();
