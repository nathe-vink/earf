(function (d) {   // the opening's choice, made before anything paints: whether it plays, and by day or night (live's rules: home only, no fragment, once a session, not on phones or short screens, never under reduced motion)
  let seen = false; try { seen = !!sessionStorage.getItem('earf-opened'); } catch (e) {}
  if (location.pathname.replace(/index\.html$/, '') !== '/' || (window.__earfHash !== undefined ? window.__earfHash : location.hash) || seen || matchMedia('(max-width: 700px), (max-height: 500px)').matches
      || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  try { sessionStorage.setItem('earf-opened', '1'); } catch (e) {}
  d.classList.add('opening', 'intro');
  if (matchMedia('(prefers-color-scheme: dark)').matches) { d.classList.add('night');   // the browser's bar dark with the night ground, as live; gone again when the opening ends
    let m = document.querySelector('meta[name="theme-color"]');
    if (!m) { m = document.createElement('meta'); m.name = 'theme-color'; m.dataset.intro = ''; document.head.appendChild(m); }
    m.content = '#100F12'; }
})(document.documentElement)