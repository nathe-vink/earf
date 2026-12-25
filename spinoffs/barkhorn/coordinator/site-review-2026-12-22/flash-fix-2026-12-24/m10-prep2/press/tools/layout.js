// layout probe: positions of the press targets at scroll 300 (and 0), desktop 1280x720, on M9 (9001) and M7C (9002)
const { chromium } = require('playwright');
const { launchOpts } = require('/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e93/gate/m8c-critic/tools/real.js');
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(launchOpts({}));
  const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage();
  for (const port of [9001, 9002]) for (const [pc, cols] of [['hemisphere', ['haze', 'fog']], ['core', ['ice', 'fog']]]) for (const c of cols) for (const sy of [300, 0]) {
    await p.goto(`http://127.0.0.1:${port}/${pc}/${c}`, { waitUntil: 'load' }); await p.evaluate(y => scrollTo(0, y), sy); await sleep(300);
    const r = await p.evaluate(() => {
      const bb = el => { if (!el) return null; const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; };
      const at = (x, y) => { const e = document.elementFromPoint(x, y); if (!e) return null; const a = e.closest('a[href],button,summary'); return e.tagName + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '') + (a ? ' in ' + a.tagName + (a.getAttribute('href') ? '[' + a.getAttribute('href') + ']' : '') + (a.className ? '.' + a.className : '') : ''); };
      const o = { sy: scrollY, H: document.documentElement.scrollHeight };
      for (const c of ['smoke', 'fog', 'ice', 'haze']) { const a = document.querySelector(`nav.chips a[data-c="${c}"]`); o['chip_' + c] = bb(a); }
      const s = document.querySelector('details.all summary'); o.summary = bb(s); o.detailsOpen = s ? s.parentNode.open : null;
      const l = document.querySelector('button.light'); o.light = bb(l); o.lightPressed = l ? l.getAttribute('aria-pressed') : null;
      // what is at each target's centre
      for (const k of ['chip_smoke', 'summary', 'light']) if (o[k]) { const [x, y, w, h] = o[k]; o['at_' + k] = at(x + w / 2, y + h / 2); }
      return o;
    });
    console.log(port, pc, c, JSON.stringify(r));
  }
  await b.close();
})();
