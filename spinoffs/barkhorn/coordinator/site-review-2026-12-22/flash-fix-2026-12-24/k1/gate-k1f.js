export const meta = {
  name: 'earf-k1f-gate',
  description: 'Focused re-gate of EARF K1f (keep-place without the fade; K1d plus a 3 s deadline on the inserted render block and the place kept on a second activation of the current chip): stall frames with OS-level input, code deltas, rest deltas in parallel, then a critic',
  phases: [
    { title: 'Check', detail: 'stall and double-activation frames (X11 input), code deltas, rest deltas (parallel)' },
    { title: 'Critic', detail: 'adversarial review and GO/NO-GO' },
  ],
}

const S = args.S
const NEW = args.NEW
const K1E = `${S}/gate/tree30/spinoffs/barkhorn/site`
const K1D = `${S}/gate/tree29/spinoffs/barkhorn/site`
const M8D = `${S}/gate/tree21/spinoffs/barkhorn/site`
const M7C = `${S}/gate/tree17/spinoffs/barkhorn/site`
const LIVE = `${S}/gate/tree16/spinoffs/barkhorn/site`
const GATE_D = '/home/user/earmilk-site/spinoffs/barkhorn/coordinator/site-review-2026-12-22/flash-fix-2026-12-24/k1/gate-k1d-result.json'

