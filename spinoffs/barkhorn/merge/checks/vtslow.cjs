// the flash fix under the fade: the new page's first picture held back 2.5 s; frames of the fade at 0/100/200 ms; the picture box must
// show the blur, never the flat wash
const { chromium, devices } = require('playwright'); const out = process.argv[2]; const B = 'http://127.0.0.1:8821';
(async () => { const b = await chromium.launch(); const res = [];
  for (const [tag, o] of [['desk', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }], ['phone', { ...devices['iPhone 13'], deviceScaleFactor: 1 }]])
  for (const [pr, from, to, wash] of [['tropos', 'ember', 'fog', '#BFCDD6'], ['mantle', 'smoke', 'dust', '#DF6C1F'], ['hemisphere', 'ember', 'ice', '#1464B8'], ['core', 'dust', 'fog', '#BFCDD6']]) for (const t of [0, 100, 200]) {
    const c = await b.newContext(o); await c.addInitScript(`try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pagereveal', e => { const v = e.viewTransition; if (!v) return; v.ready.then(() => { document.getAnimations().filter(a => (a.effect && a.effect.pseudoElement || '').startsWith('::view-transition')).forEach(a => { a.pause(); a.currentTime = ${t}; }); window.__frozen = true; }, () => { window.__frozen = 'skipped'; }); });`);
    const p = await c.newPage(); await p.goto(`${B}/${pr}/${from}`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    const heroOf = async () => { const h = await (await fetch(`${B}/${pr}/${to}`)).text(); return /<figure class="fig[^"]*op-fig[^>]*><img src="([^"]+)"/.exec(h)[1]; };
    const hero = await heroOf(); await c.route(u => u.pathname === hero, async r => { await new Promise(z => setTimeout(z, 2500)); r.continue(); });
    await p.click(`.chips a[href="/${pr}/${to}"]`); await p.waitForFunction(() => window.__frozen, null, { timeout: 8000 }).catch(() => {});
    const box = await p.evaluate(() => { const i = document.querySelector('.op-fig > img:first-child'); const r = i.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, done: i.complete && i.naturalWidth > 0 }; });
    const f = `${out}/slow-${pr}-${tag}-${t}ms.png`; await p.screenshot({ path: f });
    res.push({ pr, tag, t, frozen: await p.evaluate(() => window.__frozen), pictureLoaded: box.done, box: [box.x, box.y, box.w, box.h].map(Math.round), wash, f }); await c.close(); }
  console.log(JSON.stringify(res)); await b.close(); })();
