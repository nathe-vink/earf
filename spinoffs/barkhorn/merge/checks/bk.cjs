const { chromium } = require('playwright');
(async () => { const b = await chromium.launch();
  for (const [site, B] of [['M7c', 'http://127.0.0.1:8824'], ['M8b', 'http://127.0.0.1:8821'], ['M8(1611)', 'http://127.0.0.1:8825']]) for (const how of ['chip', 'scrolltop-link']) {
    const c = await b.newContext({ viewport: { width: 1440, height: 900 } }); await c.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await c.newPage(); await p.goto(`${B}/hemisphere/ember`, { waitUntil: 'load' }).catch(() => {}); if (!(await p.title().catch(() => ''))) { await c.close(); continue; }
    await p.evaluate(() => scrollTo(0, 165)); await p.waitForTimeout(300);
    if (how === 'chip') await p.click('.chips a[href="/hemisphere/ice"]'); else await p.evaluate(() => { location.href = '/hemisphere/ice'; });
    await p.waitForLoadState('load'); await p.waitForTimeout(600); await p.goBack(); await p.waitForLoadState('load');
    const ys = []; for (const t of [100, 400, 1500]) { await p.waitForTimeout(t); ys.push(await p.evaluate(() => Math.round(scrollY))); }
    console.log(site, how, ys); await c.close(); }
  await b.close(); })();
