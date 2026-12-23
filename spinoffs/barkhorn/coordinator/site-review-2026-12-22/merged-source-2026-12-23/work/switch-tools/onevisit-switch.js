// One visit that starts at the home (the opening plays), then Hemisphere in Ember by the header's link: the header keeps
// turning there (the visit's one clock), and the switch works beside it (off, then on); no script errors. The same
// visit on the merge stage's own output, for comparison. node onevisit-switch.js <after base> <before base>
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const base of process.argv.slice(2)) {
    const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(base + '/', { waitUntil: 'load' });
    const opened = await p.evaluate(() => document.documentElement.classList.contains('intro') || !!document.querySelector('.flyer') || !!document.querySelector('.splash'));
    await p.waitForTimeout(5000);
    await Promise.all([p.waitForNavigation(), p.click('body > header.top nav.main a[href^="hemisphere"]')]);
    await p.waitForTimeout(2000);
    const spin = () => p.evaluate(() => { const br = document.querySelector('body > header.top .brand'), s = br && br.querySelector('.spin, [class*="spin"]');
      return { brand: br && br.className, bp: s ? getComputedStyle(s).backgroundPosition : null }; });
    const a = await spin(); await p.waitForTimeout(400); const c = await spin();
    const sw = await p.$('.fig.sw .light');
    let states = null;
    if (sw) {
      await p.click('.fig.sw .light'); await p.waitForTimeout(600);
      const s1 = await p.evaluate(() => [document.querySelector('.fig.sw .light').getAttribute('aria-pressed'), document.querySelector('.fig.sw').classList.contains('alt')]);
      const mid = await spin();
      await p.click('.fig.sw .light'); await p.waitForTimeout(600);
      const s2 = await p.evaluate(() => [document.querySelector('.fig.sw .light').getAttribute('aria-pressed'), document.querySelector('.fig.sw').classList.contains('alt')]);
      const end = await spin();
      states = { off: s1, on: s2, turningDuringPresses: mid.bp !== c.bp && end.bp !== mid.bp };
    }
    console.log(JSON.stringify({ base, page: p.url().replace(/^.*\//, ''), opened, brand: c.brand, turning: a.bp !== c.bp, bp: [a.bp, c.bp], switch: !!sw, states, errs }));
    await ctx.close();
  }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
