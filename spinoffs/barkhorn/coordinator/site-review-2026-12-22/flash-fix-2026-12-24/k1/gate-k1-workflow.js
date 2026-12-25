export const meta = {
  name: 'earf-k1-gate',
  description: 'Gate EARF K1 (keep the reader\'s place on a colour switch, with no fade) with the back/forward cache on: three checkers in parallel, then dark frames at low load, then a critic',
  phases: [
    { title: 'Check', detail: 'code paths and presses, real frames, at rest (parallel)' },
    { title: 'Dark', detail: 'dark root frames in pointer-motion cuts against M7C, alone on the machine' },
    { title: 'Critic', detail: 'adversarial review and GO/NO-GO' },
  ],
}

const S = args.S
const NEW = args.NEW
const M10B3 = `${S}/gate/tree25/spinoffs/barkhorn/site`
const M9 = `${S}/gate/tree22/spinoffs/barkhorn/site`
const M8D = `${S}/gate/tree21/spinoffs/barkhorn/site`
const M7C = `${S}/gate/tree17/spinoffs/barkhorn/site`
const HEADS = args.heads
const CLAIMS = args.claims

const COMMON = `
You are checking a static website build for EARF (a small design brand's site). You only look and measure; you change nothing.
- Never edit, commit or push anything in any git repository, and never edit the site trees below. Write only inside your own evidence folder. Build any variant by copying into your own folder (cp -al only with write-to-temp + os.replace for changed files).
- Servers and virtual displays: start only on the ports and display given to you. Record every PID you start in <your folder>/pids.txt and stop each one by PID when you finish. Never stop a process you did not start; other checkers may run at the same time.
- Local copies only: never load any vercel.app or earf.world URL.
- Serve a tree with: python3 ${S}/serve.py <site_dir> <port> (it mimics vercel.json: clean URLs, redirects, headers, 404).
- Playwright and Chromium are pre-installed: require('playwright') works from any folder. Never run "playwright install". Use /usr/bin/python3 -I for analysis (PIL and numpy available); ffmpeg, Xvfb and /usr/bin/xdotool are installed. 4 cores: one browser at a time, check \`uptime\` before each batch and wait while the 1-minute load is above 3; log the load.
- REAL-CHROME SETUP: use ${S}/e93/gate/m8c-critic/tools/real.js: const {launchOpts}=require('<that path>'); chromium.launch(launchOpts({headed, display, extraArgs})). It turns the back/forward cache ON and paint holding ON and drops --allow-pre-commit-input. Confirm pageshow.persisted===true on back/forward.
- PHONE PIXELS: for pixel comparisons at a phone size, extraArgs ['--force-device-scale-factor=2'] and deviceScaleFactor 2.
- Add this init script to every context: sessionStorage.setItem('earf-opened','1').
- TOUCH HARNESS RULE: Chromium aims a tap differently when a page has any pointer*/touch* listener or CSS touch-action region. Playwright's injected script (locators, selectors, page.click/tap, waitForSelector, waitForFunction) adds such listeners for the life of the document. On pages where you compare taps or presses, use only raw CDP input (or xdotool), page.evaluate / Runtime.evaluate, and your own click/auxclick/keydown capture listeners; prove the listener state with CDP DOMDebugger.getEventListeners at tap time.

THE TREES:
- NEW = K1b (candidate): ${NEW}
- M7C = the base (no fade, no keep; a colour switch lands at the page top), the reference for presses and frames: ${M7C}
- M8D = the reference for pixels at rest: ${M8D}
- M9 and M10b3 = earlier candidates with a fade (both failed their gates), for reference only: ${M9}, ${M10B3}
Heads: ${HEADS}

WHAT THE SITE DOES: 32 product pages (/tropos|mantle|hemisphere|core/{acid,dust,ember,fog,haze,ice,poison,smoke}), home /, /contact, /s/<slug> pages, a 404. Each product page has a row of colour chips (nav.chips a[data-c]); a chip goes to the same piece in another colour. On phones (390x664) the chips sit just below the fold at the page top. Core and Hemisphere have a LIGHT button (button.light) over the first picture; phones show a Menu (details.menu); a product page has an 'All specifications' details/summary, an Order button (mailto) and family links. Since M7b (live), <link rel="expect" href="#about-h" blocking="render"> holds the first paint of a product page until #about-h is parsed (the colour-switch flash fix). body's background is --night #121114; html is transparent.

WHAT K1b DOES (keep the reader's place, no fade): on a chip switch (plain click, tap or Enter) to another colour of the same piece, the new page opens at the reader's place: the chips row at the same screen height as on the old page, from its first frame. There is NO view transition and NO press interception: presses, taps and keys are never intercepted. Inline scripts on the 32 product pages (read ${NEW}/core/ice.html): a lone listener at the top of head (unhandledrejection, plus an error listener that marks a failed About picture's figure with .ph-x), and the keep script: the old page records {from, to, time, chips top} in sessionStorage at pageswap for a plain chip switch whose chips row is in view; the new page at pagereveal scrolls to the reader's place and holds it (overflow-anchor none and a ResizeObserver pin) until load and fonts.ready, released early by the reader's wheel, key, mouse press, click, pinch or any scroll it did not make; with min-height cleared at readystatechange. On a chip arrival the About-row pictures that can be in view (img[data-near]) are made eager with decoding=sync; they have placeholders (ground colour and blur, with an alt-text ink and halo; a failed picture drops its placeholder so its alt text sits on the wash as in M7C). Everything that is not such a chip switch must equal M7C.

THE SITE LANE'S REPORT (claims to verify, not to trust):
${CLAIMS}

EARLIER FINDINGS THAT APPLY:
- The M10b3 gate found that a visualViewport 'resize' on the new page's first frame released the keep, so cold desktop switches on a 1.6 Mbps line landed 13 px off when the title font arrived after the reveal (9 of 12). K1b claims to fix that (release only on a real pinch).
- Dark root frames (#121114 over the whole viewport) appear in cuts when the pointer moves during the commit and the new page's first content frame is late; the rate rises steeply with CPU load. Tools: ${S}/e96/dark/tools (rec96.js glide|gcold|fade, ana96.py, sum96.py) and ${S}/e97/gate/m10b-frames/tools.
- Gate tools and evidence from the last gate: ${S}/e97/gate/m10b-code, m10b-press, m10b-touch, m10b-frames, m10b-rest; gesture-path oracle ${S}/e96/gesture (oracle-g.js, emu-g.js, res-m7c-run1.json); press harness ${S}/e96/press.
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

const CODE = `${COMMON}
YOUR JOB (checker "k1-code"): code paths and presses, cache ON. Ports 8941-8944, Xvfb display :941 (start it yourself). Evidence folder: ${S}/e98/gate/k1-code (create it). Copy and adapt tools from ${S}/e97/gate/m10b-code, ${S}/e97/gate/m10b-press and ${S}/e96/gesture.
A. Errors three ways (in-page listener from an init script, CDP, Playwright pageerror) on everyday flows (product, logo, back, forward; chip chains with backs and forwards, scrolled; piece to piece; family row; home and back; reload then back; reduced motion; a chip pointed at a 404 by run-time injection): 0, apart from Chromium's own 404 line.
B. Keep place: chips at the same viewport y (within 0.5 px) on every chip switch (all 4 pieces, 3 depths, desktop and phone, reduced motion, Enter on a focused chip, from a page restored from the cache). Never on: back/forward, reload, other links, hash links, /s/ pages, a scripted visit after more than 10 s, modified clicks opening tabs, storage refused (page at top, 0 errors), a switch committed with the chips off screen (reader scrolled away before pageswap; by wheel and by keyboard). Stop (Page.stopLoading and window.stop()) during a slow chip arrival, before and after #about-h: no style or class left on html, nothing dead on the page (a click on the logo afterwards navigates, as on M7C). A pinch (CDP Input.synthesizePinchGesture, or a visualViewport scale change you can drive) releases the hold; a first-frame or URL-bar viewport resize does not.
C. Listener inventory (instrument add/removeEventListener from an init script and confirm with DOMDebugger.getEventListeners): every listener NEW adds on a first visit, on a chip arrival (before reveal, during the hold, after it), and at rest. Requirement: no pointer* or touch* listener and no CSS touch-action ever.
D. Stop at pageswap (Page.stopLoading at +0 to +16 ms; window.stop() in a later pageswap listener): old page untouched, scroll kept, no errors, no stale record applied later.
E. Stalled HTML: headers first, then the body after 2, 4.5 and 6 s, with the first 0, 400, 1200 and 3000 bytes sent with the headers: the page lands at the right place, 0 unhandled rejections or errors.
F. Plain cases, cache ON and OFF: landing URL and scroll at +100/+400/+1500 ms for back, forward, other links, reload, hash links, /s/ pages, the 404, the current chip, reduced motion: every non-chip case equals M7C.
G. Presses equal M7C (there is no press code, so this is a confirmation): (1) the gesture oracle: replay ${S}/e96/gesture/res-m7c-run1.json's taps on NEW at rest with oracle-g.js (gesture mode, listener proof on every load): the same control as M7C on every tap; (2) desktop mouse presses (CDP and X11, headed on :941) at +0 to +300 ms after the new page's pagereveal on a chip, LIGHT, the summary, the logo and empty space, plus held presses (60/400/1500 ms), a leave-and-return drag on a chip and a right click: compare with M7C given the same scroll at reveal (an init script), by effect: identical outcomes, no losses that M7C does not show, the following press always delivered; (3) phone taps (raw CDP, radius 3/6/12/20, on target and 9-12 px off) in the first 300 ms after reveal, against M7C in the same scene: identical.
H. Read the scripts line by line and try to break them: a hold that never releases, a fight with a reader scrolling by wheel, keyboard, scrollbar or script, styles or listeners left behind, an error escaping, sessionStorage edge cases, bfcache restores mid-hold.
Aim to finish within about 100 minutes. verdict "fail" for any NEW-only error, keep-place miss or keep where it should not apply, any pointer/touch listener, any style left behind, any plain case or press outcome that differs from M7C.`

const FRAMES = `${COMMON}
YOUR JOB (checker "k1-frames"): what a person sees, in real frames, cache ON. Ports 8945-8948, Xvfb display :945 (start it yourself). Evidence folder: ${S}/e98/gate/k1-frames (create it). Copy and adapt ${S}/e97/gate/m10b-frames/tools (it has recorders for restore, cuts, cold loads, pictures and slow HTML), ${S}/e96/dark/tools and ${S}/e93/ownerclip/tools (phone recorder at real ratio 2). Check every recording with ffprobe (16.67 ms steps) and re-record gapped runs. Interleave NEW and M7C run by run. Keep per-run metric JSON for every run; keep videos of failing runs plus 3 others per variant; stay under 3 GB. (Dark frames under pointer motion are measured by a separate checker after you; you only report them if you see them.)
A. Restore frames: back to a page its chip left while scrolled, phone 390x664 at ratio 2 (chips in view) and desktop 1280x720 at 300; NEW and M7C 12 runs each per size, then 8 each at 4x CPU (set before the back): 0 frames between the page left and the reader's place that are neither.
B. The cut: chip switches on all 4 pieces at the top and 2 scrolled depths, desktop and phone, pointer kept still: the old page until the new page's first frame, which already shows the new page at the reader's place (chips within 0.5 px); no frame at any other position, no half-built frame, no dark frame.
C. Pointer motion during the commit (desktop: a move 30 ms after the release, and a glide; also on 150 ms / 1.6 Mbps): every frame is the old page, the new page at the reader's place, or a whole-viewport root-background frame (count them); no frame at any other position.
D. Load after landing, COLD (cache cleared after the old page loaded; live-like throttled server, 1.6 Mbps / 150 ms and 10 Mbps), all 4 pieces, desktop at 300 and phone with the chips in view, 3+ runs each, including Core ice->smoke and Hemisphere ember->dust on desktop (where M10b3 landed 13 px off when the title font arrived after the reveal): the chips stay at the reader's place on every frame until the reader scrolls; html keeps overflow-anchor:none until load and fonts.ready. Then scroll by touch and by wheel during the hold: the page follows the reader, no snap back.
E. Pictures at the kept place: classify each in-view picture box per frame (picture, blur placeholder, own ground colour, flat page colour): warm switches (12+), cold (8+), reduced motion (8+). Bar: warm 0 non-picture frames (at most 2 placeholder frames in any run); cold placeholder or ground until the picture, never flat page colour.
F. Slow or chunked HTML (headers late; a pause after 3000 B, after the chips row, right after the About heading; body in parts): every frame shows the chips at the reader's place; report half-built views (content missing below #about-h) and compare with M7C's equivalent case.
Aim to finish within about 100 minutes. verdict "fail" on any restore frame at another position, a cut frame at another position or half-built, a jump during load, a snap back, or a picture-box frame outside the bar.`

const REST = `${COMMON}
YOUR JOB (checker "k1-rest"): the site at rest and its files. Ports 8951-8954; headless is fine (use --force-device-scale-factor for real ratios). Evidence folder: ${S}/e98/gate/k1-rest (create it). Copy and adapt ${S}/e97/gate/m10b-rest (its tools, including item D's per-glyph contrast tools) and ${S}/e72/tools/static.py (python3 -I static.py NEW OLD TXTDIR).
A. Files: against M7C's build and against M10b3, list every difference and confirm they are only on the 32 product pages (the head scripts, the About-row figures' class ph, --ground, --ground-ink/halo variables, --lqip, data-near), site.css (placeholder rules, .ph-x), and the ?v= hash on other pages; images, other content, vercel.json and robots.txt byte-identical to M9; head scripts identical on all 32 pages; nothing over 5 MB; bytes before id="about-h" raw and gzipped against M7C.
B. At rest, pixel for pixel with every picture loaded and decoded: all 32 product pages, home, contact, the 404, a missing page and two /s/ pages, at 1920x1080, 1600x900, 1440x900, 1280x720, 390x844, 390x664 and 360x740, ratio 1 and 2 (spot set at 2.625 and 3), full page: NEW equals M8D at 0 px; layout and scroll identical, including anchor loads.
C. Forced colours and the dark scheme: identical to M8D.
D. Failed pictures: abort the About-row pictures (and separately the hero) on every colour of all 4 pieces at 3 phone sizes and 1280x720: the alt text must be at least as legible as M7C's for the same picture, per glyph (worst and median), for every pair; report the minimum. Also abort a picture AFTER its placeholder has shown (a late error) and check the same. The blur must sit exactly under the picture's crop at every width.
E. Files and headers: 0 unresolved references; noindex meta on every HTML page; robots.txt Disallow /; X-Robots-Tag, Cache-Control, Content-Type and redirects as M8D.
F. Console with the cache on: every page, plain loads and back/forward restores: no errors or warnings (the 404 page's own line aside).
G. First visits at 1.6 Mbps / 150 ms and 10 Mbps, NEW vs M7C interleaved (5 runs each, 8 pages): identical requests (no eager pictures on a first visit) and the first contentful paint difference, measured with gzip on (as the live host serves).
Aim to finish within about 80 minutes. verdict "fail" on any pixel difference at rest, an unexpected file change, a file, header or console problem, alt text less legible than M7C's, a misplaced blur, or extra first-visit requests.`

const DARK = `${COMMON}
YOUR JOB (checker "k1-dark"): dark root frames in cuts with pointer motion, NEW against M7C, at LOW machine load. You run alone after the other checkers, so the machine should be quiet: before each batch wait until the 1-minute load is 1.5 or less (log it), and per run read /proc/pressure/cpu ('some' total, microseconds) right before the press and 400 ms after it, and log the difference (the CPU stall during the cut). Ports 9011-9014, Xvfb :911 (start it yourself). Evidence folder: ${S}/e98/gate/k1-dark (create it). Copy and adapt ${S}/e96/dark/tools (rec96.js, ana96.py, sum96.py, batch96.sh) and ${S}/e97/gate/m10b-frames/tools (its F batch); check every recording with ffprobe and re-record gapped runs.
Cases, desktop 1280x720, warm switches, glide through the commit: Core ice->fog at scroll 300; Hemisphere haze->fog at 300; Hemisphere ember->dust with the chips 10% down. NEW and M7C interleaved run by run, at least 32 cuts per tree per case. Also 8 plain clicks (pointer still) per tree per case.
Report per tree and case: cuts with a dark stretch, frames, durations, the time from reveal to the first content frame (median and the share at 50 ms or more), the stall per run, and the load. Fisher exact one-sided NEW > M7C per case and pooled, also within stall bands (<50, 50-150, >=150 ms). Bar: NEW not more often than M7C at p < 0.05 pooled, frames per dark stretch not higher by more than 0.5 on average, and 0 dark frames in plain clicks in both trees.
Aim to finish within about 75 minutes. verdict "fail" if the bar is not met.`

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
const [code, frames, rest] = await parallel([
  () => agent(CODE, { label: 'k1-code', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(FRAMES, { label: 'k1-frames', phase: 'Check', schema: CHECKER_SCHEMA }),
  () => agent(REST, { label: 'k1-rest', phase: 'Check', schema: CHECKER_SCHEMA }),
])

phase('Dark')
const dark = await agent(DARK, { label: 'k1-dark', phase: 'Dark', schema: CHECKER_SCHEMA })

phase('Critic')
const CRITIC = `${COMMON}
YOUR JOB (the critic): decide GO or NO-GO for publishing K1b over the live site (M7b: no fade, colour switches land at the top). The owner is being asked to approve keep-place without the fade; your verdict is about quality only. Four checkers reported; their results are below. Do not trust them: try to refute their claims and find what they missed, with your own runs. Ports 8955-8959, Xvfb :955. Evidence folder: ${S}/e98/gate/k1-critic (create it). Their evidence is in ${S}/e98/gate/k1-*.
Reproduce independently at least: (1) errors with the cache on; (2) keep place at several depths, warm and COLD on a 1.6 Mbps line on desktop (the title font arriving after the reveal), and its never-applies cases; (3) the listener state (no pointer/touch ever) and a sample of mouse presses and phone taps in the first 300 ms after reveal against M7C; (4) restore frames at 4x CPU on the phone size; (5) at least 16 interleaved pointer-motion cuts against M7C on Hemisphere ember->dust at low load; (6) a failed About picture's alt text against M7C; (7) at rest on a sample of pages. Then attack: Stop at every moment, tab switches during the switch, a chip pressed on a page restored from the cache, a reader scrolling during the hold, leaving before load and coming back, pinch, rotation (phone viewport change), slow fonts, and anything else that could misplace the page, leave a style behind, or throw.
GO requires all of these:
1. No uncaught errors, unhandled rejections or console errors on everyday flows with the cache on (only Chromium's 404 line).
2. Back/forward restores show only the reader's place: 0 frames of any other position at normal speed and at 4x CPU, phone and desktop.
3. Keep place within 0.5 px from the first frame through the hold on every chip switch to another colour of the same piece (warm and cold, desktop and phone, reduced motion, Enter), never on any other navigation or with the chips off screen at pageswap; the hold never fights the reader; no style, class or listener left behind, including after Stop.
4. Presses, taps and keys are never intercepted: no pointer/touch listener or touch-action ever; outcomes equal M7C.
5. No half-built or jumping frames; in-view pictures within the bar (warm: the picture, at most 2 placeholder frames; cold: placeholder until the picture, never flat page colour); dark root frames in pointer-motion cuts not more often than M7C at low load (pooled one-sided p >= 0.05) and none in plain clicks.
6. Every other navigation equals M7C (URL, scroll), cache on and off, reduced motion.
7. At rest 0 px against M8D; files, headers and noindex in order; first visits make M7C's requests; a failed picture's alt text at least as legible as M7C's.
Return go:true only if every condition holds. List each refuted checker claim with why, everything left unverified, and every issue with severity and evidence.

CHECKER RESULTS:
k1-code: ${JSON.stringify(code)}

k1-frames: ${JSON.stringify(frames)}

k1-rest: ${JSON.stringify(rest)}

k1-dark: ${JSON.stringify(dark)}`
const critic = await agent(CRITIC, { label: 'critic-k1', phase: 'Critic', schema: CRITIC_SCHEMA })

return { code, frames, rest, dark, critic }
