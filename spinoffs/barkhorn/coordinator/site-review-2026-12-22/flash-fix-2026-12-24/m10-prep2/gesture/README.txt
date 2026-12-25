gesture-path oracle: Chromium's touch adjustment on pages with NO pointer or touch listener (M7C), and a port of it
====================================================================================================================
Folder: /tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/e96/gesture
Chromium 158.0.8127.36 (Playwright 1.63, channel chromium), gate launch (e93/gate/m8c-critic/tools/real.js: back/forward
cache on, paint holding on), headless, phones at a real ratio of 2 (--force-device-scale-factor=2, deviceScaleFactor 2,
isMobile, hasTouch), earf-opened init script, taps by CDP Input.dispatchTouchEvent. Ports: 8981 (oracle runs), 8982
(probe), 8983 (calibration page), 8984 (M7C during calibration). Every PID started is in pids.txt, with how it ended.
The trees were only read (served by serve.py); nothing was written inside them.

WHAT CHROMIUM DOES (source, then measured)
------------------------------------------
With no pointer/touch listener on the page (and no CSS touch-action region under the finger), the touch sequence
never reaches the main thread (the browser's touch queue drops it, and the compositor would too), so no pointerdown
fires and nothing is adjusted at pointerdown. The GestureTap adjusts by itself, from the gesture's tap area:
  area   = a SQUARE whose side is the largest touch major seen before the up (touch major = 2 x max(radiusX, radiusY)),
           clamped by the gesture provider to at least min_gesture_bounds_length (Aura: 25 DIP; Android: 20) and at
           most max_gesture_bounds_length (Aura: none; Android: 32), then by Blink to 20..32 DIP per axis.
           Gate (Aura/Linux): reach = clamp(max(rx, ry), 12.5, 16) CSS px. Android: clamp(max(rx, ry), 10, 16).
  centre = the GestureTap's position = the touch-UP point (the last touchMove), rounded to 1/64 device px.
  then   = the same Blink code as the pointer path: rect hit test, NodeRespondsToTapGesture candidates, hybrid score,
           SnapTo, a point hit test at the adjusted point (no click when it is outside the viewport), and the click
           hit-tested at that point floored to whole device px.
The pointerdown path (any pointer listener, a touchstart/touchmove/touchend listener, or a touch-action region under
the touch) instead clamps width and height separately to 20..32 (clamp(2r, 20, 32)) and centres on the touch-down point.

Source (decoded copies in src-dl/<n>/*.txt, index in src-dl/index.txt; main unless noted; the 158.0.8127.36 tag copies
(20-26) are identical for the configuration files and touch_adjustment.cc, and have the same code for the rest):
  ui/events/gesture_detection/gesture_configuration.h (2): l.204 default_radius_ = 25; l.241 max_gesture_bounds_length_
     = 0; l.250 min_gesture_bounds_length_ = 0; l.247 max_touch_move_in_pixels_for_click_ = 15 (tap slop).
  gesture_configuration_aura.cc (3): l.56 set_min_gesture_bounds_length(default_radius()) (= 25; no max is set);
     l.15-19,53 double tap off except ChromeOS.
  gesture_configuration_android.cc (4): l.21-22 kMinGestureBoundsLengthDips = 20.f, kMaxGestureBoundsLengthDips = 32.f;
     l.52 set_max_gesture_bounds_length, l.61 set_min_gesture_bounds_length.
  gesture_provider.cc (5): l.157-170 on DOWN tap_down_point_ = (x, y), max_diameter_before_show_press_ = touch major;
     l.190-194 on MOVE (before show press or scroll) max_diameter_before_show_press_ = max(..., touch major);
     l.718-751 GetBoundingBox for ShowPress/Tap/TapUnconfirmed: diameter = max_diameter_before_show_press_ at
     tap_down_point_ (a square); l.76-92 ClampBoundingBox (min, then max, per side, about the centre); l.256-261 the
     clamp applies to finger/unknown tool types; l.575-590 OnSingleTapUp -> OnSingleTapImpl(e) (no double-tap wait when
     double tap is off); l.699-707 CreateGesture(details, event) takes event.GetX()/GetY() = the UP event.
  gesture_detector.cc (7): l.405-422 on UP, listener_->OnSingleTapUp(ev, ...) with ev = the up event; l.660-678 slop.
  ui/events/blink/blink_event_util.cc (16): l.386-394 kGestureTap: data.tap.width/height = the bounding box's width and
     height (only the size crosses; the position is the gesture's x, y: l.352, 535-541).
  content/browser/renderer_host/input/motion_event_web.cc (18): l.121-125 GetTouchMajor = 2 * max(radius_x, radius_y).
  content/browser/devtools/protocol/input_handler.cc (14): l.1784-1793 Input.dispatchTouchEvent -> DispatchWebTouchEvent
     (kSyntheticPointerActions is off by default: content_features.cc (17) l.1276); l.861-871 InjectTouchEvents ->
     TouchEmulator Enable(kInjectingTouchEvents, CURRENT_PLATFORM) = Aura's configuration on Linux.
  content/browser/renderer_host/input/touch_emulator_impl.cc (15): l.44-57 the platform config, with show-press and
     long-press timeouts set to Max for injected touches (so the max diameter covers the whole press).
  third_party/blink/renderer/core/input/event_handler.cc (8): l.2158-2225 HitTestResultForGestureEvent: l.2171-2173 the
     gesture reuses the touchstart's adjusted point only if GestureCorrespondsToAdjustedTouch (l.1877-1902: the
     GestureTapDown's unique_touch_event_id equals the id cached by the pointerdown adjustment AND the cached point
     lies inside the gesture's tap rect); otherwise l.2174-2181 hit_rect_size = GetHitTestRectForAdjustment(
     LayoutUnit(tap_area)), l.2192-2196 a rect centred on PhysicalOffset::FromPointFRound(PositionInRootFrame()),
     l.2202 ApplyTouchAdjustment, l.2212-2215 a point hit test at the adjusted point; l.1926-1929 hotspot =
     location.RoundedPoint(), touch_rect = location.ToEnclosingRect(); l.1860-1869 no adjustment for pen/eraser or
     an empty tap area. (158 tag (23): the same code at l.2074-2120.)
  third_party/blink/renderer/core/page/touch_adjustment.cc (e95/ref = 25): l.56-57 kMaxAdjustmentSizeDip 32,
     kMinAdjustmentSizeDip 20; l.586-606 GetHitTestRectForAdjustment: touch_area.ShrunkTo(32 x dsf / page scale)
     .ExpandedTo(20 x dsf / page scale).
  pointer_event_manager.cc (10): l.499-506 only a primary touch pointerdown is adjusted; l.535-588 per-axis
     width/height, centred on the pointer position, then CacheTouchAdjustmentResult (the pointer path).
  gesture_manager.cc (9): l.202-204 mouse events suppressed if the pointerdown was cancelled; l.247-248 and l.285-288
     the click's hit test at gfx::ToFlooredPoint(PositionInRootFrame()).
  Which listeners decide: event_handler_registry.cc (11) l.64-99 EventTypeToClass: scroll -> kScrollEvent; wheel,
     mousewheel -> wheel classes; touchend/touchcancel -> kTouchEndOrCancel; touchstart/touchmove ->
     kTouchStartOrMove; pointerrawupdate -> its own class; every other pointer* event -> kPointerEvent; anything else
     (click, mousedown, keydown, ...) is not tracked. l.296-326: kTouchStartOrMove is "blocking" for kTouchAction (CSS
     touch-action) or blocking touchstart/touchmove listeners and "passive" for passive ones or ANY pointer listener;
     kTouchEndOrCancel from touchend/touchcancel. web_frame_widget_impl.cc (12) l.2528-2544: has_touch_handlers =
     either class is not none -> SetHasTouchEventConsumers. components/input/passthrough_touch_event_queue.cc (19)
     l.221-223, 447-461: with no consumers the browser drops the whole sequence (kFilteredNoPageHandlers).
     input_handler_proxy.cc (13) l.1514-1561: a touch point in a touch-action/blocking-handler region goes to the main
     thread; l.1565-1589 otherwise passive properties send it non-blocking, blocking-only or none DROP it;
     l.1654-1659 a touchend/touchcancel listener turns that DROP into a non-blocking send.

Calibration (calib-g.js -> calib-g.json; logs/calib-*.log). Synthetic page calsite/ (one link #b at 100,300 60x30, no
script; a hit = location.hash '#b-hit', no listener at all) and M7C:
  - reach (11-step search, left and top edges, identical): r = 0, 0.5, 1..12, 12.25, 12.5 -> 12.5 (last hit 12.4922,
    first miss 12.5039); 12.75 -> 12.75; 13 -> 13; 14 -> 14; 15 -> 15; 15.5 -> 15.5; 16, 16.5, 17..20 -> 16. Strict
    (a control counts once the area's edge passes its edge).
  - non-square: 4/14, 14/4 -> 14 both ways; 3/12, 12/3 -> 12.5; 2/13, 13/2 -> 13; 6/15, 15/6 -> 15; 12/20, 20/12 -> 16.
    A square from max(rx, ry).
  - centre: touchStart, one touchMove of d (within slop), touchEnd: the reach measured from the DOWN point is 12.5 + d
    for d = +2, +4, +6, -2, -4, -6 (x) and +2, +4, +6, -3, -6 (y); r14 +-3 -> 17 / 11; out 5 px and back -> 12.5.
    Centred on the touch-up point. Contact growing during the press (touchMove of 1/16 px with a new radius): 3->14
    and 14->3 reach 14; 3->20 reach 16; 6->13 reach 13 (+1/16): the largest contact counts.
  - hotspot: inside B, tap x = 130 + f: f < 0.25 clicks at 130.0, 0.25 <= f < 0.75 at 130.5, f >= 0.75 at 131.0 (same
    for y): 2x rounded half up to whole device px. Outside B: 14 click points, each the centre of (B's int rect x the
    area's enclosing int rect) in device px (e.g. (95,315) r3 -> 103.5,315; (91,315) -> 101.5; (88,315) -> 100.0).
  - A/B (2 rounds, effect only, r3 left reach / 14x4 top reach): pointerdown, pointerup, touchstart passive, touchend,
    touchmove non-passive, CSS touch-action: manipulation on body -> 10.0 / 10.0 (pointer path); none, wheel passive,
    scroll, click, keydown, mousedown, touch-action on the target only (touch starting outside it) -> 12.5 / 14.0
    (gesture path).
  - M7C: CDP listener proof on 5 pages (window, document subtree, 391-403 elements each): no pointer or touch
    listener (window keydown, details.menu click, button.light click, img.sw-alt load/error only). LIGHT's top edge on
    /core/ice (390x664) and /core/ember (360x740), by effect (aria-pressed) and with a window click listener, the same
    both ways: r3 hit at 12.4375, miss at 12.5625; r14 hit 13.9375, miss 14.0625; 14/4 and 4/14 hit 13.5, miss 14.5;
    r20 hit 15.5, miss 16.5. Smoke chip's bottom edge on /tropos/ice by navigation: d 10.5 and 11.75 (r3, r6) open
    /tropos/smoke (the pointer path would give nothing at 10.5); 12.25+ the Order button (mailto), nearer.

USAGE
-----
  node oracle-g.js --tree <site dir> --port <p> --emu <file>[,<file>...] --out <json> [--sample sample-g.json]
                   [--repro <results.json>] [--taps <results.json> [--only t1,t2]] [--pages /core/ice@390x664,...]
                   [--quick] [--mode prevent|observe] [--rec gesture|pointer] [--label <name>]
    Starts serve.py on --port (refuses a port in use), runs the taps, writes <json>, stops its server and browser.
    --emu     files defining adjG(x, y, w, h, opts) (emu-g.js) or adj(x, y, w, h) (emu.js); all are run before each
              tap with what a pointerdown would report: x, y = float32 of the CDP point, w = 2 radiusX, h = 2 radiusY.
    --sample  strata (default sample-g.json: 4 pieces x ember/ice x 390x664, 390x844, 360x740 x top/chips/mid/deep x
              radii 3, 6, 10, 12, 14, 16, 20 and 4/14, 14/4 x 2 uniform + 2 edge points; seed 9501).
    --repro   add the repro taps (heroTap, aboveLight, gapTap) of an earlier results file, replayed exactly.
    --taps    replay exactly the taps of an earlier results file (all, or --only ids), e.g. to test a new port.
    --rec     gesture (default): window click + mousedown capture listeners only (no path switch: A/B above);
              pointer: also the old window pointerdown listener (Chromium then takes the pointerdown path).
    --mode    prevent (default) cancels click and mousedown at window capture: no navigation, toggle or focus;
              observe cancels nothing (only for single taps with --taps/--only).
    Each page load is checked with CDP DOMDebugger.getEventListeners on window, the document subtree and every element,
    before and after its taps (meta.proofs; a WARNING line if any pointer*/touch* listener is found).
    Full set as run here: bash run-full.sh <n>  (M7C then M9, --repro e95/oracle/res-m9-final.json, port 8981).
    To gate M10 the same way (S = the scratchpad, E = this folder):
      node $E/oracle-g.js --tree <M10 site> --port 8981 --emu <M10's re-aim as adj/adjG>,$E/emu-g.js \
           --repro $S/e95/oracle/res-m9-final.json --out res-m10-gesture.json        (new taps, same seed and strata)
      node $E/oracle-g.js --tree <M10 site> --port 8981 --emu <...>,$E/emu-g.js --taps $E/res-m7c-run1.json \
           --out res-m10-on-m7c-taps.json                                            (M7C's exact 4110 taps)
      Require: meta.proofs with 0 pointer/touch listeners at rest, and 0 wrong-control / extra / missed for the
      re-aim against Chromium. Chromium on M10 at rest must also equal res-m7c-run1.json control for control.
  /usr/bin/python3 -I analyze-g.py --runs <a.json>[,<b.json>] [--again <a2.json>,<b2.json>] [--pointer <e95 res.json>]
                                   [--out summary.json]
    breakdowns per port (exact, control-only, wrong-control, extra, missed; by shape, kind, tree), Chromium's
    controls, listener proofs, determinism against --again, and pointer-path vs gesture-path Chromium on equal taps.
  node effect-g.js --tree <site dir> --port <p> --from <results.json> --out <json> [--n 60]
    a stratified sample replayed on fresh pages with NO listener of ours, judged by effect (navigation incl. mailto
    and same-URL loads, #contact jumps, Menu / All specifications toggles, LIGHT aria-pressed).
  node calib-g.js [reach,shape,move,hot,ab,m7c]     the calibration (ports 8983, 8984)
  node calcheck-g.js                                  adjG against every calibration measurement (no taps)

  emu-g.js: ONE self-contained function, paste it into a page:
    adjG(x, y, w, h, opts) -> Element | null
      x, y, w, h  what a pointerdown listener sees: clientX, clientY, width, height (width/height = 2 x the radii)
      opts.min    gesture minimum length in DIP: default 25 (Aura: Linux, Windows, ChromeOS; the gate); Android 20
      opts.max    gesture maximum length in DIP: default 0 = none (Aura); Android 32
      opts.android  true = { min: 20, max: 32 }
      opts.upX, opts.upY  the touch-up point (pointerup clientX/Y) when the finger moved before lifting; default x, y
      opts.major  the largest contact diameter seen before the up (max of width/height over pointerdown and
                  pointermoves); default max(w, h)
      opts.pointerType 'mouse' | 'pen' -> no adjustment (elementFromPoint)
    Returns the element the tap's click targets, or null when Chromium gives no click (adjusted point outside the
    viewport). The click's control is result.closest('a[href],button,summary,...'). About 3 ms a call.
    Example (a re-aim that fires at pointerup):
      let down = null;
      addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && e.isPrimary) down = { x: e.clientX, y: e.clientY, major: Math.max(e.width, e.height) }; }, true);
      addEventListener('pointermove', e => { if (down && e.isPrimary) down.major = Math.max(down.major, e.width, e.height); }, true);
      addEventListener('pointerup', e => { if (!down) return; const el = adjG(down.x, down.y, down.major, down.major, { upX: e.clientX, upY: e.clientY, major: down.major }); down = null; /* click el */ }, true);
    Page knowledge as in emu.js: listeners on elements other than document, details.menu and button.light must be
    added to LISTEN; window.__adjDocResponds overrides the document-listener detection.

