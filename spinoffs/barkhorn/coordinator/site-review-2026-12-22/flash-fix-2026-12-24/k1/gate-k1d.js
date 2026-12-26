export const meta = {
  name: 'earf-k1d-gate',
  description: 'Focused re-gate of EARF K1d (keep-place without the fade; K1b plus a render block to the kept view, Stop safety, keyboard focus, hero halo and a cleaned 404): slow-line frames, code deltas, rest deltas in parallel, then a critic who also has the K1b gate results',
  phases: [
    { title: 'Check', detail: 'slow-line frames, code deltas, rest deltas (parallel)' },
    { title: 'Critic', detail: 'adversarial review and GO/NO-GO' },
  ],
}

const S = args.S
const NEW = args.NEW
const K1B = `${S}/gate/tree27/spinoffs/barkhorn/site`
const M8D = `${S}/gate/tree21/spinoffs/barkhorn/site`
const M7C = `${S}/gate/tree17/spinoffs/barkhorn/site`
const LIVE = `${S}/gate/tree16/spinoffs/barkhorn/site`

const COMMON = `
You are checking a static website build for EARF (a small design brand's site). You only look and measure; you change nothing.
- Never edit, commit or push anything in any git repository, and never edit the site trees below. Write only inside your own evidence folder.
- Start servers and displays only on the ports and display given to you; record every PID in <your folder>/pids.txt and stop each one by PID when done. Never stop a process you did not start.
- Local copies only: never load any vercel.app or earf.world URL.
- Serve a tree with: python3 ${S}/serve.py <site_dir> <port> (mimics vercel.json).
- Playwright and Chromium are pre-installed (require('playwright')); never run "playwright install". /usr/bin/python3 -I for analysis; ffmpeg, Xvfb and xdotool are installed. 4 cores: one browser at a time; wait while the 1-minute load is above 3 (frame recordings: above 2.5), and log it.
- REAL-CHROME SETUP: ${S}/e93/gate/m8c-critic/tools/real.js launchOpts({headed, display, extraArgs}) (back/forward cache ON, paint holding ON, no --allow-pre-commit-input). Phones: --force-device-scale-factor=2 plus deviceScaleFactor 2. Init script in every context: sessionStorage.setItem('earf-opened','1'). On pages where you compare presses or taps, use raw CDP input only and prove with DOMDebugger.getEventListeners that no pointer/touch listener exists.

THE TREES:
- NEW = K1d (candidate): ${NEW}
- K1B = the previous candidate, gated fully a few hours ago: ${K1B}
- M7C = the base with no keep (a colour switch lands at the top): ${M7C}
- LIVE = M7b, what earf.world serves now: ${LIVE}
- M8D = the reference for pixels at rest: ${M8D}
Heads: ${args.heads}

WHAT K1d IS: keep the reader's place on a colour switch, with NO fade and no press interception (see the full description and the lane's claims at ${S}/e98/claims-k1b.txt, ${S}/e98/claims-k1c.txt and ${S}/e98/claims-k1d.txt). K1d = K1b plus: (1) at pageswap the old page records x = the first of about-h, specs-h, colors-h, family-h, contact-h whose top is at or below the viewport bottom (else contact-h); on a chip arrival the new page's head script inserts <link rel="expect" href="#x" blocking="render"> before the body is parsed (unless x is about-h), so the first paint waits until everything visible at the kept place is parsed, and removes that link once document.readyState leaves 'loading' (so a Stop cannot leave the page unrevealed); (2) on a keyboard-made chip switch (click detail 0) the new page focuses its current chip with preventScroll, so the first Tab continues from the chips instead of jumping to the top; (3) the hero's failed-picture alt text gets a halo chosen against its ink (at least 7:1), as the About rows have; (4) 404.html no longer carries the old 'ViewTransition opt-in disabled' listener. Read the head script in ${NEW}/core/ice.html.

THE K1b GATE (full, same code apart from those changes): code PASS, low-load dark frames PASS (0/144 against M7C 0/144), rest FAIL only on the failed-hero halo (now changed: the hero bar is again 'no hero less legible than M7C, per glyph worst and median') and the 404 line (now removed), frames FAIL only on half-built first frames at the kept place on a slow line (now addressed). Its results: ${S}/e98/gate/k1-code, k1-frames, k1-rest, k1-dark, k1-critic (if present), and the summary JSON ${S}/e98/k1b-gate-results.json if present.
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
YOUR JOB (checker "k1d-frames"): real frames, cache ON, headed. Ports 8945-8948, Xvfb :945 (start it yourself). Evidence folder: ${S}/e98/gate/k1d-frames (create it). Copy and adapt ${S}/e98/gate/k1-frames/tools (they reproduced the half-built frames) and ${S}/e96/dark/tools. ffprobe every recording; re-record gapped runs; interleave NEW, K1B and M7C run by run; keep per-run metric JSON, failing videos plus 2 others per variant; stay under 2 GB.
A. The K1b failure, reproduced exactly as the k1-frames checker did it (its live-like throttled server with the HTML trickling at 150 ms / 1.6 Mbps and the pictures cached; desktop at 300 and with the chips 10% down; phone with the chips 40% down and deep; pointer still and pointer moving): NEW must show 0 half-built first frames and 0 flat picture-box frames at the kept place (K1B should still fail, as a control). Also a 2 s HTML pause right after #about-h, and right after #specs-h, and body in parts: NEW keeps the old page until the new page is complete at the kept place.
B. No regression: warm switches on a fast local server (4 pieces, top and 2 depths, desk and phone): the first new frame already complete at the reader's place, chips within 0.5 px; first paint after the commit, NEW against K1B (median of 12 each) — report the difference.
C. Cold loads at 1.6 Mbps and 10 Mbps (cache cleared after the old page loaded), Core ice->smoke and Hemisphere ember->dust on desktop at 300 and the phone: the chips at the place on every frame until load and fonts; pictures within the bar (placeholder or ground until the picture, never flat page colour).
D. Restore frames: 8 runs each, NEW and M7C, desktop at 300 and phone, 1x and 4x CPU: 0 frames at any other position.
E. Dark frames, quick check at low load (wait until the 1-minute load is 1.5 or less): 24 interleaved glide cuts per tree (NEW, M7C) on Hemisphere ember->dust with the chips 10% down, PSI logged.
Aim to finish within about 75 minutes. verdict "fail" on any half-built or flat-box first frame in A, any frame at another position, any jump during load, any picture-box frame outside the bar, or dark frames more often than M7C.`

