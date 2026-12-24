# The color-switch flash: cause, fix, values (24 Dec)

The owner asked, 24 Dec: "There's like a noticeable flash/strobe when selecting colors. Any way to reduce that?"

Checked by workflow wf_834f3655-31e (an investigator, then a skeptic who re-measured everything on their own) on
gate tree13 (M5). The cause is the same on M6. Everything is in flash-check-result.json.

## Cause
Each color is its own page. The first time a color is picked, the new page paints before its first picture has
arrived, and the picture's box (figure.op-fig, which carries t-wash) shows the page's flat wash. The result is a
bright orange, blue or pale box for 0.1-0.5 s at 10 Mbps, and 0.6-2.2 s on a slow line. Mantle shows the reverse:
a dark box on a bright page.

Smaller causes, on slow lines only:
- a near-black frame between pages, from the night canvas showing while the HTML is still parsing;
- a half-built first frame on phones;
- in Chromium with classic scrollbars, a 7 px sideways jump;
- the header globe holding a still cut, because /brand/ has no Cache-Control rule.

## Fix: M7, no new motion, 0 px at rest
1. In the head of each of the 32 product pages, after the viewport meta:
   `<style>html{background:#121114 linear-gradient(W,W) 0 0/100% 100vh no-repeat}</style>`, where W is the page's
   wash, then `<link rel="expect" href="#about-h" blocking="render">`. The expect line works in Chromium 124+ only.
2. The first picture's own ground and a 12x15 px blur under it: `--ground` and `--lqip` on the op-fig style.
   per-page-values.json has all 32 pairs. mkfix-reference.py has the method (ground_of, lqip_of).
3. Added to site.css:
   - `.opener { background: var(--wash); }`
   - `.op-fig > img:first-child` with the ground and the blur, laid as the picture (cover, at --pos / --pos-m).
4. vercel.json: a `/brand/(.*)` Cache-Control rule, copied from the /img/ rule.

Dropped: the head preload of the picture. The skeptic found that it delays a slow first landing's paint by about
40 ms, and the picture comes no sooner.

Not in M7:
- The prerender rule. It is Chromium only, and its gains were not re-verified.
- The hold. Refuted.
- The default fade. Rejected: it dips or flickers.
- The dissolve-over fade (option 8). That is new motion and the owner's call; they were asked on 24 Dec.

## Files
- flash-before-after.mp4: the owner video. It has three takes ("Now", "Fixed", "Fixed, plus a short fade
  (optional)") of Hemisphere Ember, Dust, Ice, Smoke and Fog, the first visit to each color at 10 Mbps, at real
  speed. It was recorded on tree13, so the M5 email note still shows in it.
- core-fix.patch: the scratch patch against tree13. It includes the preload that M7 drops.
- per-page-values.json: wash, picture, ground and blur data URI for each of the 32 pages.
- lqip-sheet.jpg: each picture beside its blur.

## What went live: M7b, 24 Dec 20:00 UTC (main 41da022143)
M7b is M7 minus the inline `<style>html{background:...}</style>` line, plus a build check (gen.py): a page that
holds its first paint for #about-h must carry exactly one id="about-h". The line was dropped because the M7 gate
found it stopped Safari tinting its top bar (WebKit's PageColorSampler skips sample points over a background image)
and left a wash band under the footer in windows taller than the page. In Chromium the expect hold already keeps
the old page up, so nothing was lost there.

Gate (m7b-gate-result.json has every checker's summary and issues):
- M7 rest and behavior PASS: 344 page pairs byte-identical at 4 sizes; switch, opening, focus and menu the same.
- M7b delta PASS: Safari tint back to live (32/32 at 390 and 768 px), no band under the footer, 86/86 routes
  pixel-identical to live at 4 sizes, the canvas as on live, the expect hold as in M7.
- M7b flash re-measure PASS (576 switches): 0 flat-wash first frames (live: 128/128 cold), 0 dark and 0 half-built
  frames, layout shift 0. Cost: about +18 to +33 ms on the slow line, nothing at 10 Mbps.
- Critic GO. It replicated the flash result, confirmed it in a headed Chromium with paint holding on, and checked
  the rest at scale factors 1.25 to 3 (2.625 differs only by filling hairline seams live shows).

Accepted residuals:
- The header globe can show its still cut for one frame (median 16.7 ms; live 325 ms median).
- A stall of 4 s or more in the ~1 KB of HTML between the opener and the About heading: headed Chromium keeps the
  old page about 4.1 s, then shows flat #121114 until #about-h arrives, where live shows a half-built page. No fix
  keeps rel=expect; judged too rare to block.
- If the first picture fails to load, its alt text sits on the ground and blur at 1.03-2.04:1 (live 5.5-12.2:1).
  To fix next (M7c), invisible when pictures load.

After the push: livecheck-m7b.sh 66/66 (livecheck-m7b.out): all 32 product pages, home, contact, 404, site.css and
site.js byte-identical to the tree; the expect line and one id="about-h" on 32/32 live pages, no html style line;
noindex meta, X-Robots-Tag (pages, /img/, /brand/) and robots.txt Disallow kept; /brand/ now
`public, max-age=3600, must-revalidate`. live-smoke.js: 16 cold switches at 10 Mbps on the live site (4 pieces,
desktop and phone), 0 frames with a flat box, every picture loaded, 0 errors (live-smoke.out).