RESULTS
-------
Full set (sample-g.json strata + the 1392 repro taps of e95/oracle/res-m9-final.json), on M7C (tree17) and on M9
(tree22) at rest, run twice (run-full.sh 1 and 2; emu-g.js = emu-g.v2.js in both): 8220 taps per run, 4110 per tree
(1728 uniform, 990 edge = 36.4% of the sampled points, 1080 heroTap, 24 aboveLight, 288 gapTap), 24 page loads per tree,
about 9 minutes per tree. Files: res-m7c-run1.json, res-m9-run1.json, res-m7c-run2.json, res-m9-run2.json;
summary-final.json (analyze-g.py), logs/run1.log, logs/run2.log.
  Listener proof (CDP, every load, before and after its taps; window, document subtree and each element on its own:
    9519 element checks per run on M7C, 9591 on M9): 0 pointer or touch listeners, 96 loads of 96. M7C: window keydown,
    details.menu click, button.light click, img.sw-alt load/error. M9 at rest adds document click (its head script) and
    window pageshow, pageswap, pagereveal, unhandledrejection; no pointer*/touch* listener.
  Chromium (gesture path), both trees: none 5530, chip 1652, Order 392, All specifications 178, LIGHT 168, logo 138,
    Menu 132, lamp names 30; no click on 117 taps (gapTap at 390x664 96, aboveLight above the viewport 12, bottom-edge
    sampled taps 9: the adjusted point is below the fold).
  emu-g.js vs Chromium: run 1 8220/8220 exact element (0 wrong-control, 0 extra, 0 missed, 0 control-only); run 2
    8220/8220 the same. All 9 contact shapes and all strata. Median 2.9 ms a call (max 19.7).
  emu.js (pointerdown path) vs gesture-path Chromium (to size the difference): control 7880/8220 (95.86%), exact 7789
    (94.76%); wrong-control 12, extra 6, missed 322. By contact: r3 102 missed of 700, r6 94 of 1436, r10 88 of 700,
    r12 12 missed + 12 wrong + 4 extra of 1436, 4/14 10 missed of 604, 14/4 16 missed + 2 extra of 604, r14, r16, r20 0.
    Sampled taps alone: 74 missed + 2 extra of 5436 (1.4%); the rest are gap repro taps. Missed = Chromium clicks a
    control 10-12.5 px away (or within 14 px vertically for 14/4) that the pointer rule does not reach: chip 190,
    Order 98, Menu 14, All specifications 10, logo 6, LIGHT 4.
  Pointer-path vs gesture-path Chromium on identical taps (M9: e95's res-m9-final.json, recorded WITH a window
    pointerdown listener, against this run without): 2919 taps in common, 149 change control (5.1%): none->chip 92,
    none->Order 43, Order->chip 4, chip->Order 2, chip->none 2, none->Menu 2, none->LIGHT 2, none->logo 1,
    none->All specifications 1. By kind: uniform 7/1152, edge 10/375, gapTap 132/288, heroTap 0/1080, aboveLight 0/24.
  Repro taps, gesture path (both trees alike): heroTap 1080: none 1050, LIGHT 30 (as on the pointer path: no hidden
    Menu link is ever a candidate); aboveLight 24: LIGHT 18, no click 6; gapTap 288: chip 168, Order 72, no click 48
    (pointer path recorded: none 144, chip 80, Order 38, no click 26). The chips row and the Order button are 24 px
    apart, so in the gesture path every radius reaches both and the result no longer depends on the radius:
    Hemisphere/Mantle/Tropos the smoke chip, Core at 390x664 no click (the Order button below the fold wins), Core at
    390x844 Order; +1 px goes to Order (no click at 390x664 except Tropos), -1 px to the chip.
  M7C vs M9 at rest: the same 4110 inputs; the same control on 4110/4110; the same element and click point on 2974.
    M9's document click listener makes the document a tap responder, so where no control is in reach Chromium still
    snaps the click point to the nearest element on M9 (not on M7C). The control never changes.
  Determinism: run 2 against run 1: 8220/8220 identical inputs, the same target and the same click point
    (clientX/Y, offsetX/Y) on 8220/8220.
  Recording check (effect-g.js -> effect-m7c.json, effect-m9.json): 60 + 40 taps stratified by Chromium's control,
    replayed on fresh pages with NO listener of ours (CDP proof: 0 pointer/touch listeners on all 100): 100/100 the
    same effect as the recorded run: 46 navigations (10 mailto, 2 same-URL loads), 34 toggles (Menu, All
    specifications, LIGHT), 20 no effect. No #contact jump occurred, so jumps were not exercised: of the three
    #contact links on a product page, the header's is hidden at phone widths, the Menu's is closed, and the footer's
    was never in view (the deepest offset sampled is 3 viewports; Chromium hit no footer control in 8220 taps).
  Calibration check (calcheck-g.js -> calcheck-g.json): adjG reproduces 103/103 calibration measurements: 27 reach
    boundaries (left and top), 10 non-square contacts, 18 moved or size-changing taps (opts.upX/upY, opts.major), 48
    click points and targets. With opts.android it gives reach 10 for r <= 10, r for 10..16, 16 above (source only).
  Browser identity in the gate's contexts: navigator.userAgent "... X11; Linux x86_64 ... HeadlessChrome/158.0.0.0",
    userAgentData.platform "Linux", mobile false (isMobile does not change it), devicePixelRatio 2, maxTouchPoints 1.

