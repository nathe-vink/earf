const { TREES, sleep, mkctx, launch } = require('./lib9');
(async () => { const b = await launch();
  const { ctx, p } = await mkctx(b, 'phone844'); await p.goto(TREES.NEW + '/core/fog', { waitUntil: 'load' }); await p.evaluate(() => scrollTo(0, 165)); await sleep(200);
  const g = await p.evaluate(() => { const out = []; for (const e of document.querySelectorAll('a[href],button,summary')) { const r = e.getBoundingClientRect(); if (r.width && r.height && r.bottom > 500 && r.top < 760) out.push([e.nodeName + '.' + (e.className || '') + ' ' + (e.getAttribute('href') || '') + ' ' + (e.getAttribute('data-c') || ''), Math.round(r.left), Math.round(r.top * 10) / 10, Math.round(r.right), Math.round(r.bottom * 10) / 10]); } return out; });
  for (const x of g) console.log(JSON.stringify(x));
  await ctx.close(); await b.close(); })();
