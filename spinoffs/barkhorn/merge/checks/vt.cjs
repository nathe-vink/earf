// the fade between colors: where it runs and where it doesn't, frames at 0 / 100 / 200 ms, back/forward, reduced motion,
// rapid switching. Each new document records whether its view transition ran (its ready promise resolved) or was skipped.
const { chromium, devices } = require('playwright'); const fs = require('fs'); const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const B = 'http://127.0.0.1:8821';
const INIT = (freezeAt) => `(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
  window.__vt = 'no transition'; addEventListener('pagereveal', e => { const t = e.viewTransition; if (!t) return; window.__vt = 'pending';
    t.ready.then(() => { window.__vt = 'ran'; ${freezeAt === null ? '' : `document.getAnimations().filter(a => (a.effect && a.effect.pseudoElement || '').startsWith('::view-transition')).forEach(a => { a.pause(); a.currentTime = ${freezeAt}; }); window.__frozen = true;`} }, () => { window.__vt = 'skipped'; }); }); })();`;
(async () => { const b = await chromium.launch(); const R = [];
  const ctxOf = async (o, freezeAt = null, noBfcache = false) => { const c = await b.newContext(o); await c.addInitScript(INIT(freezeAt)); if (noBfcache) await c.addInitScript(() => addEventListener('unload', () => {})); return c; };
  const state = p => p.waitForFunction(() => window.__vt !== 'pending', null, { timeout: 5000 }).then(() => p.evaluate(() => ({ at: location.pathname + location.hash, vt: window.__vt, nav: (performance.getEntriesByType('navigation')[0] || {}).type })));
  const nav = async (p, how) => { const old = await p.evaluate(() => location.href).catch(() => ''); await how(); await p.waitForFunction(o => location.href !== o || window.__vt !== undefined, old).catch(() => {}); await p.waitForLoadState('load'); await p.waitForTimeout(400); return state(p); };
  const sizes = [['desk', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }], ['phone', { ...devices['iPhone 13'], deviceScaleFactor: 1 }]];
  // 1. frames on each piece, desktop and phone
  for (const [tag, o] of sizes) for (const [pr, from, to] of [['tropos', 'ember', 'fog'], ['mantle', 'dust', 'smoke'], ['hemisphere', 'ice', 'acid'], ['core', 'poison', 'haze']]) {
    for (const t of [0, 100, 200]) { const c = await ctxOf(o, t); const p = await c.newPage(); await p.goto(`${B}/${pr}/${from}`, { waitUntil: 'load' }); await p.waitForTimeout(300);
      await p.click(`.chips a[href="/${pr}/${to}"]`); await p.waitForFunction(() => window.__frozen || window.__vt === 'skipped' || window.__vt === 'no transition', null, { timeout: 8000 }).catch(() => {});
      const v = await p.evaluate(() => window.__vt); await p.waitForTimeout(150); await p.screenshot({ path: `${out}/m8-${pr}-${tag}-${t}ms.png` }); if (t === 100) R.push({ case: `${pr} ${from}->${to} ${tag} (click)`, vt: v }); await c.close(); } }
  // 2. where it must and must not run (desktop and phone, live timing)
  for (const [tag, o] of sizes) {
    const c = await ctxOf(o); const p = await c.newPage(); const rec = async (name, how) => R.push(Object.assign({ case: `${name} ${tag}` }, await nav(p, how)));
    await p.goto(`${B}/tropos/ember`, { waitUntil: 'load' });
    await rec('keyboard: Enter on a chip, tropos ember->dust', async () => { await p.focus('.chips a[href="/tropos/dust"]'); await p.keyboard.press('Enter'); });
    if (tag === 'phone') await rec('tap a chip, tropos dust->acid', () => p.tap('.chips a[href="/tropos/acid"]'));
    else await rec('click a chip, tropos dust->acid', () => p.click('.chips a[href="/tropos/acid"]'));
    await rec('back (color->color)', () => p.goBack());
    await rec('forward (color->color)', () => p.goForward());
    await rec('the current color clicked', () => p.click('.chips a[aria-current]'));
    await rec('reload', () => p.reload());
    await rec('between pieces: the family row to Mantle', () => p.click('.kin a[href^="/mantle/"]'));
    await rec('back between pieces', () => p.goBack());
    await rec('to the home by the logo', () => p.click('body > header.top a.brand'));
    await rec('home to a piece (Meet Tropos)', () => p.click('a[href="/tropos/ember"]'));
    await rec('to contact', () => p.goto(`${B}/contact`));
    await rec('contact to a piece', () => p.goto(`${B}/hemisphere/ember`));
    await rec('404 to a piece', async () => { await p.goto(`${B}/no-such`); await p.click('.strip a[href="/tropos/fog"]'); });
    await rec('a /s/ page to its piece', () => p.goto(`${B}/s/core-ice`));
    await rec('hash link (#contact)', () => p.click('a[href="#contact"] >> nth=0').catch(() => p.evaluate(() => { location.hash = '#contact'; })));
    await c.close();
    // back/forward with the back/forward cache off
    const c2 = await ctxOf(o, null, true); const p2 = await c2.newPage(); const rec2 = async (name, how) => R.push(Object.assign({ case: `${name} ${tag} (no bfcache)` }, await nav(p2, how)));
    await p2.goto(`${B}/core/ember`, { waitUntil: 'load' }); await rec2('click a chip, core ember->fog', () => p2.click('.chips a[href="/core/fog"]'));
    await rec2('back (color->color)', () => p2.goBack()); await rec2('forward (color->color)', () => p2.goForward());
    await rec2('between pieces', () => p2.click('.kin a[href^="/tropos/"]')); await rec2('back between pieces', () => p2.goBack());
    await c2.close();
    // reduced motion
    const c3 = await ctxOf(Object.assign({}, o, { reducedMotion: 'reduce' })); const p3 = await c3.newPage(); await p3.goto(`${B}/mantle/ember`, { waitUntil: 'load' });
    R.push(Object.assign({ case: `reduced motion: click a chip, mantle ember->ice ${tag}` }, await nav(p3, () => p3.click('.chips a[href="/mantle/ice"]'))));
    R.push(Object.assign({ case: `reduced motion: back ${tag}` }, await nav(p3, () => p3.goBack()))); await c3.close();
    // rapid switching: a second chip during the fade
    const c4 = await ctxOf(o); const p4 = await c4.newPage(); await p4.goto(`${B}/hemisphere/ember`, { waitUntil: 'load' });
    await p4.click('.chips a[href="/hemisphere/dust"]'); await p4.waitForFunction(() => location.pathname === '/hemisphere/dust').catch(() => {}); await p4.waitForTimeout(60);
    await p4.click('.chips a[href="/hemisphere/ice"]', { timeout: 3000 }).catch(() => {}); await p4.waitForLoadState('load'); await p4.waitForTimeout(1200);
    const left = await p4.evaluate(() => ({ at: location.pathname, vtAnims: document.getAnimations().filter(a => (a.effect && a.effect.pseudoElement || '').startsWith('::view-transition')).length }));
    await p4.screenshot({ path: `${out}/rapid-${tag}.png` }); const fresh = await (await c4.newPage()); await fresh.goto(`${B}${left.at}`, { waitUntil: 'load' }); await fresh.waitForTimeout(1200); await fresh.screenshot({ path: `${out}/rapid-${tag}-fresh.png` });
    R.push({ case: `rapid: ember->dust, then ice during the fade ${tag}`, ...left }); await c4.close(); }
  fs.writeFileSync(`${out}/vt.json`, JSON.stringify(R, null, 1)); for (const r of R) console.log(JSON.stringify(r)); await b.close(); })();
