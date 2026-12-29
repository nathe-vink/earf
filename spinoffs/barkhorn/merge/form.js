
// (F1) the contact form: sent with fetch, so the visitor stays on the page. Without this script the form posts to
// Web3Forms and comes back to /sent. Success only when the answer is ok and says success: anything else (a 429, a
// network error, a timeout, success: false) keeps what was typed and says so. The provider's own text is never shown.
(() => {
  const SAY = { busy: 'Sending\u2026', sent: 'Sent. Thank you. We\u2019ll write back by email.',
    fail: 'That didn\u2019t go through. Your message is still here; please try again later.' };
  document.querySelectorAll('form[data-form]').forEach(f => {
    const st = f.querySelector('.f-status'), btn = f.querySelector('button[type="submit"]');
    let busy = false, edited = false;
    // someone still typing while it sends keeps their focus: the status line announces the result without taking it
    f.addEventListener('input', () => { if (busy) edited = true; });
    const say = (t, k) => { st.textContent = t; st.dataset.k = k; };
    // a field the browser refused is marked invalid until it is fixed (the browser itself says why)
    f.addEventListener('invalid', e => { const t = e.target; t.setAttribute('aria-invalid', 'true'); }, true);
    f.addEventListener('input', e => { const t = e.target; if (t.getAttribute('aria-invalid') && t.checkValidity()) {
      (t.type === 'radio' ? f.querySelectorAll(`input[name="${t.name}"]`) : [t]).forEach(x => x.removeAttribute('aria-invalid')); } });
    f.addEventListener('submit', async e => {
      e.preventDefault();
      if (busy) return;
      busy = true; edited = false; btn.setAttribute('aria-disabled', 'true'); say(SAY.busy, 'busy');
      const data = Object.fromEntries(new FormData(f));
      delete data.redirect;
      // what was sent, field by field: on success only a field that still holds it is cleared (typing during "Sending" stays)
      const typed = [...f.querySelectorAll('input[type="text"], input[type="email"], textarea')].map(x => [x, x.value]);
      const picked = [...f.querySelectorAll('input[type="radio"]')].map(x => [x, x.checked]);
      let ok = false, timer = 0;
      try {
        const opt = { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) };
        if (window.AbortSignal && AbortSignal.timeout) opt.signal = AbortSignal.timeout(15000);
        else if (window.AbortController) { const ac = new AbortController(); opt.signal = ac.signal; timer = setTimeout(() => ac.abort(), 15000); }   // iOS 15
        const r = await fetch(f.action, opt);
        const j = await r.json().catch(() => null);
        ok = r.ok && !!j && j.success === true;
      } catch (x) { ok = false; }
      clearTimeout(timer);
      busy = false; btn.removeAttribute('aria-disabled');
      if (ok) {
        typed.forEach(([x, v]) => { if (x.value === v) x.value = ''; });
        if (picked.every(([x, c]) => x.checked === c)) picked.forEach(([x]) => { x.checked = false; });
      }
      say(ok ? SAY.sent : SAY.fail, ok ? 'sent' : 'fail');
      if (!edited) st.focus();
    });
  });
})();
