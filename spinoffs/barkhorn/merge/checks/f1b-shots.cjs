// (F1b) previews. OUT=dir PORT=site port. api.web3forms.com is routed (never reached).
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js'); const fs = require('fs');
const OUT = process.env.OUT, PORT = process.env.PORT || 8894, B = `http://127.0.0.1:${PORT}`; fs.mkdirSync(OUT, { recursive: true });
const DESK = { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }, PHONE = w => ({ viewport: { width: w, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const OK = { status: 200, contentType: 'application/json', body: '{"success":true}' }, NO = { status: 429, contentType: 'application/json', body: '{"success":false}' };
async function shot(b, name, path, dev, how, opened = true) {
  const ctx = await b.newContext(dev); if (opened) await ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
  const p = await ctx.newPage(); await p.goto(B + path, { waitUntil: 'load' }); await sleep(500);
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 400) { scrollTo(0, y); await new Promise(r => setTimeout(r, 25)); } scrollTo(0, 0); await document.fonts.ready; }); await sleep(300);
  const f = `${OUT}/${name}.png`; await how(p, f); console.log(name, (fs.statSync(f).size / 1e6).toFixed(2) + ' MB'); await ctx.close(); }
const el = sel => async (p, f) => p.locator(sel).first().screenshot({ path: f });
const full = async (p, f) => p.screenshot({ path: f, fullPage: true });
const view = async (p, f) => p.screenshot({ path: f });
const fill = async p => { await p.fill('#f-name', 'Ada Park'); await p.fill('#f-email', 'ada@example.com'); await p.fill('#f-message', 'Two pairs of Core in Ember, to Portland, Oregon.'); };
const state = ans => async (p, f) => { await p.route('https://api.web3forms.com/**', r => r.fulfill(ans)); await fill(p); await p.click('button[type="submit"]');
  await p.waitForFunction(() => /sent|fail/.test(document.querySelector('.f-status').dataset.k || '')); await sleep(200); await p.locator('#contact').screenshot({ path: f }); };
(async () => { const b = await chromium.launch(launchOpts({}));
  await shot(b, 'home-cover-desktop', '/', DESK, el('.cover'));
  await shot(b, 'home-cover-phone', '/', PHONE(390), el('.cover'));
  await shot(b, 'core-ember-write-desktop', '/core/ember', DESK, el('#contact'));
  await shot(b, 'core-ember-write-phone', '/core/ember', PHONE(390), el('#contact'));
  await shot(b, 'core-smoke-write-desktop', '/core/smoke', DESK, el('#contact'));
  const press = async (p, f) => { await p.check('input[value="EARF: Press"]'); await p.mouse.move(0, 0); await sleep(150); await full(p, f); };
  await shot(b, 'contact-press-desktop', '/contact', DESK, press);
  await shot(b, 'contact-press-phone-360', '/contact', PHONE(360), press);
  await shot(b, 'privacy-desktop', '/privacy', DESK, full);
  await shot(b, 'privacy-phone', '/privacy', PHONE(390), full);
  await shot(b, 'sent-desktop-1440x900', '/sent', DESK, view);
  await shot(b, 'sent-phone', '/sent', PHONE(390), full);
  await shot(b, 'footer-390', '/core/ember', PHONE(390), async (p, f) => { const r = await p.evaluate(() => { const a = document.querySelector('footer').getBoundingClientRect(), c = document.querySelector('.colorbar').getBoundingClientRect(); return { y: a.top + scrollY, h: c.bottom - a.top }; });
    await p.screenshot({ path: f, fullPage: true, clip: { x: 0, y: r.y, width: 390, height: r.h } }); });
  await shot(b, 'core-ember-sent-state-phone', '/core/ember', PHONE(390), state(OK));
  await shot(b, 'core-ember-failed-state-phone', '/core/ember', PHONE(390), state(NO));
  await shot(b, 'core-fog-button-focus', '/core/fog', DESK, async (p, f) => { await p.focus('#f-message'); await p.keyboard.press('Tab'); await sleep(150);
    const r = await p.locator('.f-send').boundingBox(); await p.screenshot({ path: f, clip: { x: r.x - 24, y: r.y - 24, width: Math.min(700, r.width + 48), height: r.height + 48 } }); });
  await b.close(); })();
