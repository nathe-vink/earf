export const meta = {
  name: 'earf-k1h-gate',
  description: 'Focused re-gate of EARF K1h (keep-place without the fade; the first paint held for the whole HTML away from the top, M7C behaviour at the top and wherever the browser cannot hold the first paint): tall-window and stall frames with OS-level input, code deltas including the guard, rest deltas in parallel, then a critic',
  phases: [
    { title: 'Check', detail: 'tall-window, stall and double-activation frames (X11 input), code deltas, rest deltas (parallel)' },
    { title: 'Critic', detail: 'adversarial review and GO/NO-GO' },
  ],
}

const S = args.S
const NEW = args.NEW
const K1G = `${S}/gate/tree32/spinoffs/barkhorn/site`
const K1F = `${S}/gate/tree31/spinoffs/barkhorn/site`
const K1D = `${S}/gate/tree29/spinoffs/barkhorn/site`
const M8D = `${S}/gate/tree21/spinoffs/barkhorn/site`
const M7C = `${S}/gate/tree17/spinoffs/barkhorn/site`
const LIVE = `${S}/gate/tree16/spinoffs/barkhorn/site`
const REC = '/home/user/earmilk-site/spinoffs/barkhorn/coordinator/site-review-2026-12-22/flash-fix-2026-12-24/k1'

