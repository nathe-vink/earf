// K1e (c): after a chip switch, a real reload (Page.reload, as F5) and a typed address (Page.navigate to the same URL, and
// to another colour): final scrollY, the chips' top, the navigation types; per tree, to compare with K1d
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => { const b = await chromium.launch(launchOpts()); const out = [];
  for (const [tree, port] of process.env.TREES.split(',').map(s => s.split(':'))) for (const act of ['reload', 'typed-same', 'typed-other']) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } }); await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
    const p = await ctx.newPage(); const U = s => `http://127.0.0.1:${port}/hemisphere/${s}`;
    await p.goto(U('ember'), { waitUntil: 'load' }); await sleep(300); await p.evaluate(() => scrollTo({ top: 300, behavior: 'instant' })); await sleep(200);
    await p.evaluate(() => document.querySelector('nav.chips a[href="/hemisphere/dust"]').click()); await p.waitForURL('**/dust'); await p.waitForLoadState('load'); await sleep(600);
    const s0 = await p.evaluate(() => scrollY);
    if (act === 'reload') await p.reload({ waitUntil: 'load' }); else await p.goto(U(act === 'typed-same' ? 'dust' : 'acid'), { waitUntil: 'load' });
    await sleep(800);
    const st = await p.evaluate(() => [scrollY, +document.querySelector('nav.chips').getBoundingClientRect().top.toFixed(2), navigation.activation && navigation.activation.navigationType, (performance.getEntriesByType('navigation')[0] || {}).type]);
    out.push(`${tree} ${act.padEnd(12)} after the switch sy ${s0}; after ${act}: sy ${st[0]} chips top ${st[1]} (${st[2]}, ${st[3]})`); await ctx.close(); }
  console.log(out.join('\n')); await b.close(); })();
