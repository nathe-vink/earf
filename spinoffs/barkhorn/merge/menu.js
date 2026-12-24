
// (batch M2) The phone menu closes when a link in it is chosen, and on Escape, as live's does.
(() => {
  document.querySelectorAll('details.menu').forEach(d => d.addEventListener('click', e => { if (e.target.closest('a')) d.open = false; }));
  addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    document.querySelectorAll('details.menu[open]').forEach(d => { d.open = false; d.querySelector('summary').focus(); });
  });
})();