const CODE = `${COMMON}
YOUR JOB (checker "k1d-code"): the code deltas, cache ON. Ports 8941-8944, Xvfb :941 if you need headed runs. Evidence folder: ${S}/e98/gate/k1d-code (create it). Copy and adapt ${S}/e98/gate/k1-code tools.
A. Read the K1d head script diff against K1B line by line. Then test: the inserted link appears only on a chip arrival with a fresh record (never on first visits, typed addresses, reload, back/forward, other links, scripted visits after 10 s, storage refused); its href is one of the listed ids; nothing breaks if the recorded id is missing on the new page.
B. Stop: Page.stopLoading and window.stop() during a slow chip arrival (body held) before #about-h, between #about-h and the inserted target (e.g. #specs-h), and after it. Between #about-h and the target the page must be revealed and usable (a logo click navigates), as M7C is at that point; before #about-h compare with M7C (both may stay unrevealed: pre-existing); after the target the page must be usable. In every case no style left on html, the inserted link gone once parsing ended, and 0 errors.
B2. Keyboard: an Enter switch (focus a chip, press Enter) on desktop and phone-size windows at 2 depths: the new page keeps place, focus is on its current chip with a visible focus ring, and Tab / Shift+Tab move to the neighbouring controls with scrollY unchanged. A mouse click and a touch tap switch set no focus (activeElement is body, as M7C). Also Enter with modifiers (new tab) behaves as M7C.
C. Keep place re-run: 4 pieces x 3 depths x desk and phone, plus reduced motion and Enter: chips within 0.5 px on the first frame and at rest (48 switches or more).
D. Errors three ways on everyday flows with the cache on (20 flows): 0, apart from Chromium's 404 line; the 404 page itself loads with no console output beyond that line.
E. Listener inventory on a chip arrival and at rest: still no pointer or touch listener, no touch-action.
Aim to finish within about 60 minutes. verdict "fail" for any regression against K1B, any unusable page after Stop, or any inserted link outside a fresh chip arrival.`

