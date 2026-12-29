
// (F1) the contact form: sent with fetch, so the visitor stays on the page. Without this script the form posts to
// Web3Forms and comes back to /sent. Success only when the answer is ok and says success: anything else (a 429, a
// network error, a timeout, success: false) keeps what was typed and says so. The provider's own text is never shown.
(() => {
  const SAY = { busy: 'Sending\u2026', sent: 'Sent. Thank you; we\u2019ll write back by email.',
    fail: 'That didn\u2019t go through. Your message is still here; please try again in a minute.' };
  document.querySelectorAll('form[data-form]').forEach(f => {
    const st = f.querySelector('.f-status'), btn = f.querySelector('button[type="submit"]');
    let busy = false;
    const say = (t, k) => { st.textContent = t; st.dataset.k = k; };
    // a field the browser refused is marked invalid until it is fixed (the browser itself says why)
    f.addEventListener('invalid', e => { const t = e.target; t.setAttribute('aria-invalid', 'true'); }, true);
    f.addEventListener('input', e => { const t = e.target; if (t.getAttribute('aria-invalid') && t.checkValidity()) {
      (t.type === 'radio' ? f.querySelectorAll(`input[name="${t.name}"]`) : [t]).forEach(x => x.removeAttribute('aria-invalid')); } });
    f.addEventListener('submit', async e => {
      e.preventDefault();
      if (busy) return;
      busy = true; btn.setAttribute('aria-disabled', 'true'); say(SAY.busy, 'busy');
      const data = Object.fromEntries(new FormData(f));
      delete data.redirect;
      let ok = false;
      try {
        const opt = { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) };
        if (window.AbortSignal && AbortSignal.timeout) opt.signal = AbortSignal.timeout(15000);
        const r = await fetch(f.action, opt);
        const j = await r.json().catch(() => null);
        ok = r.ok && !!j && j.success === true;
      } catch (x) { ok = false; }
      busy = false; btn.removeAttribute('aria-disabled');
      if (ok) {
        f.querySelectorAll('input[type="text"], input[type="email"], textarea').forEach(x => { x.value = ''; });
        f.querySelectorAll('input[type="radio"]').forEach(x => { x.checked = false; });
      }
      say(ok ? SAY.sent : SAY.fail, ok ? 'sent' : 'fail');
      st.focus();
    });
  });
})();
