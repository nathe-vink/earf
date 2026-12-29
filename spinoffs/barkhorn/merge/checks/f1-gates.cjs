// (F1) the contact form's gates, on a local copy (PORT). api.web3forms.com is always routed: nothing leaves the machine.
//   net: every request on page load of /, /contact, /core/ember (desktop and phone) is local
//   nojs: with scripts off, each kind of form has the right action, method, fields; a submit posts form data with the
//         redirect and lands on /sent (the provider is played by a route answering 303 to the local /sent)
//   js: success, 429, success:false, network error, a double submit; the status line, focus, kept or cleared values
//   kbd: keyboard only on /core/ember and the home (during the opening and after it)
//   contrast: field border and text against the ground, on the 8 washes, the home and /contact
//   layout: 390 and 1440, no sideways scroll, fields full width at 900 and below
const { chromium } = require('playwright'); const { launchOpts } = require('./real.js');
const PORT = process.env.PORT || 8893, B = `http://127.0.0.1:${PORT}`, API = 'https://api.web3forms.com/submit';
const sleep = ms => new Promise(r => setTimeout(r, ms)); let bad = 0;
const C = (name, ok, info) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${info !== undefined ? '  ' + JSON.stringify(info) : ''}`); };
const DESK = { viewport: { width: 1440, height: 900 } }, PHONE = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true };
const opened = ctx => ctx.addInitScript(() => { try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {} });
const COLORS = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
(async () => { const b = await chromium.launch(launchOpts({}));
  // ---- net
  for (const [dn, dev] of [['desktop', DESK], ['phone', PHONE]]) for (const path of ['/', '/contact', '/core/ember']) {
    const ctx = await b.newContext(dev); const p = await ctx.newPage(); const far = []; let api = 0;
    await p.route('https://api.web3forms.com/**', r => { api++; r.abort(); });
    p.on('request', q => { const u = new URL(q.url()); if (!/^(127\.0\.0\.1|localhost)$/.test(u.hostname) && u.protocol !== 'data:') far.push(q.url()); });
    await p.goto(B + path, { waitUntil: 'networkidle' }); await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } });
    await sleep(8000);   // the home's opening and anything lazy
    const ck = await ctx.cookies();
    C(`net ${dn} ${path}: no request off this machine, no cookie`, !far.length && !api && !ck.length, { far, api, cookies: ck.length });
    await ctx.close(); }
  // ---- nojs
  for (const [path, kind] of [['/core/ember', 'product'], ['/', 'home'], ['/contact', 'contact']]) {
    const ctx = await b.newContext({ ...DESK, javaScriptEnabled: false }); const p = await ctx.newPage();
    let posted = null; await p.route(API, async r => { posted = { method: r.request().method(), ct: r.request().headers()['content-type'], body: r.request().postData() }; await r.fulfill({ status: 303, headers: { location: B + '/sent' } }); });
    await p.goto(B + path, { waitUntil: 'load' });
    const f = await p.evaluate(() => { const f = document.querySelector('form[data-form]'); const v = n => { const e = f.querySelector(`[name="${n}"]`); return e ? (e.type === 'radio' ? [...f.querySelectorAll(`[name="${n}"]`)].map(x => x.value) : e.value) : null; };
      return { forms: document.querySelectorAll('form').length, action: f.getAttribute('action'), method: f.getAttribute('method'), names: [...f.elements].map(e => e.name).filter(Boolean),
        access_key: v('access_key'), from_name: v('from_name'), subject: v('subject'), about: v('about'), redirect: v('redirect'),
        bot: (() => { const e = f.querySelector('[name="botcheck"]'); return e && e.type === 'checkbox' && e.style.display === 'none' && e.tabIndex === -1 && e.getAttribute('autocomplete') === 'off'; })(),
        req: ['name', 'email', 'message'].every(n => f.querySelector(`[name="${n}"]`).required), email: f.querySelector('[name="email"]').type + '/' + f.querySelector('[name="email"]').autocomplete,
        labels: ['name', 'email', 'message'].map(n => { const e = f.querySelector(`[name="${n}"]`); return e.labels[0] && e.labels[0].textContent; }),
        line: (document.querySelector('.f-about') || {}).textContent || null, btn: f.querySelector('button[type="submit"].btn').textContent, privacy: !!f.querySelector('a[href="/privacy"]'),
        opener: (document.querySelector('.ask .btn') || {}).getAttribute ? document.querySelector('.ask .btn').getAttribute('href') : null, sideBtn: document.querySelectorAll('.write-side .btn').length }; });
    const want = { product: { subject: 'EARF: Core in Ember', about: 'Core in Ember', line: 'About: Core in Ember', opener: '#contact' }, home: { subject: 'EARF: Home page', about: null, line: null, opener: null },
      contact: { subject: ['EARF: A quote', 'EARF: Trade and dealers', 'EARF: Press', 'EARF: Something else'], about: null, line: null, opener: null } }[kind];
    const okF = f.forms === 1 && f.action === API && f.method === 'post' && f.from_name === 'EARF site' && f.redirect === 'https://www.earf.world/sent' && f.access_key === '' && f.bot && f.req
      && f.email === 'email/email' && f.labels.join() === 'Name,Email,Message' && JSON.stringify(f.subject) === JSON.stringify(want.subject) && f.about === want.about && f.line === want.line
      && f.btn === 'Make first contact' && f.privacy && f.opener === want.opener && f.sideBtn === 0;
    C(`nojs ${path}: the form's action, method and fields`, okF, f);
    if (kind === 'contact') await p.check('input[value="EARF: Press"]');
    await p.fill('#f-name', 'Test Name'); await p.fill('#f-email', 'test@example.com'); await p.fill('#f-message', 'A test, with spaces.');
    await Promise.all([p.waitForURL('**/sent'), p.click('button[type="submit"]')]);
    const q = new URLSearchParams(posted && posted.body || '');
    C(`nojs ${path}: posts form data with the redirect, lands on /sent`, posted && posted.method === 'POST' && /x-www-form-urlencoded/.test(posted.ct) && q.get('redirect') === 'https://www.earf.world/sent'
      && q.get('name') === 'Test Name' && q.get('subject') === (kind === 'contact' ? 'EARF: Press' : want.subject) && !q.has('botcheck') && new URL(p.url()).pathname === '/sent',
      { fields: [...q.keys()], subject: q.get('subject'), at: new URL(p.url()).pathname });
    await ctx.close(); }
  // ---- js
  const send = async (path, answer, label) => { const ctx = await b.newContext(DESK); await opened(ctx); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    let n = 0, body = null, hdr = null; await p.route(API, async r => { n++; body = r.request().postData(); hdr = r.request().headers(); await sleep(400);
      if (answer === 'neterr') return r.abort('failed'); await r.fulfill(answer); });
    await p.goto(B + path, { waitUntil: 'load' }); await sleep(300);
    if (path === '/contact') await p.check('input[value="EARF: A quote"]');
    await p.fill('#f-name', 'Test Name'); await p.fill('#f-email', 'test@example.com'); await p.fill('#f-message', 'Two pairs, to Oregon.');
    const bb = await p.locator('button[type="submit"]').boundingBox(), bx = bb.x + bb.width / 2, by = bb.y + bb.height / 2;
    await p.mouse.click(bx, by); await sleep(60); const mid = await p.evaluate(() => [document.querySelector('.f-status').textContent, document.querySelector('button[type="submit"]').getAttribute('aria-disabled')]);
    await p.mouse.click(bx, by);      // a second press while sending (the answer comes 400 ms after the first)
    await p.waitForFunction(() => /^(sent|fail)$/.test(document.querySelector('.f-status').dataset.k || ''), null, { timeout: 20000 });
    const st = await p.evaluate(() => ({ text: document.querySelector('.f-status').textContent, focus: document.activeElement === document.querySelector('.f-status'), role: document.querySelector('.f-status').getAttribute('role'),
      vals: ['#f-name', '#f-email', '#f-message'].map(s => document.querySelector(s).value), radio: (document.querySelector('input[name="subject"]:checked') || {}).value || null, btn: document.querySelector('button[type="submit"]').getAttribute('aria-disabled') }));
    const j = body ? JSON.parse(body) : {};
    await ctx.close(); return { label, n, mid, st, j, hdr, errs }; };
  const OK = { status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Email sent successfully!' }) };
  const R429 = { status: 429, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Too many requests (provider text)' }) };
  const FALSE = { status: 200, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Invalid access key (provider text)' }) };
  const HTML = { status: 200, contentType: 'text/html', body: '<html>oops</html>' };
  for (const path of ['/core/ember', '/contact', '/']) for (const [ans, label] of [[OK, 'success'], [R429, '429'], [FALSE, 'success:false'], ['neterr', 'network error'], [HTML, 'not json']]) {
    const r = await send(path, ans, label); const ok = label === 'success';
    const okR = r.n === 1 && r.mid[0] === 'Sending\u2026' && r.mid[1] === 'true' && r.st.focus && r.st.role === 'status' && r.st.btn === null && !r.errs.length
      && r.hdr['content-type'] === 'application/json' && r.hdr.accept === 'application/json' && !('redirect' in r.j) && r.j.name === 'Test Name' && r.j.from_name === 'EARF site'
      && (path === '/core/ember' ? r.j.about === 'Core in Ember' && r.j.subject === 'EARF: Core in Ember' : path === '/contact' ? r.j.subject === 'EARF: A quote' : r.j.subject === 'EARF: Home page')
      && (ok ? r.st.text === 'Sent. Thank you. We\u2019ll write back by email.' && r.st.vals.every(v => v === '') && r.st.radio === null
             : r.st.text === 'That didn\u2019t go through. Your message is still here; please try again later.' && !/provider|Invalid|Too many/.test(r.st.text) && r.st.vals.join('|') === 'Test Name|test@example.com|Two pairs, to Oregon.' && (path !== '/contact' || r.st.radio === 'EARF: A quote'));
    C(`js ${path} ${label}: one request, status line, focus, values ${ok ? 'cleared' : 'kept'}`, okR, { requests: r.n, mid: r.mid, status: r.st.text, focus: r.st.focus, kept: r.st.vals, json: Object.keys(r.j), errs: r.errs }); }
  // invalid: the browser refuses, nothing is sent, the field is marked
  { const ctx = await b.newContext(DESK); await opened(ctx); const p = await ctx.newPage(); let n = 0; await p.route(API, r => { n++; r.fulfill(OK); });
    await p.goto(B + '/core/ember', { waitUntil: 'load' }); await p.fill('#f-name', 'X'); await p.fill('#f-email', 'not-an-address'); await p.click('button[type="submit"]'); await sleep(300);
    const inv = await p.evaluate(() => [...document.querySelectorAll('[aria-invalid="true"]')].map(e => e.name));
    await p.fill('#f-email', 'x@example.com'); const after = await p.evaluate(() => document.querySelector('#f-email').getAttribute('aria-invalid'));
    C('js invalid fields: nothing sent, marked aria-invalid, cleared when fixed', n === 0 && inv.includes('email') && inv.includes('message') && after === null, { requests: n, invalid: inv, emailAfterFix: after }); await ctx.close(); }
  // ---- kbd: product page
  { const ctx = await b.newContext(DESK); await opened(ctx); const p = await ctx.newPage(); let n = 0, body = null; await p.route(API, r => { n++; body = r.request().postData(); r.fulfill(OK); });
    await p.goto(B + '/core/ember', { waitUntil: 'load' }); await sleep(300);
    let seen = []; for (let i = 0; i < 40; i++) { await p.keyboard.press('Tab'); const a = await p.evaluate(() => { const e = document.activeElement; return e.closest('.ask') ? 'ask' : (e.getAttribute('href') || e.id || e.tagName); }); seen.push(a); if (a === 'ask') break; }
    await p.keyboard.press('Enter'); await sleep(300); const hash = await p.evaluate(() => location.hash);
    let path = []; for (let i = 0; i < 6; i++) { await p.keyboard.press('Tab'); path.push(await p.evaluate(() => document.activeElement.id || document.activeElement.tagName + (document.activeElement.getAttribute('href') || ''))); if (path[path.length - 1] === 'f-name') break; }
    await p.keyboard.type('Key Board'); await p.keyboard.press('Tab'); await p.keyboard.type('kb@example.com'); await p.keyboard.press('Tab'); await p.keyboard.type('Typed with the keys. Space too.');
    await p.keyboard.press('Tab'); const onBtn = await p.evaluate(() => document.activeElement.matches('button[type="submit"]'));
    const ring = await p.evaluate(() => { const e = document.activeElement; const s = getComputedStyle(e); return s.outlineStyle + ' ' + s.outlineWidth; });
    await p.keyboard.press('Enter'); await p.waitForFunction(() => document.querySelector('.f-status').dataset.k === 'sent', null, { timeout: 8000 }).catch(() => {});
    const st = await p.evaluate(() => [document.activeElement.className, document.querySelector('.f-status').textContent]);
    const j = body ? JSON.parse(body) : {};
    C('kbd /core/ember: Tab to the opener button, Enter goes to the form, Tab into the fields, type, Enter sends', hash === '#contact' && path.includes('f-name') && onBtn && /solid/.test(ring) && n === 1 && j.message === 'Typed with the keys. Space too.' && st[0] === 'f-status',
      { tabsToOpener: seen.length, hash, tabsToName: path, buttonRing: ring, sent: n, focusAfter: st[0] }); await ctx.close(); }
  // ---- kbd: home, during the opening (a fresh visit) and after it
  { const ctx = await b.newContext(DESK); const p = await ctx.newPage(); await p.route(API, r => r.fulfill(OK));
    await p.goto(B + '/', { waitUntil: 'domcontentloaded' }); await sleep(250);
    const during = await p.evaluate(() => document.documentElement.classList.contains('intro') || document.documentElement.classList.contains('opening'));
    await p.evaluate(() => document.querySelector('#f-message').focus({ preventScroll: true }));
    await p.keyboard.type('a b'); await p.keyboard.press('ArrowLeft'); await p.keyboard.press('Home'); await p.keyboard.type('x'); await p.keyboard.press('End'); await p.keyboard.press('Space');
    const v = await p.evaluate(() => [document.querySelector('#f-message').value, document.documentElement.classList.contains('intro') || document.documentElement.classList.contains('opening')]);
    await p.evaluate(() => document.activeElement.blur()); const y0 = await p.evaluate(() => scrollY); await p.keyboard.press('Space'); await sleep(200); const y1 = await p.evaluate(() => scrollY);
    C('kbd home during the opening: keys typed into a field reach it (Space, arrows, Home/End); Space on the page is still held', during && v[1] && v[0] === 'xa b ' && y1 === y0, { during, stillOpening: v[1], value: v[0], spaceOnPage: [y0, y1] });
    await sleep(8000); const after = await p.evaluate(() => document.documentElement.classList.contains('intro') || document.documentElement.classList.contains('opening'));
    await p.evaluate(() => document.querySelector('#f-name').focus()); await p.keyboard.type('After Opening'); await p.keyboard.press('Shift+Tab'); await p.keyboard.press('Tab'); await p.keyboard.press('Tab'); await p.keyboard.type('a@example.com');
    const vv = await p.evaluate(() => [document.querySelector('#f-name').value, document.querySelector('#f-email').value]);
    C('kbd home after the opening: Tab and typing work in the fields', !after && vv[0] === 'After Opening' && vv[1] === 'a@example.com', { openingOver: !after, vv }); await ctx.close(); }
  // ---- contrast
  const ctxc = await b.newContext(DESK); await opened(ctxc); const pc = await ctxc.newPage(); const rows = [];
  for (const path of [...COLORS.map(c => `/core/${c}`), '/', '/contact']) { await pc.goto(B + path, { waitUntil: 'load' });
    rows.push(await pc.evaluate(path => { const rgb = s => s.match(/[\d.]+/g).slice(0, 3).map(Number); const L = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; const [r, g, b] = c.map(f); return .2126 * r + .7152 * g + .0722 * b; };
      const cr = (a, b) => { const x = L(a), y = L(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
      const sec = document.querySelector('#contact'), bg = rgb(getComputedStyle(sec).backgroundColor), inp = document.querySelector('#f-name'), s = getComputedStyle(inp);
      const note = getComputedStyle(document.querySelector('.f-note')), lab = getComputedStyle(document.querySelector('label[for="f-name"]')), btn = getComputedStyle(document.querySelector('.mailform .btn'));
      const old = rgb(getComputedStyle(document.querySelector('.tell')).borderTopColor);
      return { path, bg: getComputedStyle(sec).backgroundColor, border: +cr(rgb(s.borderTopColor), bg).toFixed(2), text: +cr(rgb(s.color), bg).toFixed(2), label: +cr(rgb(lab.color), bg).toFixed(2), note: +cr(rgb(note.color), bg).toFixed(2),
        button: +cr(rgb(btn.backgroundColor), bg).toFixed(2), buttonText: +cr(rgb(btn.color), rgb(btn.backgroundColor)).toFixed(2), lineVar: getComputedStyle(document.querySelector('.tell')).borderTopColor }; }, path)); }
  await ctxc.close();
  for (const r of rows) C(`contrast ${r.path}: field border ${r.border}, text ${r.text}, labels ${r.label}, note ${r.note}; button ${r.button} on the ground, its text ${r.buttonText}`, r.border >= 3 && r.text >= 4.5 && r.label >= 4.5 && r.note >= 4.5);
  // ---- (F1b) success clears only what was sent: text typed while "Sending" stays
  { const ctx = await b.newContext(DESK); await opened(ctx); const p = await ctx.newPage(); await p.route(API, async r => { await sleep(700); r.fulfill(OK); });
    await p.goto(B + '/core/ember', { waitUntil: 'load' }); await p.fill('#f-name', 'Test Name'); await p.fill('#f-email', 'test@example.com'); await p.fill('#f-message', 'First.');
    await p.click('button[type="submit"]'); await sleep(150); await p.fill('#f-message', 'First. And a second thought.');
    await p.waitForFunction(() => document.querySelector('.f-status').dataset.k === 'sent', null, { timeout: 8000 });
    const v = await p.evaluate(() => ['#f-name', '#f-email', '#f-message'].map(s => document.querySelector(s).value));
    C('js success clears only the fields still holding what was sent', v[0] === '' && v[1] === '' && v[2] === 'First. And a second thought.', v); await ctx.close(); }
  // ---- (F1b) the timeout without AbortSignal.timeout (iOS 15): AbortController and setTimeout (15 s shortened to 1.5 s here)
  { const ctx = await b.newContext(DESK); await opened(ctx); await ctx.addInitScript(() => { delete AbortSignal.timeout; window.__to = []; const st = window.setTimeout; window.setTimeout = (f, ms, ...a) => { if (ms === 15000) window.__to.push(ms); return st(f, ms === 15000 ? 1500 : ms, ...a); }; });
    const p = await ctx.newPage(); await p.route(API, async r => { await sleep(4000); r.fulfill(OK).catch(() => {}); });
    await p.goto(B + '/core/ember', { waitUntil: 'load' }); await p.fill('#f-name', 'T'); await p.fill('#f-email', 't@example.com'); await p.fill('#f-message', 'M');
    const t0 = Date.now(); await p.click('button[type="submit"]'); await p.waitForFunction(() => /sent|fail/.test(document.querySelector('.f-status').dataset.k || ''), null, { timeout: 10000 });
    const ms = Date.now() - t0; const r = await p.evaluate(() => [document.querySelector('.f-status').dataset.k, window.__to.length, document.querySelector('#f-message').value]);
    C('js timeout fallback: no AbortSignal.timeout, the AbortController aborts, values kept', r[0] === 'fail' && r[1] === 1 && r[2] === 'M' && ms < 3900, { state: r[0], timers: r[1], ms }); await ctx.close(); }
  // ---- (F1b) the opening still holds PageUp/PageDown in a field
  { const ctx = await b.newContext(DESK); const p = await ctx.newPage(); await p.goto(B + '/', { waitUntil: 'domcontentloaded' }); await sleep(250);
    const r = await p.evaluate(() => { const t = document.querySelector('#f-message'); const out = {}; for (const k of ['PageDown', 'PageUp', ' ', 'ArrowLeft', 'Home']) { const e = new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true }); t.dispatchEvent(e); out[k] = e.defaultPrevented; } return [document.documentElement.classList.contains('intro') || document.documentElement.classList.contains('opening'), out]; });
    C('kbd home during the opening, in a field: PageUp/PageDown held, other keys not', r[0] && r[1].PageDown && r[1].PageUp && !r[1][' '] && !r[1].ArrowLeft && !r[1].Home, r); await ctx.close(); }
  // ---- (F1b) the button focus ring in the section's ink, on every wash (opener and form)
  { const ctx = await b.newContext(DESK); await opened(ctx); const p = await ctx.newPage(); const out = [];
    for (const c of COLORS) { await p.goto(B + `/core/${c}`, { waitUntil: 'load' });
      out.push(await p.evaluate(c => { const rgb = s => s.match(/[\d.]+/g).slice(0, 3).map(Number); const L = x => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; const [r, g, b] = x.map(f); return .2126 * r + .7152 * g + .0722 * b; };
        const cr = (a, b) => { const x = L(a), y = L(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); }; const res = { c };
        for (const [k, sel, gsel] of [['opener', '.ask .btn', '.op-field'], ['form', '.mailform .btn', '#contact']]) { const e = document.querySelector(sel); e.focus({ focusVisible: true }); const s = getComputedStyle(e);
          res[k] = +cr(rgb(s.outlineColor), rgb(getComputedStyle(document.querySelector(gsel)).backgroundColor)).toFixed(2); res[k + 'Style'] = s.outlineStyle; }
        return res; }, c)); }
    C(`focus ring of the buttons on the washes (opener/form): ${out.map(o => `${o.c} ${o.opener}/${o.form}`).join(', ')}`, out.every(o => o.opener >= 3 && o.form >= 3 && o.openerStyle === 'solid' && o.formStyle === 'solid')); await ctx.close(); }
  // ---- (F1b) the footer: the five links on one row, Privacy in the legal row, clean wraps
  for (const w of [360, 375, 390, 414, 430, 768, 1440]) { const ctx = await b.newContext({ viewport: { width: w, height: 900 } }); await opened(ctx); const p = await ctx.newPage(); const res = [];
    for (const path of ['/core/ember', '/', '/privacy']) { await p.goto(B + path, { waitUntil: 'load' });
      res.push(await p.evaluate(() => { const nav = [...document.querySelectorAll('.foot .nav a')]; const tops = new Set(nav.map(a => Math.round(a.getBoundingClientRect().top)));
        const row = document.querySelector('.foot-small'), kids = [...row.children], pr = row.querySelector('a[href="/privacy"]');
        const lines = kids.map(k => { const r = k.getBoundingClientRect(); return [Math.round(r.top), Math.round(r.left), Math.round(r.right), k.getClientRects().length]; });
        return { links: nav.map(a => a.textContent).join(','), navRows: tops.size, privacyInLegal: !!pr, privacyFont: !!pr && getComputedStyle(pr).fontFamily.includes('Plex'), lines, overflow: lines.some(l => l[2] > innerWidth) }; })); }
    const okF = res.every(r => r.links === 'Tropos,Mantle,Hemisphere,Core,Contact' && r.navRows === 1 && r.privacyInLegal && r.privacyFont && !r.overflow && r.lines.every(l => l[3] === 1));
    C(`footer at ${w}: five links on one row, Privacy in the legal row (mono), each legal item whole on its line`, okF, res[0].lines); await ctx.close(); }
  // ---- (F1b) /sent and /privacy fill the window: the color bar at the bottom
  for (const [w, h, ph] of [[1440, 900], [1600, 1200], [390, 844, 1]]) for (const path of ['/sent', '/privacy']) {
    const ctx = await b.newContext(ph ? PHONE : { viewport: { width: w, height: h } }); await opened(ctx); const p = await ctx.newPage(); await p.goto(B + path, { waitUntil: 'load' });
    const r = await p.evaluate(() => { const bar = document.querySelector('.colorbar').getBoundingClientRect(); const H = Math.max(innerHeight, document.documentElement.scrollHeight); return { barBottom: Math.round(bar.bottom + scrollY), page: H, gap: H - Math.round(bar.bottom + scrollY) }; });
    C(`${path} at ${w}x${ph ? 844 : h}: the color bar ends at the page's bottom`, Math.abs(r.gap) <= 1, r); await ctx.close(); }
  // ---- (F1b) the Write section: lead above the form, Tell us; "Which piece" dropped beside the About line; message described by Tell us
  { const ctx = await b.newContext(DESK); await opened(ctx); const p = await ctx.newPage(); const r = [];
    for (const path of ['/core/ember', '/', '/contact']) { await p.goto(B + path, { waitUntil: 'load' });
      r.push(await p.evaluate(() => ({ items: [...document.querySelectorAll('#tell-list li')].map(l => l.textContent), desc: document.querySelector('#f-message').getAttribute('aria-describedby'),
        leadTop: Math.round(document.querySelector('.write-lead').getBoundingClientRect().top), tellTop: Math.round(document.querySelector('.write-side').getBoundingClientRect().top),
        gap: Math.round(document.querySelector('.write-main').getBoundingClientRect().top - document.querySelector('.write-lead').getBoundingClientRect().bottom) }))); }
    C('Write sections: the lead level with Tell us, the form 40+ px under it; product Tell us drops "Which piece"; the message described by Tell us',
      r[0].items[0] === 'How many' && r[1].items[0].startsWith('Which piece') && r[2].items.slice(-1)[0] === 'For press: outlet and deadline' && r.every(x => x.desc === 'tell-list' && Math.abs(x.leadTop - x.tellTop) <= 10 && x.gap >= 40), r); await ctx.close(); }
  // ---- (F1c) typing while it sends keeps the focus; the status line still announces the result
  for (const [ans, label, k] of [[OK, 'success', 'sent'], [R429, '429', 'fail']]) { const ctx = await b.newContext(DESK); await opened(ctx); const p = await ctx.newPage();
    await p.route(API, async r => { await sleep(800); r.fulfill(ans); });
    await p.goto(B + '/core/ember', { waitUntil: 'load' }); await p.fill('#f-name', 'Test Name'); await p.fill('#f-email', 'test@example.com'); await p.fill('#f-message', 'First.');
    await p.click('button[type="submit"]'); await sleep(150); await p.focus('#f-message'); await p.keyboard.type(' Still typing');
    await p.waitForFunction(k => document.querySelector('.f-status').dataset.k === k, k, { timeout: 8000 }); await sleep(100);
    const r = await p.evaluate(() => [document.activeElement.id, document.querySelector('.f-status').textContent, document.querySelector('#f-message').value, document.querySelector('#f-name').value]);
    // and a send without typing still focuses the status line
    await p.fill('#f-name', 'Test Name'); await p.fill('#f-email', 'test@example.com'); await p.fill('#f-message', 'Again.'); await p.click('button[type="submit"]'); await p.waitForFunction(() => document.querySelector('.f-status').textContent !== 'Sending\u2026' && document.activeElement === document.querySelector('.f-status'), null, { timeout: 8000 }).catch(() => {});
    const r2 = await p.evaluate(() => document.activeElement === document.querySelector('.f-status'));
    C(`js ${label} while typing: focus stays in the message, the status says it, the typing kept; a send without typing focuses the status`, r[0] === 'f-message' && r[1].length > 10 && r[2] === 'First. Still typing' && r2 && (label === 'success' ? r[3] === '' : r[3] === 'Test Name'), { focus: r[0], status: r[1], message: r[2], name: r[3], statusFocusedNext: r2 }); await ctx.close(); }
  // ---- (F1c) the footer's Privacy is never alone at the left of a line
  for (const w of [694, 695, 696, 768, 774, 775]) { const ctx = await b.newContext({ viewport: { width: w, height: 900 } }); await opened(ctx); const p = await ctx.newPage(); await p.goto(B + '/core/ember', { waitUntil: 'load' });
    const r = await p.evaluate(() => { const row = document.querySelector('.foot-small'), rr = row.getBoundingClientRect(); const items = [...row.children].map(e => { const b = e.getBoundingClientRect(); return { t: e.textContent.slice(0, 12), top: Math.round(b.top), left: Math.round(b.left - rr.left), right: Math.round(rr.right - b.right) }; });
      const pv = items[2], alone = !items.slice(0, 2).some(i => i.top === pv.top) && pv.left < 2; return { items, alone }; });
    C(`footer legal row at ${w}: Privacy not alone at the left`, !r.alone, r.items.map(i => `${i.t}@${i.top}/${i.left}`)); await ctx.close(); }
  // ---- (F1c) the contact topics: 2 + 2 where four in a row would wrap, one row where they fit, one column at 600 and below
  { const res = []; for (const w of [360, 600, 601, 640, 680, 681, 768, 901, 1024, 1100, 1180, 1181, 1440]) { const ctx = await b.newContext({ viewport: { width: w, height: 900 } }); const p = await ctx.newPage(); await p.goto(B + '/contact', { waitUntil: 'load' });
      const rows = await p.evaluate(() => { const t = [...document.querySelectorAll('.f-topic')].map(e => Math.round(e.getBoundingClientRect().top)); const u = [...new Set(t)]; return u.map(y => t.filter(x => x === y).length).join('+'); });
      const want = w <= 600 ? '1+1+1+1' : (w <= 680 || (w >= 901 && w <= 1180)) ? '2+2' : '4'; res.push([w, rows, want]); await ctx.close(); }
    C('contact topics: 2+2 at 601-680 and 901-1180, one row at 681-900 and 1181+, one column at 600 and below', res.every(([w, g, x]) => g === x), res.map(([w, g]) => `${w}:${g}`).join(' ')); }
  // ---- (F1c) an invalid field keeps its height: nothing below moves
  for (const dev of [DESK, PHONE]) { const ctx = await b.newContext(dev); await opened(ctx); const p = await ctx.newPage(); await p.goto(B + '/core/ember', { waitUntil: 'load' });
    const pos = () => p.evaluate(() => ['#f-name', '#f-email', '#f-message', '.mailform .btn', '.f-note'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round((r.top + scrollY) * 100) / 100, Math.round(r.height * 100) / 100]; }));
    const a = await pos(); await p.click('button[type="submit"]'); await sleep(200); const inv = await p.evaluate(() => [...document.querySelectorAll('[aria-invalid="true"]')].length); const b2 = await pos();
    C(`invalid fields keep their height (${dev === DESK ? 1440 : 390}): ${inv} marked, nothing below moves`, inv === 3 && JSON.stringify(a) === JSON.stringify(b2), { before: a, after: b2 }); await ctx.close(); }
  // ---- (F1c) text-wrap: balance on the lead changes no line count (against OLDPORT, the F1b build)
  if (process.env.OLDPORT) { const res = []; for (const [w, dev] of [[390, PHONE], [1440, DESK]]) for (const path of ['/core/ember', '/core/smoke', '/tropos/dust', '/', '/contact']) {
      const n = []; for (const port of [process.env.OLDPORT, PORT]) { const ctx = await b.newContext(dev); await opened(ctx); const p = await ctx.newPage(); await p.goto(`http://127.0.0.1:${port}${path}`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
        n.push(await p.evaluate(() => { const e = document.querySelector('.write-lead'); return Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight)); })); await ctx.close(); }
      res.push([`${w}${path}`, n[0], n[1]]); }
    C('the lead line counts, F1b vs F1c (balance)', res.every(([, a, b]) => a === b), res.map(([k, a, b]) => `${k} ${a}/${b}`).join(', ')); }
  // ---- (F1d) /contact sent with text but no topic: the radios stay 16 x 16, the topic rows and everything below stay put
  for (const w of [1440, 1024, 768, 390]) { const ctx = await b.newContext({ viewport: { width: w, height: 900 } }); await opened(ctx); const p = await ctx.newPage(); let n = 0; await p.route(API, r => { n++; r.fulfill(OK); });
    await p.goto(B + '/contact', { waitUntil: 'load' }); await p.fill('#f-name', 'Test Name'); await p.fill('#f-email', 'test@example.com'); await p.fill('#f-message', 'No topic chosen.');
    const pos = () => p.evaluate(() => ({ radios: [...document.querySelectorAll('.f-topic input')].map(e => { const r = e.getBoundingClientRect(); return `${Math.round(r.width * 100) / 100}x${Math.round(r.height * 100) / 100}`; }),
      rows: (() => { const t = [...document.querySelectorAll('.f-topic')].map(e => Math.round(e.getBoundingClientRect().top + scrollY)); return [...new Set(t)].map(y => t.filter(x => x === y).length).join('+'); })(),
      boxes: [...document.querySelectorAll('.f-topic')].map(e => Math.round(e.getBoundingClientRect().height * 100) / 100),
      below: ['#f-name', '#f-email', '#f-message', '.mailform .btn', '.f-note'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return Math.round((r.top + scrollY) * 100) / 100; }) }));
    const a = await pos(); await p.click('button[type="submit"]'); await sleep(250);
    const inv = await p.evaluate(() => [...document.querySelectorAll('.f-topic input[aria-invalid="true"]')].length); const z = await pos();
    C(`/contact at ${w}, sent with no topic: radios 16x16, rows ${z.rows}, nothing below moves, nothing sent`, n === 0 && inv === 4 && z.radios.every(r => r === '16x16') && JSON.stringify(a) === JSON.stringify(z), { invalidRadios: inv, before: a, after: z }); await ctx.close(); }
  // ---- layout
  for (const [dn, dev] of [['390', PHONE], ['1440', DESK]]) for (const path of ['/', '/contact', '/core/ember', '/core/fog', '/tropos/smoke', '/privacy', '/sent', '/404']) {
    const ctx = await b.newContext(dev); await opened(ctx); const p = await ctx.newPage(); await p.goto(B + path, { waitUntil: 'load' }); await sleep(200);
    const L = await p.evaluate(() => { const f = document.querySelector('form[data-form]'); const fw = f ? ['#f-name', '#f-email', '#f-message', '.mailform .btn'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }) : null;
      const fr = f && f.getBoundingClientRect(); return { sideways: document.documentElement.scrollWidth - innerWidth, fw, formW: fr && Math.round(fr.width), mainW: f && Math.round(f.parentElement.getBoundingClientRect().width), privacy: !!document.querySelector('footer a[href="/privacy"]') }; });
    const okL = L.sideways <= 0 && L.privacy && (!L.fw || (L.fw.every(([w, h]) => h >= 44) && (dn !== '390' || L.fw.every(([w]) => w === L.mainW))));
    C(`layout ${dn} ${path}: no sideways scroll, fields 44 px or taller${dn === '390' ? ', full width' : ''}, Privacy in the footer`, okL, L); await ctx.close(); }
  await b.close(); console.log(bad ? `FAIL ${bad}` : 'ALL OK'); process.exit(bad ? 1 : 0); })();