const COMMON = `
You are checking a static website build for EARF (a small design brand's site). You only look and measure; you change nothing.
- Never edit, commit or push anything in any git repository, and never edit the site trees below. Write only inside your own evidence folder. Read-only use of /home/user/earmilk-site is allowed (git show / cat); never checkout, commit or write there.
- Start servers and displays only on the ports and display given to you; record every PID in <your folder>/pids.txt and stop each one by PID when done. Never stop a process you did not start. Never write files outside your evidence folder (no stray files in /home/user/super-hot).
- Local copies only: never load any vercel.app or earf.world URL.
- Serve a tree with: python3 ${S}/serve.py <site_dir> <port> (mimics vercel.json). For held or trickled HTML use the K1d critic's server ${S}/e98/gate/k1d-critic/tools/srv.py (read its header: per-port control file with "cuts" such as ["endtag:about-h", 2000] or ["after:<literal>", ms], "lat", "bps", "once").
- Playwright and Chromium are pre-installed (require('playwright')); never run "playwright install". /usr/bin/python3 -I for analysis; ffmpeg, Xvfb and xdotool are installed. 4 cores: one browser at a time; wait while the 1-minute load is above 3 (frame recordings: above 2.5), and log it.
- REAL-CHROME SETUP: ${S}/e93/gate/m8c-critic/tools/real.js launchOpts({headed, display, extraArgs}) (back/forward cache ON, paint holding ON, no --allow-pre-commit-input). Phones: --force-device-scale-factor=2 plus deviceScaleFactor 2. Init script in every context: sessionStorage.setItem('earf-opened','1').
- INPUT RULE: for every FRAME check (dark, half-built, position frames) use OS-level input: xdotool on the Xvfb display for pointer moves, clicks and keys. DevTools input (CDP Input.dispatchMouseEvent / dispatchKeyEvent) sent during the commit reaches the render-blocked new page and is handled in its first frame, which makes 2-4 dark frames real users never see (K1d critic: CDP glide 26/26 vs M7C 3/26; X11 0/30 vs 0/30). Phone taps can only be CDP touch here; send taps without moves. X11 phone-size runs may use hasTouch without isMobile (isMobile stops the mouse events the calibration needs); logic checks may use isMobile and CDP input. Where you compare presses or taps, use raw input only (no Playwright mouse or locators, whose injected script adds listeners) and prove with CDP DOMDebugger.getEventListeners that no pointer/touch listener exists.

THE TREES:
- NEW = K1h (candidate): ${NEW}
- K1G = the previous step (identical to K1h in Chromium apart from the guard; not gated): ${K1G}
- K1F = the step before, gated (NO-GO on tall windows); your control for the tall-window failure: ${K1F}
- K1D = the candidate before that, gated (NO-GO on the 4 s stall): ${K1D}
- M7C = the base with no keep (a colour switch lands at the top): ${M7C}
- LIVE = M7b, what earf.world serves now: ${LIVE}
- M8D = the reference for pixels at rest: ${M8D}
Heads: ${args.heads}

WHAT K1h IS: keep the reader's place on a colour switch (chip click, tap or Enter between colours of the same piece), with NO fade and no press interception. Read the head script (line 8) in ${NEW}/core/ice.html and the lane's claims ${S}/e99/claims-k1h.txt and claims-k1g.txt (earlier steps: claims-k1e.txt and claims-k1f.txt in ${S}/e99, claims-k1b/c/d.txt in ${S}/e98). In short:
- THE GUARD (new in K1h), two parts, so the keep runs only where the browser really holds the first paint: (1) API gate in pageswap: hold = 'blocking' in HTMLLinkElement.prototype && a link element's blocking.supports('render') (inside try/catch); if false, pageswap drops the record and the switch behaves exactly as M7C (the live site): no inserted link, no keep, no chip focus. (Chromium 158 answers false to relList.supports('expect') although it honours rel=expect, so that call cannot be the test.) (2) Behaviour check at pagereveal for a keep away from the top: if the inserted link is still attached while document.readyState is 'loading', the browser revealed the page without honouring the hold, so there is no keep and no focus and the record is dropped (M7C behaviour). Reason: Safari has pageswap/pagereveal with activation since 18.2 and the Navigation API since 26.2 but has not shipped <link rel=expect> or blocking=render, so there the keep would run with no first-paint hold (the K1b half-built failure). No WebKit or Firefox is available here; both off paths are tested in Chromium by disabling the hold.
- At pageswap the old page records the chip click (time, target, the chips' viewport top c, keyboard flag k) and z = 1 when it was at the very top (scrollY < 1).
- New page head, on a fresh keep record (chip click on the same piece, under 10 s, push or same-address replace, not a reload or traverse): if z is 0 it inserts <link rel="expect" href="#earf-parsed" blocking="render">. No element has that id, so the first paint waits until the WHOLE HTML is parsed. The link is removed when document.readyState leaves 'loading', and a deadline at the navigation entry's responseStart + 3 s removes it and drops the keep if the page has not been revealed by then and is still loading, so the page then reveals at its top exactly as M7C does (Chromium drops a held old page at about 4 s and shows a dark screen; the deadline prevents that). If z is 1: no inserted link and no keep() (exactly M7C), but a keyboard switch still focuses the current chip.
- pagereveal: keep() pins the chips at c (scrollTo, overflow-anchor none, min-height while loading, ResizeObserver pin until load and fonts, released by wheel/keydown/mousedown/click/scroll/zoom); a keyboard switch focuses the current chip with preventScroll.
- Following the current chip again (Enter twice, double-click, double-tap: a same-address 'replace') keeps the place; a real reload stays a reload.
- The static <link rel="expect" href="#about-h" blocking="render"> on every product page is unchanged (its own 4 s exposure with a stall before #about-h is pre-existing and identical in M7C).
Chromium 158 satisfies an expect link when its target element is INSERTED (confirmed in the K1f gate). K1g/K1h no longer target a heading on a keep away from the top, so that no longer matters for it.

WHY K1g/K1h: the K1f gate (returns in ${REC}/gate-k1f-result.json; evidence in ${S}/e99/gate/k1f-frames, k1f-code, k1f-rest, k1f-critic) found that K1f's target heading was picked from the OLD page's layout. Ember's About section is 424-720 px longer than the other colours' at 1280 wide (the markup between the chips and #about-h also differs per colour), so after an Ember-to-other switch on a tall window the target was inside the new view and the first paint showed unparsed content: 268 half-built frames at 1280x1700 Hemisphere ember>dust with a stall inside #specs-h, 1 half-built first frame in 3/3 plain slow-line runs; also 1280x1300, 1024x1300, 820x1100. K1F (and K1D) still do this and are your control. The K1f critic found more cases: any Tropos colour to Fog or Smoke, and 800x1280, 768x1024, 1024x1366, 1080x1920 (its evidence: ${S}/e99/gate/k1f-critic, including tools/risk.py and its layout probe). Everything else in the K1f gate passed: the K1d dark screen fixed in every stall case (deadline 3000-3008 ms after responseStart, its top view equal to M7C's pixel for pixel), double activation kept, X11 glide dark frames 0 vs 0, keep place, Stop, keyboard, listeners, errors, files, rest, first visits. Read the K1f critic's return in that JSON for anything else it found.
`

