m10-oracle: Chromium's own touch adjustment at rest on EARF product pages, and a JavaScript port of it
====================================================================================================
Folder: /tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e95/oracle
Chromium 158.0.8127.36 (Playwright 1.63, channel chromium), gate launch (e93/gate/m8c-critic/tools/real.js: back/forward
cache on, paint holding on), headless, phones at a real ratio of 2 (--force-device-scale-factor=2, deviceScaleFactor 2,
isMobile, hasTouch), earf-opened init script. Ports used: 8961 (M9 for probes), 8962 (oracle runs), 8963 (calibration
page). Every PID started is in pids.txt; all were stopped by PID at the end.

USAGE
-----
  node oracle.js --tree <site dir> --port <p> --emu <file that defines adj>[,<more files>] --out <json> [--quick]
                 [--sample sample.json] [--taps <earlier results.json>] [--only t12,t40] [--mode prevent|observe]
    Starts serve.py on --port (refuses a port in use), runs the taps, writes <json>, stops its server and browser.
    --mode  prevent (default) cancels click and mousedown at window capture; observe cancels nothing (pages then
            navigate or toggle: only for a single tap with --taps/--only).
    --emu   each file defines ONE function adj(x, y, w, h) -> Element|null (emu.js = the port, m9pick.js = M9's pick()).
            All ports are run on every tap, before the tap (the state Chromium adjusts in), with what the pointerdown
            will report: x, y = float32 of the CDP point, w = h = 2 x radius.
    --quick 78-tap subset (core + tropos, ice, 390x664, top/chips/mid, radii 6/12/20) for a fast check.
    --taps  replay the exact taps (page, viewport, scroll offset, point, radius) of an earlier results file;
            with --only, just those tap ids. Use it to run a new port, or a new tree, on identical inputs.
  /usr/bin/python3 -I analyze.py <results.json> [<summary.json>]      breakdowns, repro tables, examples
  node prevcheck.js --tree <site dir> --port <p> --from <results.json> --out <json> [--n 60]   recording-effect check
  node dbgtap.js --base http://127.0.0.1:<p> --page /core/ice --vp 390x664 --sy 158 --x 240 --y 17 --r 12
                 one tap with emu.js's hit list, candidates, scores and snap next to Chromium's click (needs a server)
  node calib1.js | calib2.js [doc] | calib3.js      calibration (needs: python3 serve.py calib/site 8963)

Per tap the oracle: loads the page directly (about:blank first: no view transition), waits for load, fonts, the LIGHT
twin picture, in-view pictures, 500 ms and a stable layout; scrolls (and puts the scroll back before every tap);
runs the ports; dispatches CDP touchStart (radiusX = radiusY = r, force 1), 30 ms, touchEnd; records the click's
composedPath()[0], its closest control (a[href],button,summary,label,input,select,textarea,[tabindex]) or 'none' (no
click or no control), the click's clientX/Y and offsetX/Y, and the pointerdown's x, y, width, height and target;
compares each port's element with Chromium's by identity in the page (exact) and by closest control (control level);
then waits for hover transitions to end. The click and mousedown are cancelled at window capture (preventDefault +
stopImmediatePropagation): no navigation, toggle, LIGHT switch or focus change, so a whole page's taps run in one load.
window is not a DOM node, so these listeners do not make anything "respond to tap" in Blink.
Control-level classes: agree; wrongCtl (port picks a control, Chromium another); extra (port a control, Chromium
none); missed (port none, Chromium a control).

FILES
-----
  oracle.js        the tool                  emu.js       the port (ONE self-contained function adj)
  m9pick.js        M9's pick() as adj        lib.js       launch, phone context, tap, recorder
  sample.json      the sample definition     analyze.py   breakdown of a results file
  prevcheck.js     recording-effect check    dbgtap.js    one tap with the port's internals
  calib1.js calib2.js calib3.js, calib/site/index.html     calibration (results in calibration.json, logs/calib*.log)
  res-m9-final.json      THE RESULTS: all taps on M9 (tree22), emu.js and m9pick.js      (summary-m9-final.json)
  res-m9-full1.json      first full run with port v1 (emu.v1.js)                         (summary-m9-full1.json)
  res-replay-fix*.json   replays of the taps v1/v2 got wrong, with v2/v3                 emu.v1.js, emu.v2.js
  res-quick1.json        first quick run                prevcheck.json   recording-effect check
  res-m9-full2-ABORTED-partial.json   a v2 run stopped by hand after 207 taps (superseded; kept for the record)
  logs/            run logs                  pids.txt     every process started, and how it was stopped

CALIBRATION (calibration.json)
------------------------------
  - pointerdown width/height = exactly 2 x radiusX / 2 x radiusY (CSS px). clientX/clientY = the CDP point as float32,
    NOT adjusted, although Chromium retargets the pointerdown to the adjusted node.
  - The rect Chromium adjusts with: per axis clamp(2 x radius, 20, 32) CSS px (20..32 DIP at ratio 2; radii <= 10
    reach 10 px, 10..16 reach r, >= 16 reach 16; radii 4/14 reach 10 sideways and 14 up: not a square). Centred on the
    point rounded to 1/64 device px; a control counts once the rect's edge passes its edge.
  - Hotspot: rounded half up to whole device px (0.5 CSS px). Click point: the hotspot if the winner contains it,
    else the centre of (winner's enclosing int rect x touch rect) in device px; then a point hit test.
  - Only inside the viewport: a point moved below the fold gets no click (pointerdown on html).
  - MouseEvent clientX/Y are floored, offsetX/Y rounded (both together give the half pixel).

THE PORT (emu.js, v3)
---------------------
  adj(x, y, w, h): the clamp, rect, hotspot and enclosing rects as above (float32/LayoutUnit rounding emulated).
  Hit list: Blink's rect-based list hit test emulated with document.elementsFromPoint stacks (top-most first) on a
  5x5 grid inside the rect plus points inside every element's and text's overlap with the rect, merged into one
  hit-test order (stack order, else reverse document order), stopped at the first node whose box holds the whole rect
  (inline boxes pixel-snapped as Blink does); texts via Range.getClientRects; parts outside the viewport from geometry
  and checkVisibility; glyphs that overflow their element (the lamp names' serif at line-height 1) checked with
  elementFromPoint, which reaches them where elementsFromPoint does not.
  Responders: mouse-focusable (a[href], button, main summary, form controls, [tabindex], editable), click/mouse
  listeners (details.menu and button.light from site.js; document when an inline script adds one, as M8D/M9's head
  does; window.__adjDocResponds overrides), :hover/:active subjects parsed from the live style sheets. Innermost
  responder wins (candidates whose responder is an ancestor of another responder are skipped). Score
  (1 - intersect/maxOverlap) + dist^2/(0.25 (w^2 + h^2)), strict improvement wins, ties (1e-6) keep the earlier unless
  the newcomer is its descendant, SnapTo as above, then a point hit test (elementFromPoint; in the last half pixel at
  the right/bottom edge, where elementFromPoint refuses, by geometry; outside the viewport: null = no click).
  Known limits (not met on these pages): pseudo-elements (::after arrows) are not candidates of their own (they only
  move the snap point inside the same control); non-rectilinear quads; positioned/z-index order is taken from stacks
  only where nodes share one; listeners added by script elsewhere must be listed in LISTEN.

RESULTS
-------
Sample (sample.json, seed 9501): core, hemisphere, tropos, mantle x ember, ice x 390x664, 390x844, 360x740 x scroll
top, chips row at the viewport top, mid (1.5 viewports), deep (3 viewports) x radius 3, 6, 10, 12, 16, 20; per cell 4
points uniform over the viewport + 4 points 0-24 px outside a random edge of a random visible control (fewer where no
control is in view); plus the M9 repros: heroTap (5 x 5 grid over the closed Menu links' boxes, x 140-340, page
y 125-325, at 390x664 scroll 158 and 390x844 scroll 0, radius 6/12/20, and 6 px above LIGHT) and gapTap (the smoke
chip's column, halfway between the chips row and the Order button and +-1 px, 390x664 and 390x844 at scroll 158,
all six radii). Total 5016 taps: 2304 uniform, 1320 edge (36% of the sampled taps), 1392 repro; 8 pages, 24 loads.
1000 s for the whole run. Two full runs (port v1 and v3) gave the same 5016 inputs and the same Chromium target and
click point on 5016 of 5016 taps (deterministic).

Chromium at rest (res-m9-final.json): 3500 none, 949 chip, 182 Order, 109 All specifications, 102 logo, 86 LIGHT,
71 Menu, 17 lamp names. 35 taps got no click (pointerdown on html): the adjustment moved the point below the fold (29
bottom-edge taps, a control just under the edge wins) or the tap was above the viewport (6 'aboveLight' repro taps on
Hemisphere at 390x664 scroll 158, where LIGHT is off screen: invalid repro points, harmless).

emu.js (v3) vs Chromium:  control level 5016/5016 agree (100%), exact element 5016/5016 (100%).
                          wrong-control 0, extra 0, missed 0. 2.6 ms median per call (max 22.6).
  heroTap 1080/1080 (Chromium: none 1050, LIGHT 30), aboveLight 24/24, gapTap 288/288.
  How it got there: v1 (emu.v1.js, res-m9-full1.json) had 5012/5016 control, 5005/5016 exact, 0 wrong, 0 extra,
  4 missed. Causes and fixes: (a) the lamp names' serif glyphs overflow their <b> box by 4 px (line-height 1); Blink's
  rect hit test and its point hit test reach the text there but elementsFromPoint does not (1 miss, t2199: Chromium
  goes to Dust); v2 adds texts whose own fragments meet the rect, checked with elementFromPoint. (b) elementFromPoint
  refuses points in the last half pixel at the right and bottom edge (it rounds the point to whole CSS px first),
  where Chromium still clicks (3 misses at 360x740, taps at y 739.69: the click lands at y 739.5, the viewport's last
  device-pixel row, on a chip that starts just above the bottom edge; 7 exact-only); v2 answers
  there by geometry. (c) v2 also answered below the fold, where Chromium gives no click (replay: 29 extra); v3 returns
  null outside the viewport. res-replay-fix3.json: v3 46/46 on all those taps (v2 17/46).

M9's pick() (m9pick.js) vs Chromium on the same taps: control level 3580/5016 (71.4%), exact 3201 (63.8%);
  wrong-control 72, extra 1265, missed 99.
  - Hidden Menu links (M9 finding 1): heroTap 0/1080; Chromium none 1050 / LIGHT 30, pick() a closed-Menu link on all
    1080 (/tropos, /mantle, /hemisphere, /core of the same colour, #contact). Over the whole sample 'none -> Menu
    link' 1210 extra and 'LIGHT -> Menu link' 50 wrong (e.g. t22 core/ember 390x664 top (289.4, 333.8) r10:
    Chromium LIGHT, pick() #contact; t165 6 px above LIGHT, scroll 158: Chromium LIGHT, pick() #contact).
  - Tie and reach rules (M9 finding 2): at the gap midpoint pick() takes the later element; Chromium does not:
    390x844 scroll 158, Hemisphere/Mantle r20: Chromium chip, pick() Order; Core r20: Chromium Order, pick() chip;
    390x664 scroll 158, Hemisphere/Mantle r12: Chromium no click (the Order button is under the fold), pick() Order;
    r20: Chromium chip, pick() Order. Overall 'chip -> Order' 16 and 'Order -> chip' 4 wrong, 'none -> Order' 25 extra.
  - Reach: pick() reaches w/2 = the raw radius; Chromium reaches clamp(radius, 10, 16). At radius 3 or 6 pick() misses
    controls Chromium takes: 99 missed (chip 42, All specifications 16, logo 14, Menu 13, Order 8, LIGHT 5, lamp
    name 1).
  (Logs: logs/tables-final.txt has the repro tables; summary-m9-final.json the breakdowns and examples.)

What remains: nothing measured on these 8 pages. Not covered by the sample, so not validated: pseudo-elements as
their own candidates (Blink can snap to an ::after inside a control: same control, maybe another click point),
rotated or skewed controls, z-index stacks where two candidates never share an elementsFromPoint stack (order falls
back to reverse document order, which only matters for exact ties), listeners added by script to other elements (list
them in LISTEN), :hover inside :is()/:not()/:has() (parsed approximately), pinch zoom or page zoom other than 1.
The oracle measures at rest: it does not reproduce the view transition, where every press goes to <html>.

RECORDING CHECK (prevcheck.json)
60 taps from res-m9-final.json, stratified by Chromium's control (All specifications 8, logo 8, chip 8, lamp names
8, LIGHT 7, Menu 7, Order 7, none 7; 390x664 and 390x844; radii 3-20), replayed one fresh page each with NO listener
of ours, judged by effect only (31 navigations incl. mailto and same-URL loads seen through CDP
Page.frameRequestedNavigation, 22 toggles of the Menu, All specifications or LIGHT, 7 nothing): 60/60 the same as the
recorded (prevented) run. So cancelling the click and mousedown at window capture does not change what Chromium
adjusts to; and window listeners are not DOM nodes, so they cannot make anything respond to tap.

NOTES
-----
- oracle.js's busy-port check was fixed after the runs (ss and netstat are not installed here; it now tries to
  connect). Nothing else in oracle.js changed after res-m9-final.json.
- probe1.js, probe2.js: the probes that found the lamp-name glyph overflow (elementFromPoint finds <b> above its box
  at y 691.5, elementsFromPoint does not).
- To check M10 the same way: node oracle.js --tree <M10 site> --port 8962 --emu emu.js,m9pick.js --out res-m10.json
  (new taps from the same seed on M10's layout), or add --taps res-m9-final.json to replay M9's exact taps on M10.
  If M10 adds listeners on elements other than document, details.menu and button.light, add them to LISTEN in emu.js.
