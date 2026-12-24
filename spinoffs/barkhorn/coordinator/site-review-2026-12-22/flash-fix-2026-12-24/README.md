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