const CHECKER_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'fail'] },
    summary: { type: 'string' },
    checks: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string', enum: ['pass', 'fail', 'note'] }, detail: { type: 'string' } }, required: ['name', 'result', 'detail'] } },
    issues: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['blocker', 'should_fix', 'note'] }, detail: { type: 'string' }, evidence: { type: 'string' } }, required: ['severity', 'detail'] } },
    evidence_dir: { type: 'string' },
  },
  required: ['verdict', 'summary', 'checks', 'issues', 'evidence_dir'],
}

const FRAMES = `${COMMON}
YOUR JOB (checker "k1h-frames"): real frames, cache ON, headed, 60 fps x11grab (ffprobe every recording; re-record gapped runs). Ports 8961-8964, Xvfb :961 (start it yourself, large enough for the tall windows). Evidence folder: ${S}/e99/gate/k1h-frames (create it). Copy and adapt ${S}/e99/gate/k1f-frames/tools and ${S}/e99/gate/k1f-critic/tools (they found the tall-window failure; reuse their probes and analysis, including the row-band check for cut-short text) and ${S}/e98/gate/k1d-critic/tools. Interleave NEW, K1F and M7C run by run where compared; keep per-run metric JSON, every flagged video plus 2 others per variant; stay under 2 GB. A dark frame = the whole viewport flat at the page background (#121114); a half-built frame = any frame between the old page and the new page at rest that differs from the page at rest in view (apart from the hero's LIGHT button, which the deferred script adds) — classify carefully, including a cut-short heading.
A. TALL WINDOWS (the K1f failure): 1280x1700 Hemisphere ember>dust with the chips near the top and 10% down; 1280x1300 and 1024x1300 Hemisphere ember>dust with the chips near the top; 820x1100 and 800x1280 Core ember>ice; 1280x1700 Mantle ember>acid; 1280x1700 Tropos acid>fog; 768x1024 and 1024x1366 Hemisphere ember>dust. Each with a stall inside #specs-h (after "02 &nbsp;Spec") of 4.5 s, a stall right after </h2> of #specs-h of 4.5 s, and a plain slow line (HTML trickling at 150 ms / 1.6 Mbps, pictures cached; 3 runs). NEW must show 0 half-built and 0 dark frames (the complete page at the kept place, or the top view at the deadline); K1F is the control (it should fail).
A2. A WIDE SWEEP with the slow line (1 run each, NEW only unless flagged): every piece, Ember to each other colour and one other colour to Ember, plus Tropos to Fog and Smoke, at 1280x1700, 1280x1300, 1024x1300, 820x1100, 800x1280, 768x1024, 1080x1920, 1440x900, 1920x1200 and a phone 390x844, with the chips near the top and at the deepest place with the chips in view. Any half-built or dark frame is a fail.
B. STALLS: right after #about-h of 2, 3.5, 4.5 and 6 s (desktop Core ice>smoke at 300; phone Tropos ember>dust with the chips 40% down); before #about-h of 6 s (must equal M7C, pre-existing). For each: dark frames, reveal time after responseStart, where it lands, the old-page hold. 0 dark frames wherever M7C shows content; a stall long enough must give the top view at about 3 s after responseStart.
C. TOP-OF-PAGE SWITCHES (old page at scrollY 0; z = 1): desktop 1280x720 and phone 390x844 (at 390x664 the chips are below the window at scrollY 0), warm and with a 2 s stall after #about-h, 3 runs each, NEW and M7C: frames and reveal times equal to M7C, no inserted link, scrollY 0 at rest.
D. DOUBLE ACTIVATION: Enter twice (xdotool) at 60/300/1500 ms, X11 double-click at 250 ms, phone CDP double-tap at 250 ms, from a mid-page place and from the top: ends at the kept place (or at the top from the top), 0 dark and 0 half-built frames.
E. K1d's passes again, short form, X11 input: slow line desktop at 300 and phone at 40% (6 runs): complete first frame at the place; 2 s pause after #about-h (4 runs); warm switches on a fast server (12 runs): first new frame complete at the place; cold loads at 1.6 Mbps (4 runs): chips at the place through load and fonts, pictures within the bar; back/forward restore (4 runs): 0 frames elsewhere.
F. DARK FRAMES WITH OS INPUT: X11 pointer glide through the click (moves every 8-16 ms), 10 runs each NEW and M7C on the slow line and 12 each on the fast server, all at a 1-minute load of 1.5 or less (wait for it, log it).
Aim to finish within about 85 minutes. verdict "fail" on any half-built or dark frame at the kept place, any dark frame where M7C shows content, any frame at another position, top-of-page switches that differ from M7C, a double activation that does not end at the right place, or X11 dark frames more often than M7C. Report old-page hold times as notes.`

