// The merged site.js and site.css with a real pair in SWITCH (the throwaway copy scratch/switch-test/real-three/, made by
// work/tools/switch_test.py: Ember and Ice, their unlit twins in that copy's img-add/rc/), in a browser: the button
// shows once the script runs, says which state the picture is in, and swaps the picture for its twin and back; the twin
// is the new file (from img-add/rc/ on file://, from site/img/rc/ over http), fully loaded; no script errors; the opening
// and the header's turn still run beside it (the http home). A page with no pair has no button.
// node switch-browser.js <file:// root of the copy> <http base of its site/> <out.json>
const { chromium } = require('playwright');
const fs = require('fs');
const [root, base, out] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const res = [];
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    for (const [proto, url] of [['file', `file://${root}/hemisphere-ember.html`], ['http', `${base}/hemisphere-ember.html`], ['http', `${base}/hemisphere-ice.html`],
                                 ['http', `${base}/hemisphere-dust.html`]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
      const p = await ctx.newPage();
      const errs = [], twinResp = [];
      p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
      p.on('response', r => { if (/-unlit\.webp$/.test(r.url())) twinResp.push({ status: r.status(), type: r.headers()['content-type'] || null }); });
      await p.goto(url, { waitUntil: 'load' });
      await p.waitForTimeout(2000);                          // the twin is fetched when the page is idle (1.5 s at most)
      const st = () => p.evaluate(() => {
        const btn = document.querySelector('.fig.sw .light'), fig = btn && btn.closest('.fig');
        if (!btn) return { button: false, lights: document.querySelectorAll('.light').length };
        const imgs = [...fig.querySelectorAll('img')], twin = fig.querySelector('img.sw-alt');
        const bb = btn.getBoundingClientRect(), fb = fig.getBoundingClientRect();
        return { button: !btn.hidden && bb.width > 0, label: btn.textContent, pressed: btn.getAttribute('aria-pressed'), alt: fig.classList.contains('alt'),
                 twin: twin ? { src: twin.currentSrc.replace(/^.*\/(img(-add)?\/rc\/)/, '$1'), w: twin.naturalWidth, op: getComputedStyle(twin).opacity, hidden: twin.getAttribute('aria-hidden') } : null,
                 first: { op: getComputedStyle(imgs[0]).opacity, hidden: imgs[0].getAttribute('aria-hidden') },
                 buttonInFigure: bb.left >= fb.left && bb.right <= fb.right + 0.5 && bb.top >= fb.top - 0.5 };
      });
      const r = { w, proto, page: url.replace(/^.*\//, ''), before: await st() };
      if (r.before.button) {
        await p.click('.fig.sw .light'); await p.waitForTimeout(600); r.pressed = await st();
        await p.click('.fig.sw .light'); await p.waitForTimeout(600); r.again = await st();
      }
      if (proto === 'http' && r.page === 'hemisphere-ember.html') {
        r.twinBytes = await p.evaluate(async () => { const t = document.querySelector('.fig.sw').dataset.twin; const x = await fetch(t); return { status: x.status, bytes: (await x.arrayBuffer()).byteLength }; });
      }
      r.twinResponses = twinResp; r.errors = errs;
      res.push(r);
      console.log(JSON.stringify(r));
      await ctx.close();
    }
  }
  // the opening and the turn beside the switch's script: the home over http, a first visit
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto(base + '/', { waitUntil: 'load' });
  const opened = await p.evaluate(() => document.documentElement.classList.contains('intro') || !!document.querySelector('.flyer'));
  await p.waitForTimeout(4500);
  const after = await p.evaluate(() => ({ cls: document.documentElement.className, brand: document.querySelector('body > header.top .brand').className, flyer: !!document.querySelector('.flyer') }));
  res.push({ home: { opened, after, errs } }); console.log(JSON.stringify({ home: { opened, after, errs } }));
  await ctx.close();
  await b.close();
  fs.writeFileSync(out, JSON.stringify(res, null, 1));
})().catch(e => { console.error(e); process.exit(1); });