Version history: emu-g.v1.js changed only the rect and the centre (up point). In a 90-tap bench (res-bench.json) it
had 1 exact-only miss: t80, no control in reach, Chromium clicked <b> at the device point floored to (313, 325) CSS
while v1 hit-tested the raw point (313.125, 325.3125) -> div.figure. emu-g.v2.js (= emu-g.js) hit-tests the floored
device point when nothing qualifies (gesture_manager.cc l.247-248, 285-288). Both full runs used v2 (the same tap is
t98 in res-m7c-run1.json: v2 <b>, emu.js div.figure).

NOT TESTED / LIMITS
-------------------
  - Real phones and other builds: only headless Linux Chromium 158 (Aura configuration, minimum 25). Android's 20..32
    is from source only; iOS Safari is WebKit, a different algorithm. No headed run, no Windows or ChromeOS.
  - Real touchscreens on Aura: show press fires after 150 ms (show_press_delay_in_ms_), after which contact sizes no
    longer count; CDP-injected touches never get a show press before the up (timeout Max), so here the largest contact
    of the whole press counts.
  - Moves beyond the slop (15 DIP on Aura: a scroll, no tap), long presses (injected touches never long-press),
    double taps, two-finger taps, pen or stylus, pinch or page zoom, rotated contacts (rotationAngle 0 only),
    fractional scroll offsets.
  - Field trials: Playwright passes --disable-field-trial-config. Chrome's SkipTouchEventFilter experiment with
    skip_filtering_process = browser_and_renderer (input_handler_proxy.cc l.329-345, 1591-1599) would send the
    touchstart to the main thread even with no listener, which gives the pointerdown path. Not tested.
  - CSS touch-action: synthetic page only (on body: pointer path; on the target only with the touch starting outside
    it: gesture path). A touch starting inside a touch-action element next to another control was not tested.
  - The fade itself (view transition) and M10: not tested; the oracle measures pages at rest.
  - emu.js's known limits carry over (pseudo-elements as their own candidates, listeners added by script on other
    elements, approximate :hover parsing, non-rectilinear boxes); none was met on these pages.

