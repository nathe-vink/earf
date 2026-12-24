// M8b: the fade only on a colour chip (the old page at the top first); everything else plain and the old page unmoved;
// back/forward scroll as M7c. Each old page records its scrollY at pagehide (after pageswap); each new page whether its transition ran.
const { chromium, devices } = require('playwright'); const fs = require('fs'); const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const NEW = process.env.SITE || 'http://127.0.0.1:8821', OLD = 'http://127.0.0.1:8824';
const INIT = freezeAt => `(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
  addEventListener('pagehide', () => { try { sessionStorage.setItem('leftAt', location.pathname + ' ' + Math.round(scrollY)); } catch (e) {} });
  window.__vt = 'no transition'; addEventListener('pagereveal', e => { const t = e.viewTransition; if (!t) return; window.__vt = 'pending';
    t.ready.then(() => { window.__vt = 'ran'; ${freezeAt === null ? '' : `document.getAnimations().filter(a => (a.effect && a.effect.pseudoElement || '').startsWith('::view-transition')).forEach(a => { a.pause(); a.currentTime = ${freezeAt}; }); window.__frozen = true;`} }, () => { window.__vt = 'skipped'; }); }); })();`;
const phone = { ...devices['iPhone 13'], viewport: { width: 390, height: 664 }, deviceScaleFactor: 1 }, desk = { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 };
(async () => { const b = await chromium.launch(); const R = [];
  const ctxOf = async (o, f = null) => { const c = await b.newContext(o); await c.addInitScript(INIT(f)); return c; };
  const st = p => p.waitForFunction(() => window.__vt !== 'pending', null, { timeout: 5000 }).then(() => p.evaluate(() => ({ at: location.pathname + location.hash, vt: window.__vt, scrollY: Math.round(scrollY), oldLeftAt: sessionStorage.getItem('leftAt') })));
  const go = async (p, how) => { await how(); await p.waitForLoadState('load'); await p.waitForTimeout(500); return st(p); };
  // 1. phone frames on Hemisphere, scrolled 165 px: the tap, the jump (0 ms), ~30 ms, 100 ms, the end
  for (const [t, name] of [[null, 'tap'], [0, 'jump-0ms'], [30, '30ms'], [100, '100ms'], [200, 'end-200ms']]) {
    const c = await ctxOf(phone, t); const p = await c.newPage(); await p.goto(`${NEW}/hemisphere/ember`, { waitUntil: 'load' }); await p.evaluate(() => scrollTo(0, 165)); await p.waitForTimeout(400);
    if (t === null) { await p.screenshot({ path: `${out}/m8b-phone-hemisphere-tap.png` }); R.push({ case: 'phone tap frame', scrollY: await p.evaluate(() => scrollY) }); await c.close(); continue; }
    await p.tap('.chips a[href="/hemisphere/ice"]'); await p.waitForFunction(() => window.__frozen || window.__vt === 'skipped', null, { timeout: 8000 }).catch(() => {});
    await p.waitForTimeout(120); await p.screenshot({ path: `${out}/m8b-phone-hemisphere-${name}.png` });
    if (t === 100) R.push(Object.assign({ case: 'phone chip tap, scrolled 165, hemisphere ember->ice' }, await p.evaluate(() => ({ vt: window.__vt, oldLeftAt: sessionStorage.getItem('leftAt') })))); await c.close(); }
  // desktop frames (as M8)
  for (const t of [0, 100, 200]) { const c = await ctxOf(desk, t); const p = await c.newPage(); await p.goto(`${NEW}/tropos/ember`, { waitUntil: 'load' }); await p.waitForTimeout(300);
    await p.click('.chips a[href="/tropos/fog"]'); await p.waitForFunction(() => window.__frozen || window.__vt === 'skipped', null, { timeout: 8000 }).catch(() => {}); await p.waitForTimeout(120);
    await p.screenshot({ path: `${out}/m8b-desk-tropos-${t}ms.png` }); if (t === 100) R.push(Object.assign({ case: 'desk chip click tropos ember->fog' }, await p.evaluate(() => ({ vt: window.__vt })))); await c.close(); }
  // 2. every other case: plain, the old page unmoved (scrolled 165 first where it has room)
  for (const [tag, o] of [['phone', phone], ['desk', desk]]) {
    const c = await ctxOf(o); const p = await c.newPage(); const rec = async (name, how, pre) => { if (pre) await pre(); const before = await p.evaluate(() => location.pathname + ' ' + Math.round(scrollY)); const r = await go(p, how); R.push(Object.assign({ case: `${name} ${tag}`, oldBefore: before }, r)); };
    const sc = () => p.evaluate(() => scrollTo(0, 165));
    await p.goto(`${NEW}/tropos/ember`, { waitUntil: 'load' });
    await rec('keyboard Enter on a chip', async () => { await p.focus('.chips a[href="/tropos/dust"]'); await p.keyboard.press('Enter'); }, sc);
    await rec('back (left at 165? see oldBefore)', () => p.goBack());
    await rec('forward', () => p.goForward(), sc);
    await rec('chip from 165 again, dust->acid', () => p.click('.chips a[href="/tropos/acid"]'), sc);
    await rec('back to dust (left at 165 by the chip)', () => p.goBack());
    await rec('the current color', () => p.click('.chips a[aria-current]'), sc);
    await rec('reload', () => p.reload(), sc);
    await rec('between pieces (family row)', () => p.click('.kin a[href^="/mantle/"]'), sc);
    await rec('back between pieces', () => p.goBack());
    await rec('the logo to home', () => p.click('body > header.top a.brand'), sc);
    await rec('home to a piece', () => p.click('a[href="/tropos/ember"]'));
    await rec('the footer to a piece of the same kind in another color? (footer Mantle)', () => p.click('footer a[href^="/mantle/"]'), sc);
    await rec('to contact', () => p.goto(`${NEW}/contact`));
    await rec('contact to a piece', () => p.goto(`${NEW}/hemisphere/ember`));
    await rec('404 to a piece', async () => { await p.goto(`${NEW}/nope`); await p.click('.strip a[href="/tropos/fog"]'); });
    await rec('an /s/ page', () => p.goto(`${NEW}/s/core-ice`));
    await rec('hash link', () => p.evaluate(() => { location.hash = '#contact'; }));
    await rec('the eight-colors tile to another color of this piece (not a chip)', async () => { await p.goto(`${NEW}/tropos/ember`, { waitUntil: 'load' }); await p.click('.strip a[href="/tropos/haze"]'); });
    await c.close();
    const c3 = await ctxOf(Object.assign({}, o, { reducedMotion: 'reduce' })); const p3 = await c3.newPage(); await p3.goto(`${NEW}/core/ember`, { waitUntil: 'load' }); await p3.evaluate(() => scrollTo(0, 165));
    const before = await p3.evaluate(() => location.pathname + ' ' + Math.round(scrollY)); R.push(Object.assign({ case: `reduced motion: chip from 165 ${tag}`, oldBefore: before }, await go(p3, () => p3.click('.chips a[href="/core/fog"]')))); await c3.close(); }
  // 3. back after a page left at 165 by a chip: M7c (8824) against M8b
  for (const [tag, o] of [['phone', phone], ['desk', desk]]) for (const [site, B] of [['M7c', OLD], ['M8b', NEW]]) {
    const c = await ctxOf(o); const p = await c.newPage(); await p.goto(`${B}/hemisphere/ember`, { waitUntil: 'load' }); await p.evaluate(() => scrollTo(0, 165)); await p.waitForTimeout(200);
    await p.click('.chips a[href="/hemisphere/ice"]'); await p.waitForLoadState('load'); await p.waitForTimeout(500); await p.goBack(); await p.waitForLoadState('load'); await p.waitForTimeout(700);
    R.push({ case: `back to a page left at 165 by its chip, ${site} ${tag}`, at: await p.evaluate(() => location.pathname), scrollY: await p.evaluate(() => Math.round(scrollY)), vt: await p.evaluate(() => window.__vt) }); await c.close(); }
  fs.writeFileSync(`${out}/vt2.json`, JSON.stringify(R, null, 1)); for (const r of R) console.log(JSON.stringify(r)); await b.close(); })();