const CODE = `${COMMON}
YOUR JOB (checker "k1h-code"): the code deltas, cache ON. Ports 8965-8968, Xvfb :965 if you need headed runs. Evidence folder: ${S}/e99/gate/k1h-code (create it). Copy and adapt ${S}/e99/gate/k1f-code and ${S}/e99/gate/k1f-critic tools and the stall server. CDP input is allowed here (logic, not frames).
A. Read the K1h script diff against K1G and K1F line by line (and against K1D) and reason about every path: the guard, the z flag, the always-absent #earf-parsed target, the deadline, the removal on readystatechange, the same-page keep, the keyboard focus with and without z.
B. THE KEY INVARIANT: on every chip arrival that keeps (z 0), at pagereveal document.readyState is not 'loading' (the whole HTML is parsed), unless the deadline fired first, in which case the page reveals at its top with no keep. Log readyState, the inserted link, the record and scrollY at pagereveal on a broad matrix: 4 pieces x all colour pairs from Ember and 3 others x window sizes 1280x720, 1280x1300, 1280x1700, 1024x1300, 820x1100, 1440x900, 1920x1200, 390x664, 390x844, 412x915 x depths (top, near top, mid, deepest with the chips in view), with the HTML trickling (150 ms / 1.6 Mbps) and with stalls inside #specs-h, after #about-h and near the end of the body. At least 300 arrivals. Every exception is a fail.
C. z: scrollY exactly 0, 0.5 and 1-3 px (fractional scroll at ratio 2); a top switch must behave as M7C (no inserted link, no keep, reveal when #about-h is inserted, scrollY 0 at rest) and a keyboard top switch must still focus the current chip. Also a same-page re-activation from the top.
D. DEADLINE AND STOP: deadline 3 s after responseStart with lat 0, 500, 1500 ms; never after a reveal; HTML complete in under 3 s never triggers it; Stop (Page.stopLoading and window.stop()) before #about-h, between #about-h and the end, and after the deadline: the page revealed and usable where M7C's is, no style or record left; a slow site.css (cold cache, 3.5 s) with the HTML complete and with the HTML still loading at 3 s: report where it lands against M7C.
E. SAME-PAGE KEEP AND NAVIGATION TYPES: Enter twice/three times, double-click, double-tap at 2 depths on desktop and phone sizes; a real reload (Page.reload and the keyboard shortcut), a typed same address, back/forward after a same-page keep, a non-chip link to the same page: all as K1F/M7C. Log navigation.activation.navigationType and the performance entry type.
G. THE GUARD: report each part of the API gate in Chromium 158 ('blocking' in HTMLLinkElement.prototype, blocking.supports('render'), hold), and on every keep arrival in B whether the behaviour check could have fired (pagereveal readyState 'loading' with the inserted link attached: it must never happen in Chromium while the hold works). OFF PATH 1: init scripts that delete HTMLLinkElement.prototype.blocking, or make DOMTokenList.prototype.supports return false for 'render', or make the blocking getter throw: chip switches at 2 depths on desktop and phone, Enter switches, double activation and top switches must equal M7C exactly (land at the top, no keep record ever written, no inserted link, focus on body, no style on html) with 0 errors. OFF PATH 2: an init script that strips the blocking attribute from the inserted #earf-parsed link the moment it is appended (so Chromium does not hold): chip switches at 300 and 40% on the slow line and with a 2 s stall after #about-h must land at the top as M7C does, with no keep, no focus, the record dropped, nothing left behind and 0 errors.
F. K1d's regression set: inserted link only on a fresh chip arrival away from the top (never on first visits, typed addresses, reload, back/forward, other links, scripted visits after 10 s, storage refused); Enter then Tab/Shift+Tab with scrollY unchanged; mouse and touch switches set no focus; keep place on 48 or more switches, chips within 0.5 px on the first frame and at rest; errors three ways on 20 everyday flows (0 apart from Chromium's 404 line); listeners at every press: 0 pointer or touch, no touch-action; nothing left behind after the hold (no style on html, no keep listener, only the static expect link).
Aim to finish within about 70 minutes. verdict "fail" for any exception to the invariant, any off-path switch that differs from M7C, any regression against K1G/K1F apart from the intended changes, a deadline that misfires or fails to fire, a keep after a reload, typed address or back/forward, an inserted link outside a fresh chip arrival away from the top, a top switch that differs from M7C, or anything left behind.`