const COMMON = `
You are checking a static website build for EARF (a small design brand's site). You only look and measure; you change nothing.
- Never edit, commit or push anything in any git repository, and never edit the site trees below. Write only inside your own evidence folder. Read-only use of /home/user/earmilk-site is allowed (git show / cat); never checkout, commit or write there.
- Start servers and displays only on the ports and display given to you; record every PID in <your folder>/pids.txt and stop each one by PID when done. Never stop a process you did not start. Never write files outside your evidence folder (no stray files in /home/user/super-hot).
- Local copies only: never load any vercel.app or earf.world URL.
- Serve a tree with: python3 ${S}/serve.py <site_dir> <port> (mimics vercel.json). For held or trickled HTML use the K1d critic's server ${S}/e98/gate/k1d-critic/tools/srv.py (read its header: per-port control file with "cuts" such as ["endtag:about-h", 2000] or ["after:<literal>", ms], "lat", "bps", "once").
- Playwright and Chromium are pre-installed (require('playwright')); never run "playwright install". /usr/bin/python3 -I for analysis; ffmpeg, Xvfb and xdotool are installed. 4 cores: one browser at a time; wait while the 1-minute load is above 3 (frame recordings: above 2.5), and log it.
- REAL-CHROME SETUP: ${S}/e93/gate/m8c-critic/tools/real.js launchOpts({headed, display, extraArgs}) (back/forward cache ON, paint holding ON, no --allow-pre-commit-input). Phones: --force-device-scale-factor=2 plus deviceScaleFactor 2. Init script in every context: sessionStorage.setItem('earf-opened','1').
- INPUT RULE (learned in the K1d gate): for every FRAME check (dark, half-built, position frames) use OS-level input: xdotool on the Xvfb display for pointer moves, clicks and keys. DevTools input (CDP Input.dispatchMouseEvent / dispatchKeyEvent) sent during the commit reaches the render-blocked new page and is handled in its first frame, which makes 2-4 dark frames that real users never see (K1d critic: CDP glide K1d 26/26 vs M7C 3/26; X11 0/30 vs 0/30). Phone taps can only be CDP touch here (no OS touch injection); send taps without moves. X11 phone-size runs may use hasTouch without isMobile (isMobile stops the mouse events the calibration needs); logic checks may use isMobile and CDP input. Where you compare presses or taps, use raw input only (no Playwright mouse or locators, whose injected script adds listeners) and prove with CDP DOMDebugger.getEventListeners that no pointer/touch listener exists.

THE TREES:
- NEW = K1f (candidate): ${NEW}
- K1E = the lane's previous step (same as K1f apart from the deadline condition): ${K1E}
- K1D = the previous candidate, fully gated (NO-GO): ${K1D}
- M7C = the base with no keep (a colour switch lands at the top): ${M7C}
- LIVE = M7b, what earf.world serves now: ${LIVE}
- M8D = the reference for pixels at rest: ${M8D}
Heads: ${args.heads}

WHAT K1f IS: keep the reader's place on a colour switch (chip click, tap or Enter between colours of the same piece), with NO fade and no press interception. Read the head script (line 8) in ${NEW}/core/ice.html and the lane's claims ${S}/e99/claims-k1e.txt and ${S}/e99/claims-k1f.txt; K1d's claims are ${S}/e98/claims-k1b.txt, claims-k1c.txt, claims-k1d.txt. K1f = K1d plus:
(1) A DEADLINE on the inserted render-blocking expect link (the link that holds the first paint until the kept view's heading, x = specs-h etc., is parsed). t0 = the navigation entry's responseStart (performance.now() if it is 0); at t0 + 3 s, if the page has not been revealed yet (no pagereveal), document.readyState is still 'loading' and the link is still in, the link is removed and the keep record dropped, so the page reveals at its top exactly as M7C does instead of Chromium's dark screen. The timer is cleared when readyState leaves 'loading'. The static #about-h expect link is untouched (its own 4 s exposure is pre-existing and identical in M7C).
(2) SAME-PAGE KEEP: following the current chip again (Enter twice, mouse double-click, touch double-tap; Chromium makes a same-address 'replace' navigation) keeps the place; a keyboard one keeps the focus on the current chip. A real reload stays a reload (no keep).
The lane also reports that in this Chromium (158) an expect link is satisfied when its target element is INSERTED, not at its end tag: with the HTML held inside #specs-h (after "02 &nbsp;Spec") the new page revealed at the kept place 20-37 ms after responseStart in both K1f and K1E, with the heading partly parsed. Verify this yourself, and check that nothing visible at the kept place is half-built in that case (the old page picks x as the first heading whose top is at or below the viewport bottom, so the partial heading should be below the fold).

THE K1d GATE (wf_e377433d-50c; all four returns in ${GATE_D}; evidence in ${S}/e98/gate/k1d-frames, k1d-code, k1d-rest, k1d-critic): critic NO-GO.
- Blocker: the inserted link held the first paint until #specs-h was parsed; an HTML stall of about 4 s or more after #about-h made Chromium drop the held old page at about 4.08 s after the press and show only #121114 until the stall ended (3 s: 0 dark frames; 4.5 s: 34; 5 s: 62; 6 s: 120-123), while M7C and LIVE showed their complete top view after about 0.1 s.
- Refuted: slow-line pointer-glide dark frames (a CDP-input artifact, see the INPUT RULE).
- Should-fix: a second activation of the now-current chip (Enter twice, double-click, double-tap) landed at the top.
- Held, and must still hold: keep place within 0.001 px warm and cold through the hold; 0 half-built or flat picture-box first frames at the kept place on a slow line and in 2 s pauses (K1B control still half-built); Stop between #about-h and the target reveals and is usable; Enter switch focuses the current chip and Tab/Shift+Tab stay put; failed-hero alt text not worse than M7C; presses and taps equal to M7C with 0 pointer/touch listeners; 0 errors apart from Chromium's 404 line; headers, noindex 86/86, robots; 0 px at rest against M8D; first visits make M7C's requests.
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
YOUR JOB (checker "k1f-frames"): real frames, cache ON, headed, 60 fps x11grab (ffprobe every recording; re-record gapped runs). Ports 8961-8964, Xvfb :961 (start it yourself). Evidence folder: ${S}/e99/gate/k1f-frames (create it). Copy and adapt ${S}/e98/gate/k1d-critic/tools (stall server, X11 click and key runs, analysis) and ${S}/e98/gate/k1d-frames/tools. Interleave NEW, K1D and M7C run by run where compared; keep per-run metric JSON, every flagged video plus 2 others per variant; stay under 2 GB. A dark frame = the whole viewport flat at the page background (#121114).
A. THE STALL CLIFF (the K1d blocker), warm cache, X11 clicks on desktop and CDP taps on the phone:
  - HTML stall right after the end of #about-h of 2, 3.5, 4.5 and 6 s: desktop Core ice->smoke at scrollY 300 and Hemisphere ember->dust with the chips 10% down; phone 390x664 Tropos ember->dust and Mantle with the chips 40% down (phone at least 2, 4.5 and 6 s).
  - Stall INSIDE the target heading (after the literal "02 &nbsp;Spec" in <h2 id="specs-h">) of 4.5 and 6 s, desktop and phone.
  - Stall right after </h2> of #specs-h of 4.5 s, desktop and phone.
  - A deeper target: find a viewport and place where x is colors-h or later (probe it; e.g. a tall desktop window or the phone at its deepest chips-in-view place) and stall 4.5 and 6 s right before that heading.
  - Stall before #about-h of 6 s (pre-existing): NEW must equal M7C.
  For each: dark frames, the reveal time after responseStart, where it lands (kept place or top), how long the old page is held. NEW must show 0 dark frames wherever M7C shows content; K1D is the control (dark at about 4 s).
B. DOUBLE ACTIVATION, desktop with X11 and phone with CDP taps: Enter twice (xdotool keys) at 60/150/300/600/1500 ms; double-click at 250/400 ms; phone double-tap at 120/250/400 ms; plus one triple Enter. Every run ends at the kept place (chips within 0.5 px), 0 dark and 0 half-built frames, focus on the current chip after keyboard runs.
C. K1d's frame passes again, short form, X11 input: slow line (HTML trickling at 150 ms / 1.6 Mbps, pictures cached) desktop at 300 and phone at 40%, 8 runs: 0 half-built first frames and 0 flat picture-box frames at the kept place; a 2 s pause after #about-h, 4 runs: old page held, then the complete page at the place; warm switches on a fast server, 12 runs: first new frame complete at the place; cold loads at 1.6 Mbps (cache cleared after the old page loaded), 4 runs: chips at the place on every frame through load and fonts, pictures within the bar; back/forward restore, 4 runs: 0 frames elsewhere.
D. DARK FRAMES WITH OS INPUT: X11 pointer glide through the click (moves every 8-16 ms) on the slow line, 10 runs each NEW and M7C interleaved, and 12 each on the fast server, all at a 1-minute load of 1.5 or less (wait for it, log it).
Aim to finish within about 80 minutes. verdict "fail" on any dark frame where M7C shows content, any half-built or flat-box first frame at the kept place, any frame at another position, a double activation that does not end at the kept place, or X11 dark frames more often than M7C. Report the old-page hold times as notes.`

