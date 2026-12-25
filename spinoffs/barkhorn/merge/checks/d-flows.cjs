// item 1 flows with the back/forward cache ON: console errors, page errors, pageshow.persisted on back/forward
const { chromium } = require('playwright'); const inject = require('./d-inject.cjs');
const port = process.env.PORT || 8821, U = p => `http://127.0.0.1:${port}${p}`;
const W = process.env.PHONE ? { width: 390, height: 844 } : { width: 1440, height: 900 };
(async () => { const b = await chromium.launch({ channel: 'chromium', ignoreDefaultArgs: ['--disable-back-forward-cache'] }); const out = [];
  async function run(name, steps, o = {}) {
    const ctx = await b.newContext({ viewport: W, reducedMotion: o.rm ? 'reduce' : 'no-preference', hasTouch: !!process.env.PHONE, isMobile: !!process.env.PHONE });
    await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} addEventListener('pageshow', e => { if (e.persisted) console.log('PERSISTED ' + location.pathname); }); });
    await inject(ctx); const p = await ctx.newPage(); const errs = [], pers = [];
    p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning' && /Uncaught/.test(m.text())) errs.push(m.text()); if (m.text().startsWith('PERSISTED')) pers.push(m.text().slice(10)); });
    p.on('pageerror', e => errs.push('PAGEERR ' + e.message));
    const chip = async h => { await p.click(`nav.chips a[href="${h}"]`); await p.waitForTimeout(700); };
    const S = { go: async u => { await p.goto(U(u), { waitUntil: 'load' }); await p.waitForTimeout(400); }, chip, scroll: async y => { await p.evaluate(y => scrollTo(0, y), y); await p.waitForTimeout(200); },
      back: async () => { await p.goBack({ waitUntil: 'commit' }); await p.waitForTimeout(700); }, fwd: async () => { await p.goForward({ waitUntil: 'commit' }); await p.waitForTimeout(700); },
      logo: async () => { await p.click('a[href="/"]'); await p.waitForTimeout(800); }, reload: async () => { await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(400); },
      link: async h => { await p.locator(`a[href="${h}"]:visible`).first().click(); await p.waitForTimeout(800); },
      chip404: async () => { await p.evaluate(() => { const a = document.querySelector('nav.chips a[href="/tropos/dust"]'); a.setAttribute('href', '/tropos/nope'); }); await p.click('nav.chips a[href="/tropos/nope"]'); await p.waitForTimeout(900); },
      p };
    for (const s of steps) await s(S);
    const url = new URL(p.url()).pathname, sy = await p.evaluate(() => scrollY).catch(() => null);
    out.push({ name, errs: errs.length, pers: pers.join(','), url, sy, first: errs.slice(0, 2) }); await ctx.close(); }
  await run('product-logo-back-fwd', [s => s.go('/tropos/ember'), s => s.scroll(300), s => s.logo(), s => s.back(), s => s.fwd()]);
  await run('chip-back-fwd-back', [s => s.go('/tropos/ember'), s => s.scroll(500), s => s.chip('/tropos/dust'), s => s.back(), s => s.fwd(), s => s.back()]);
  await run('piece-otherpiece-back', [s => s.go('/tropos/ember'), s => s.go('/mantle/ember'), s => s.back()]);
  await run('piece-link-otherpiece-back', [s => s.go('/tropos/ember'), s => s.link('/mantle/ember'), s => s.back()]);
  await run('reload-back', [s => s.go('/tropos/ember'), s => s.chip('/tropos/dust'), s => s.reload(), s => s.back()]);
  await run('chips-forward', [s => s.go('/tropos/ember'), s => s.scroll(400), s => s.chip('/tropos/dust'), s => s.chip('/tropos/acid'), s => s.chip('/tropos/ice')]);
  await run('chip-chain-back-back', [s => s.go('/tropos/ember'), s => s.chip('/tropos/dust'), s => s.chip('/tropos/acid'), s => s.back(), s => s.back(), s => s.fwd()]);
  await run('reduced-motion', [s => s.go('/tropos/ember'), s => s.scroll(500), s => s.chip('/tropos/dust'), s => s.back(), s => s.fwd()], { rm: 1 });
  await run('chip-404', [s => s.go('/tropos/ember'), s => s.chip404(), s => s.back()]);
  for (const r of out) console.log(r.name.padEnd(28), 'errors', r.errs, '| persisted', r.pers || '-', '| at', r.url, r.sy, r.first.length ? '| ' + r.first.join(' || ').slice(0, 200) : '');
  await b.close(); })();