const REST = `${COMMON}
YOUR JOB (checker "k1h-rest"): files and the page at rest. Ports 8969-8972; headless. Evidence folder: ${S}/e99/gate/k1h-rest (create it). Copy and adapt ${S}/e99/gate/k1f-rest tools and ${S}/e72/tools/static.py.
A. Files: NEW against K1G (and against K1F): only line 8 (the head script) of the 32 product pages may differ, with one identical script on all 32; list anything else. NEW against LIVE: the 32 product pages, site.css, and the ?v= hash on index, contact and 404 (nothing else on those three); images, vercel.json, robots.txt, site.js and every other file byte-identical. No element anywhere has id="earf-parsed".
B. Pixels at rest against M8D: 6 product pages across the 4 pieces plus home and the 404, at 1280x720 and 390x664 (ratio 2): 0 px.
C. Static references (0 unresolved), the noindex meta on every HTML page, robots.txt Disallow /, headers through serve.py equal to LIVE.
D. First visits (6 pages, 1.6 Mbps / 150 ms, gzip on, 3 runs each, NEW and M7C interleaved): identical requests apart from the site.css ?v= cache-buster, exactly one expect link (#about-h) in the head, no keep record, no inserted link at any time; report the FCP difference.
Aim to finish within about 35 minutes. verdict "fail" on an unexpected file change, a pixel difference at rest, or a first-visit difference.`