const CODE = `${COMMON}
YOUR JOB (checker "k1f-code"): the code deltas, cache ON. Ports 8965-8968, Xvfb :965 if you need headed runs. Evidence folder: ${S}/e99/gate/k1f-code (create it). Copy and adapt ${S}/e98/gate/k1d-code tools and the stall server. CDP input is allowed here (logic, not frames).
A. Read the K1f script diff against K1D and K1E line by line and reason about every path. Then test the deadline with the HTML held (srv.py cuts) before #about-h, right after #about-h, inside the target heading and right after it: when it fires, what is removed, the keep record, where the page lands, the focus. Vary the delay before the response starts (lat 0, 500 and 1500 ms): the deadline must stay about 3 s after responseStart. A normal arrival (HTML complete in under 3 s) must never trigger it; it must never fire after the page has revealed. Also: Stop (Page.stopLoading and window.stop()) before and after the deadline; a slow site.css (cold cache, held 3.5 s) with the HTML complete — report where it lands against M7C; the tab hidden during the hold (a second tab brought to front, then back) — report what happens.
B. SAME-PAGE KEEP: Enter twice and three times, mouse double-click and CDP double-tap, at 2 depths on desktop and phone sizes: place kept, focus on the current chip after keyboard runs, none after mouse or touch. A real reload (Page.reload and the keyboard shortcut), a typed same address, back/forward after a same-page keep, and any non-chip link to the same page: all as K1D/M7C. Log navigation.activation.navigationType and the performance entry type for each.
C. K1d's regression set: the inserted link only on a fresh chip arrival (never on first visits, typed addresses, reload, back/forward, other links, scripted visits after 10 s, storage refused); Stop between #about-h and the target leaves the page revealed and usable; Enter then Tab/Shift+Tab with scrollY unchanged; mouse and touch switches set no focus; keep place on 48 or more switches (4 pieces x 3 depths x desk and phone, plus reduced motion and Enter), chips within 0.5 px on the first frame and at rest; errors three ways on 20 everyday flows (0 apart from Chromium's 404 line); listeners at every press: 0 pointer or touch, no touch-action; nothing left behind after the hold (no style on html, no keep listener, only the static expect link).
Aim to finish within about 60 minutes. verdict "fail" for any regression against K1D apart from the two intended changes, a deadline that misfires or fails to fire, a keep after a reload, typed address or back/forward, an inserted link outside a fresh chip arrival, or anything left behind.`

