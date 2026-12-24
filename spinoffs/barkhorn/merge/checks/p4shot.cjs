const { chromium } = require('playwright'); const out = process.argv[2]; const port = process.argv[3] || 8823;
(async () => { const b = await chromium.launch();
  for (const [w, h] of [[1280, 800], [1366, 768], [1440, 900], [1536, 864], [1680, 1050], [1920, 1080], [2560, 1440]]) { const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} }); await p.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'load' });
    await p.evaluate(async () => { const i = document.querySelector('.p4 img'); i.loading = 'eager'; await i.decode(); await document.fonts.ready; });
    const el = await p.$('.p4'); await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(300); await el.screenshot({ path: `${out}/p4-${w}.png` });
    const fig = await p.$('.p4 > .fig'); await fig.screenshot({ path: `${out}/p4fig-${w}.png` }); await p.close(); }
  await b.close(); })();