const CRITIC_SCHEMA = {
  type: 'object',
  properties: {
    go: { type: 'boolean' },
    summary: { type: 'string' },
    refuted: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, why: { type: 'string' } }, required: ['claim', 'why'] } },
    unverified: { type: 'array', items: { type: 'string' } },
    issues: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['blocker', 'should_fix', 'note'] }, detail: { type: 'string' }, evidence: { type: 'string' } }, required: ['severity', 'detail'] } },
    evidence_dir: { type: 'string' },
  },
  required: ['go', 'summary', 'refuted', 'unverified', 'issues', 'evidence_dir'],
}

phase('Check')
const [frames, code, rest] = await parallel([
  () => agent(FRAMES, { label: 'k1h-frames', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(CODE, { label: 'k1h-code', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(REST, { label: 'k1h-rest', phase: 'Check', schema: CHECKER_SCHEMA }),
])

phase('Critic')
const CRITIC = `${COMMON}
YOUR JOB (the critic): decide GO or NO-GO for publishing K1h over the live site (M7b). The owner has approved putting keep-place without the fade live once it passes. You have the K1f gate (returns in ${REC}/gate-k1f-result.json, evidence in ${S}/e99/gate/k1f-*), the K1d gate (${REC}/gate-k1d-result.json, evidence in ${S}/e98/gate/k1d-*) and this re-gate's three checkers (below). Do not trust any of them: reproduce independently what matters most, with your own runs, at low load, with OS-level input for every frame check. Ports 8975-8979, Xvfb :975. Evidence folder: ${S}/e99/gate/k1h-critic (create it).
At least: (1) the tall-window Ember-to-other cases with stalls inside and right after #specs-h and on a plain slow line, against K1F and M7C, plus window sizes of your own choosing; (2) the stall cliff: 3.5, 4.5 and 6 s right after #about-h, desktop (X11 click) and phone (tap); (3) top-of-page switches against M7C; (4) double activation by keys, double-click and double-tap; (5) keep place warm and cold (fonts late), desktop and phone; (6) Stop at a few points; an Enter switch then Tab; (7) 0 errors on a few flows; the listener state and a few presses and taps right after a switch against M7C; (8) 12 interleaved X11 glide cuts against M7C at low load; (9) files against LIVE, noindex and robots. Also (10) both guard off paths against M7C (no blocking attribute; blocking stripped from the inserted link). Then attack anything K1h could break: is there ANY way for a keep arrival to paint before the whole HTML is parsed (bfcache, prerender or prefetch, a cached document, reloads, a page whose readyState never leaves 'loading', two quick chip clicks, scripts that run late), or for a top switch, or any switch with the guard off, to differ from M7C?
GO requires: no errors; restores clean; keep place within 0.5 px from the first frame through the hold on every chip switch that keeps, warm and cold, never elsewhere, no style or listener left, including after Stop at any point; presses and taps never intercepted and equal to M7C; no half-built, dark or jumping frame at the kept place on any window size; pictures within the bar; no dark frame wherever M7C shows content and X11 dark frames not more often than M7C at low load; when the HTML is late the page reveals at its top within 3.3 s of responseStart; top-of-page switches equal to M7C; with the guard off every switch equal to M7C; a second activation of the current chip keeps the place; every other navigation equal to M7C; at rest 0 px against M8D; files, headers and noindex in order; first visits make M7C's requests; failed-picture alt text at least as legible as M7C's; keyboard focus after an Enter switch stays at the chips.
Accepted design, not a blocker by itself: on a slow or stalled HTML the old page stays on screen until the whole HTML is parsed, at most until the 3 s deadline (report the hold times as a note).
Return go:true only if every condition holds. List refuted claims, everything unverified, and every issue with severity and evidence.

RE-GATE CHECKER RESULTS:
k1h-frames: ${JSON.stringify(frames)}

k1h-code: ${JSON.stringify(code)}

k1h-rest: ${JSON.stringify(rest)}`
const critic = await agent(CRITIC, { label: 'critic-k1h', phase: 'Critic', schema: CRITIC_SCHEMA })

return { frames, code, rest, critic }