const REST = `${COMMON}
YOUR JOB (checker "k1f-rest"): files and the page at rest. Ports 8969-8972; headless. Evidence folder: ${S}/e99/gate/k1f-rest (create it). Copy and adapt ${S}/e98/gate/k1d-rest tools and ${S}/e72/tools/static.py.
A. Files: NEW against K1D: only line 8 (the head script) of the 32 product pages may differ, with one identical script on all 32; list anything else. NEW against LIVE: the 32 product pages, site.css, and the ?v= hash on index, contact and 404 (nothing else on those three); images, vercel.json, robots.txt, site.js and every other file byte-identical.
B. Pixels at rest against M8D: 6 product pages across the 4 pieces plus home and the 404, at 1280x720 and 390x664 (ratio 2): 0 px.
C. Static references (0 unresolved), the noindex meta on every HTML page, robots.txt Disallow /, headers through serve.py equal to LIVE.
D. First visits (6 pages, 1.6 Mbps / 150 ms, 3 runs each, NEW and M7C interleaved): identical requests apart from the site.css ?v= cache-buster, exactly one expect link (#about-h) in the head, no keep record in sessionStorage, no inserted link at any time.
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
  () => agent(FRAMES, { label: 'k1f-frames', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(CODE, { label: 'k1f-code', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(REST, { label: 'k1f-rest', phase: 'Check', schema: CHECKER_SCHEMA }),
])

phase('Critic')
const CRITIC = `${COMMON}
YOUR JOB (the critic): decide GO or NO-GO for publishing K1f over the live site (M7b). The owner has approved putting keep-place without the fade live once it passes. You have the K1d gate (returns in ${GATE_D}, evidence in ${S}/e98/gate/k1d-*) and this re-gate's three checkers (below). Do not trust either: reproduce independently what matters most, with your own runs, at low load, with OS-level input for every frame check. Ports 8975-8979, Xvfb :975. Evidence folder: ${S}/e99/gate/k1f-critic (create it).
At least: (1) the stall cliff: stalls of 3.5, 4.5 and 6 s right after #about-h, inside the target heading and right before a deeper target, desktop (X11 click) and phone (tap), against M7C and K1D; (2) double activation by keys, double-click and double-tap; (3) the slow-line first frames at the kept place and a 2 s pause after #about-h; (4) keep place warm and cold (fonts late), desktop and phone; (5) Stop between #about-h and the target; an Enter switch then Tab; (6) 0 errors on a few flows; the listener state and a few presses and taps right after a switch against M7C; (7) 12 interleaved X11 glide cuts against M7C at low load; (8) files against LIVE, noindex and robots. Then attack anything the K1f changes could break (the deadline's timing source, a page that reveals late for another reason, hidden tabs, reloads and typed addresses after a same-page keep, very slow first bytes).
GO requires: no errors; restores clean; keep place within 0.5 px from the first frame through the hold on every chip switch that keeps, warm and cold, never elsewhere, no style or listener left, including after Stop at any point; presses and taps never intercepted and equal to M7C; no half-built or jumping frames; pictures within the bar; no dark frame wherever M7C shows content (any HTML stall, any target) and X11 dark frames not more often than M7C at low load; when the target is late the page reveals at its top within 3.3 s of responseStart; a second activation of the current chip keeps the place; every other navigation equal to M7C; at rest 0 px against M8D; files, headers and noindex in order; first visits make M7C's requests; failed-picture alt text at least as legible as M7C's; keyboard focus after an Enter switch stays at the chips.
Accepted design, not a blocker by itself: on a stalled HTML the old page stays on screen until the kept view is parsed, at most until the 3 s deadline (report the hold times as a note).
Return go:true only if every condition holds. List refuted claims, everything unverified, and every issue with severity and evidence.

RE-GATE CHECKER RESULTS:
k1f-frames: ${JSON.stringify(frames)}

k1f-code: ${JSON.stringify(code)}

k1f-rest: ${JSON.stringify(rest)}`
const critic = await agent(CRITIC, { label: 'critic-k1f', phase: 'Critic', schema: CRITIC_SCHEMA })

return { frames, code, rest, critic }
