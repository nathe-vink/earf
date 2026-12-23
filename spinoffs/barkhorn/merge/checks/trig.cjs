// the opening's trigger on the new site, scenario by scenario (fresh context each; "second load" reloads in the same tab)
const { chromium, devices } = require('playwright'); const base = 'http://127.0.0.1:8821';
const S = [['/ at 1440x900', '/', {}], ['/ at 701x501', '/', { viewport: { width: 701, height: 501 } }], ['dark mode', '/', { colorScheme: 'dark' }],
  ['/index.html', '/index.html', {}], ['/#contact', '/#contact', {}], ['700 px wide', '/', { viewport: { width: 700, height: 900 } }], ['500 px tall', '/', { viewport: { width: 1440, height: 500 } }],
  ['reduced motion', '/', { reducedMotion: 'reduce' }], ['phone (iPhone 13)', '/', { ...devices['iPhone 13'] }], ['/tropos/ember', '/tropos/ember', {}]];
(async () => { const b = await chromium.launch();
  const probe = async (p, path) => { await p.goto(base + path, { waitUntil: 'domcontentloaded' });
    return p.evaluate(() => ({ intro: document.documentElement.classList.contains('intro'), night: document.documentElement.classList.contains('night'), at: location.pathname + location.hash })); };
  for (const [label, path, o] of S) {
    const ctx = await b.newContext(Object.assign({ viewport: { width: 1440, height: 900 } }, o)); const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(e.message));
    const r = await probe(p, path); let again = null;
    if (label === '/ at 1440x900') { await p.waitForTimeout(4000); again = (await probe(p, '/')).intro ? 'plays' : 'does not play';
      await p.reload({ waitUntil: 'domcontentloaded' }); again += '; reload: ' + ((await p.evaluate(() => document.documentElement.classList.contains('intro'))) ? 'plays' : 'does not play'); }
    console.log(JSON.stringify({ label, opening: r.intro ? 'plays' : 'does not play', night: r.night, at: r.at, second_load: again, errs })); await ctx.close(); }
  await b.close(); })();
