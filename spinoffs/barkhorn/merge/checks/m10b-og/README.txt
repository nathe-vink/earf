M10b ta() against Chromium's own gesture-path tap, with the coordinator's oracle (oracle-g.js, emu-g.js, sample-g.json,
analyze-g.py, res-m7c-run1.json.gz: branch r46-owner-notes, spinoffs/barkhorn/coordinator/site-review-2026-12-22/
flash-fix-2026-12-24/m10-prep2/gesture/). Here: lib-g.js adapted to this container (the gate's launch re-created inline:
channel chromium, back/forward cache on; the server is ../srv.cjs-style node static server), and emu-ta.js, which wraps
the page's own ta() as adjG. Run (from a copy of the gesture folder with these two files):
  node oracle-g.js --tree <M10b site> --port 8981 --emu emu-ta.js,emu-g.js --taps res-m7c-run1.json --out res.json
Result (res-m10b-on-m7c-taps.json.gz), M7C's exact 4110 taps on M10b at rest:
  ta() = Chromium control 4110/4110 (0 wrong, 0 extra, 0 missed), element 4101 (the 9 others are non-control taps
  where M10b's document click listener changes Chromium's snap; ta() emulates M7C, whose element it gives 4110/4110);
  Chromium on M10b = Chromium on M7C control for control 4110/4110; 0 pointer/touch listeners on all 24 loads.
