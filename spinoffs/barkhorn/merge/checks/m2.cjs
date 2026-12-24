// batch M2 checks and the m2 screenshots
const { chromium, devices } = require('playwright'); const fs = require('fs'); const base = 'http://127.0.0.1:8821'; const out = process.argv[2]; fs.mkdirSync(out, { recursive: true });
const seen = async ctx => ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
const settle = p => p.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach(i => { i.loading = 'eager'; });
  await Promise.race([Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))), new Promise(r => setTimeout(r, 8000))]); await document.fonts.ready; });
(async () => { const b = await chromium.launch(); const R = {};
  // 2. contact rows
  { const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 }); await seen(ctx); const p = await ctx.newPage(); await p.goto(base + '/contact'); await settle(p);
    R.contact_rows = await p.evaluate(() => [...document.querySelectorAll('.tell li > a')].map(a => { const r = a.getBoundingClientRect(), l = a.parentElement.getBoundingClientRect(); return [a.textContent, Math.round(r.width), Math.round(r.height), Math.round(l.width), Math.round(l.height)]; }));
    await p.evaluate(() => document.querySelector('.tell li > a').closest('.write-side').scrollIntoView({ block: 'center' })); await p.waitForTimeout(300);
    await p.screenshot({ path: `${out}/m2-contact-390-rows.png` });
    // 3. the menu: tap Contact, then scroll to the top
    await p.goto(base + '/tropos/ember'); await settle(p); await p.tap('details.menu summary'); await p.waitForTimeout(200);
    const openBefore = await p.evaluate(() => document.querySelector('details.menu').open);
    await p.tap('details.menu nav a[href="#contact"]'); await p.waitForTimeout(500);
    const openAfter = await p.evaluate(() => document.querySelector('details.menu').open);
    await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(300); await p.screenshot({ path: `${out}/m2-menu-after-contact-390.png` });
    await p.tap('details.menu summary'); await p.waitForTimeout(150); const reopened = await p.evaluate(() => document.querySelector('details.menu').open);
    await p.keyboard.press('Escape'); await p.waitForTimeout(150);
    const esc = await p.evaluate(() => ({ open: document.querySelector('details.menu').open, focus: document.activeElement.tagName }));
    R.menu = { openBefore, openAfterContact: openAfter, hashAfter: await p.evaluate(() => location.hash), reopened, afterEscape: esc }; await ctx.close(); }
  // 6. the footer from 360 to 429
  { R.footer = []; for (let w = 360; w <= 432; w++) { const ctx = await b.newContext({ viewport: { width: w, height: 800 }, deviceScaleFactor: 1 }); await seen(ctx); const p = await ctx.newPage(); await p.goto(base + '/contact');
      const r = await p.evaluate(() => { const tops = [...document.querySelectorAll('.foot .nav a')].map(a => Math.round(a.getBoundingClientRect().top)); const sp = document.querySelector('.foot-small span:last-child');
        const rects = [...sp.getClientRects()]; return { navRows: new Set(tops).size, lineRows: rects.length > 1 ? rects.length : Math.round(sp.getBoundingClientRect().height / 19.5) }; });
      R.footer.push([w, r.navRows, r.lineRows]);
      if ([360, 375, 414].includes(w)) { await p.evaluate(() => scrollTo(0, document.body.scrollHeight)); await p.waitForTimeout(300); await p.screenshot({ path: `${out}/m2-footer-${w}.png` }); }
      await ctx.close(); } }
  // 4. /#top
  { const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage(); await p.goto(base + '/#top', { waitUntil: 'domcontentloaded' });
    R.top = await p.evaluate(() => ({ opening: document.documentElement.classList.contains('intro'), at: location.pathname + location.hash })); await ctx.close();
    const c2 = await b.newContext({ viewport: { width: 1440, height: 900 } }); const p2 = await c2.newPage(); await p2.goto(base + '/', { waitUntil: 'domcontentloaded' });
    R.plain = await p2.evaluate(() => document.documentElement.classList.contains('intro')); await c2.close(); }
  // 9. focus ring on a strip tile
  { const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }); await seen(ctx); const p = await ctx.newPage(); await p.goto(base + '/no-such-page'); await settle(p);
    await p.focus('.strip li:nth-child(2) a'); await p.keyboard.press('Shift+Tab'); await p.keyboard.press('Tab'); await p.waitForTimeout(200);
    const el = await p.$('.strip li:nth-child(2) a'); await el.scrollIntoViewIfNeeded(); const bb = await el.boundingBox();
    await p.screenshot({ path: `${out}/m2-404-focus.png`, clip: { x: bb.x - 8, y: bb.y - 8, width: bb.width + 16, height: bb.height + 16 } });
    R.focus = await p.evaluate(() => { const a = document.activeElement; const cs = getComputedStyle(a); return [a.getAttribute('href'), cs.outlineStyle, cs.outlineWidth, cs.outlineOffset]; });
    await p.evaluate(() => { document.activeElement.blur(); scrollTo(0, 0); }); await p.waitForTimeout(200); await p.screenshot({ path: `${out}/m2-404-1440.png`, fullPage: true }); await ctx.close(); }
  // 10. short, wide screens
  { R.cover = []; for (const [w, h] of [[844, 390], [932, 430], [800, 480], [761, 500], [900, 500], [844, 501], [390, 844], [950, 420]]) {
      const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1 }); await seen(ctx); const p = await ctx.newPage(); await p.goto(base + '/'); await settle(p);
      R.cover.push([`${w}x${h}`, await p.evaluate(() => Math.round(document.querySelector('.cover-fig > img').getBoundingClientRect().height))]);
      if (w === 844 && h === 390) { await p.screenshot({ path: `${out}/m2-home-844x390.png` }); await p.evaluate(() => scrollTo(0, document.querySelector('.cover-fig').offsetTop)); await p.waitForTimeout(200); await p.screenshot({ path: `${out}/m2-home-844x390-picture.png` }); }
      await ctx.close(); } }
  // 7. the gutters with a notch: env() made 44 px in a copy of the stylesheet served to this page only
  { const ctx = await b.newContext({ viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 }); await seen(ctx); const p = await ctx.newPage();
    await p.route('**/assets/site.css*', async r => { const res = await r.fetch(); const t = (await res.text()).replace(/env\(safe-area-inset-(left|right), 0px\)/g, '44px'); await r.fulfill({ response: res, body: t }); });
    for (const path of ['/', '/hemisphere/ice']) { await p.goto(base + path); await settle(p); await p.screenshot({ path: `${out}/m2-notch-44px-${path === '/' ? 'home' : 'hemisphere-ice'}-844x390.png`, fullPage: true }); }
    R.notch_over = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); await ctx.close(); }
  console.log(JSON.stringify(R)); await b.close(); })();
