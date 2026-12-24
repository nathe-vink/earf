(function () {   // the old single-page addresses go to the real pages, on load or on a hash change: every form live's route() answered (C7's table; the home's own sections stay)
  const PROD = { speaker: 'tropos', color: 'tropos', colour: 'tropos', tropos: 'tropos', hemisphere: 'hemisphere', dome: 'hemisphere',
    core: 'core', orb: 'core', mantle: 'mantle', turntable: 'mantle' };
  const NAMES = ['ember', 'dust', 'acid', 'poison', 'ice', 'haze', 'fog', 'smoke'];
  const KEY = { red: 'ember', orange: 'dust', amber: 'acid', green: 'poison', blue: 'ice', violet: 'haze', black: 'smoke' };
  const BARE = { tropos: '/tropos/ember', speaker: '/tropos/ember', atmosphere: '/tropos/ember', turn: '/tropos/ember', spec: '/tropos/ember',
    closer: '/tropos/ember', hemisphere: '/hemisphere/ember', dome: '/hemisphere/ember', core: '/core/ember', orb: '/core/ember',
    mantle: '/mantle/ember', turntable: '/mantle/ember', record: '/mantle/ember', speakers: '/#family', lighting: '/#family', lamps: '/#family',
    colours: '/#colors', top: '/' };
  window.__earfHash = location.hash;   // the fragment the address arrived with, for the opening's choice (it plays only without one)
  const legacy = () => {
    const h = location.hash.slice(1).toLowerCase().split('/')[0];
    if (location.pathname !== '/' || !h) return;
    const m = /^([a-z]+)-([a-z]+)$/.exec(h);
    if (m && PROD[m[1]]) { const c = NAMES.includes(m[2]) ? m[2] : KEY[m[2]];
      location.replace(c ? `/${PROD[m[1]]}/${c}` : `/${PROD[m[1]]}/ember`); return; }
    const to = BARE[h];
    if (to === '/') history.replaceState(null, '', '/');
    else if (to) location.replace(to);
  };
  legacy(); addEventListener('hashchange', legacy);
})();