FILES
-----
  oracle-g.js   the oracle (gesture mode)        emu-g.js     the port (adjG; = emu-g.v2.js)
  lib-g.js      launch, phone context, tap (with touchMoves), CDP listener proof, server start/stop
  sample-g.json strata                           analyze-g.py breakdowns, determinism, pointer-vs-gesture
  effect-g.js   recording check by effect        calib-g.js   calibration (calsite/ page)   calcheck-g.js adjG vs it
  run-full.sh   one full set (M7C then M9)       run-after.sh effect checks + calcheck after run 2
  calib-g.json, calcheck-g.json, effect-m7c.json, effect-m9.json, summary-final.json, res-*-run{1,2}.json
  res-bench.json, res-quick-m7c.json   early checks (emu-g v1)       emu-g.v1.js, emu-g.run2-start.js (= v2)
  src-dl/<n>/   downloaded sources (raw.b64 + decoded .txt), index.txt    tools/  reader, decoder, fetch, probe
  logs/         every run's console log          pids.txt     every process started and how it ended

NOTES
-----
  - Tool changes after the full runs: only oracle-g.js's header comment (the --pages line) and calcheck-g.js (it also
    records navigator.userAgent). emu-g.js has not changed since 14:06 UTC (both runs started after it).
  - Two early starts of run 1 were stopped by hand (logged in pids.txt): the first because settle() waited 6 s per
    scroll on a lazy picture that is never rendered (img/rc/core-row.webp; settle now ignores unrendered pictures), the
    second to raise the edge points from 1 to 2 per cell (a third of the sampled points). Their partial results were
    not kept.
  - Long presses: gesture_configuration.h l.229 long_press_time_in_ms_ = 500 (a press held that long is not a tap on
    real touch); not measured, since injected touches never long-press.