const REST = `${COMMON}
YOUR JOB (checker "k1d-rest"): files and the page at rest. Ports 8951-8954; headless. Evidence folder: ${S}/e98/gate/k1d-rest (create it). Copy and adapt ${S}/e98/gate/k1-rest tools and ${S}/e72/tools/static.py.
A. Files: NEW against K1B, and NEW against LIVE: list every difference. Against K1B only the 32 product pages (the head script and the hero's halo variable), site.css (the hero halo rule), and 404.html (the removed listener) may differ; list every changed line. Against LIVE: the 32 product pages, site.css, and the ?v= hash on index, contact and 404 (nothing else on those three); images, vercel.json, robots.txt, site.js and every other file byte-identical.
B. Pixels at rest against M8D on a sample: 12 product pages across the 4 pieces plus home, contact and the 404, at 1280x720, 390x664 (ratio 2) and 1920x1080: 0 px.
C. The failed hero and About pictures, per glyph (worst and median), with the picture blocked early and late: all 32 heroes at desktop 1280x720 and phone 390x664 (ratio 2): no hero less legible than M7C on either metric; About pictures equal to M7C on the 59 pairs (or a 20-pair sample if time is short, including the Mantle and Core bar-table ones).
D. Static references (0 unresolved), noindex meta on every HTML page, robots.txt Disallow /, X-Robots-Tag and other headers as M8D.
E. First visits (8 pages, 1.6 Mbps / 150 ms, gzip on, 5 runs each, NEW and M7C interleaved): identical requests and exactly one expect link (#about-h) in the head; report the FCP difference.
Aim to finish within about 50 minutes. verdict "fail" on an unexpected file change, a pixel difference at rest, a first-visit difference, or a failed-picture result outside the bars.`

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
  () => agent(FRAMES, { label: 'k1d-frames', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(CODE, { label: 'k1d-code', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(REST, { label: 'k1d-rest', phase: 'Check', schema: CHECKER_SCHEMA }),
])

phase('Critic')
const CRITIC = `${COMMON}
YOUR JOB (the critic): decide GO or NO-GO for publishing K1d over the live site (M7b). The owner has approved putting keep-place without the fade live once it passes. You have the full K1b gate (same code apart from the K1d changes; results in ${S}/e98/gate/k1-* and ${S}/e98/k1b-gate-results.json) and this focused re-gate's three checkers (below). Do not trust either: reproduce independently what matters most, with your own runs, at low load. Ports 8955-8959, Xvfb :955. Evidence folder: ${S}/e98/gate/k1d-critic (create it).
At least: (1) the slow-line first frames at the kept place on desktop and phone (the K1b failure) with a trickling 1.6 Mbps HTML; (2) Stop between #about-h and the inserted target: the page revealed and usable afterwards; an Enter switch then Tab (no jump); a blocked hero's alt text against M7C on Tropos ice and haze; (3) keep place warm and cold (fonts late) on desktop and phone; (4) 0 errors on a few flows; (5) the listener state and a few mouse presses and phone taps right after a switch against M7C; (6) 16 interleaved glide cuts against M7C at low load; (7) files against LIVE (only the expected changes), noindex and robots. Then attack anything the K1d changes could break.
GO requires: no errors; restores clean; keep place within 0.5 px from the first frame through the hold on every chip switch, warm and cold, never elsewhere, no style or listener left, including after Stop at any point; presses and taps never intercepted and equal to M7C; no half-built or jumping frames, pictures within the bar, dark frames not more often than M7C at low load; every other navigation equal to M7C; at rest 0 px against M8D; files, headers and noindex in order; first visits make M7C's requests; failed-picture alt text at least as legible as M7C's (About and hero); keyboard focus after an Enter switch stays at the chips.
Return go:true only if every condition holds. List refuted claims, everything unverified, and every issue with severity and evidence.

RE-GATE CHECKER RESULTS:
k1d-frames: ${JSON.stringify(frames)}

k1d-code: ${JSON.stringify(code)}

k1d-rest: ${JSON.stringify(rest)}`
const critic = await agent(CRITIC, { label: 'critic-k1d', phase: 'Critic', schema: CRITIC_SCHEMA })

return { frames, code, rest, critic }
