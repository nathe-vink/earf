# The merged EARF design: the source the site is rebuilt from

The coordinator's mockup builder, as it stood at 20:30 UTC on 23 Dec 2026 (scratchpad e80/merge, workflow
wf_c790ea92-264, judged ready). The owner saw and approved what it builds:

- the merged design, set in the color issue's type ("Looks good", 23 Dec; the five pictures in
  `../merge-2026-12-23/`);
- live's opening, restored ("Opening looks damn good"; `../asks-2026-12-23/opening-live-and-new.mp4`);
- the Swatches color picker, option 3 ("swatches is cool"; `../asks-2026-12-23/picker-options-*.jpg`);
- the light switch on the eight Hemisphere pictures (the owner's idea; `../asks-2026-12-23/switch-*`,
  `pendants-lit-and-unlit.jpg`). Open with the owner: all eight colors, or not Poison and Smoke.

## What is here

- `src/build.py`: builds the home, the 32 product pages, four default pages and a logo sheet. Run from this folder:
  `python3 -I src/build.py` (run `python3 src/brand_assets.py` first only if `brand/small`, `brand/spin` or
  `brand/icons` must be remade; they are included).
- `src/data.json`, `src/palette.py` (colors, which logo ink on which wash), `src/chips.css` (Swatches),
  `src/site.css`, `src/site.js` (the flight, the header's turn, the switch), `src/opening-*.js`, `src/opening.css`.
- `brand/`: the brand's marks (the top-level SVGs are the same as `spinoffs/barkhorn/brand/`), the small cuts, the
  one-color spin sheets and the color icons, exported by the brand's own code.
- `fonts/`: Instrument Serif (the other faces come from the C7 site's own `fonts/`).
- `work/alts.json`: picture descriptions. `work/verify.js` (the picker's 29-width check), `work/tools`,
  `work/fix`, `work/switch-tools`: the checks the build was proven with (opening triggers and pace, ring,
  multipage turn, focus, positions, pixel compares, the pair checks, the switch in a browser).
- `unlit-webps.sha256`: the eight unlit pictures the switch shows. They are not in the record; make them as below.

## Paths to change

`build.py` reads two local copies by absolute path: `SITE` is the C7 site (r49-site-rc 239ea3f25,
`spinoffs/barkhorn/site/`): the copy and every specification are parsed from its pages and the pictures come from
its `img/rc/`; `LIVE` is live's site (main 7b1c855c) for the opening's first frame. New pictures go in
`img-add/rc/` beside `src/`, never into the C7 tree.

## The unlit pictures

From the masters on r32-lamps-final, `renders/2026-12-23/barkhorn/lamp-site/unlit/hemisphere-<tint>-direct-unlit.png`
(Ember 1cca3a5c9e to Smoke 0b50fd736d), by the same step as the lit hero pictures (site_v2/site_fix `_grain_save`):
LANCZOS to 1200 px wide, then a one-channel Gaussian of sigma 2.0 from `np.random.default_rng(7)` added to all three
channels, then WebP quality 90, method 6. Name: `hemisphere-<tint>-unlit.webp`. The same step on the lit masters
gives the live hero WebPs byte for byte, and on the unlit masters it gives `unlit-webps.sha256`.

## What the build refuses

A pair whose pictures differ in size, whose edges sit more than 0.5 px apart, whose paper is more than 4 L* apart,
or in which switching the light off adds light: an 8 x 8 px tile brighter by more than 1 L* (linear-sRGB luminance)
beyond 0.01 % of the tiles, or a 1/8 corner brighter by more than 0.5 L*, measured on the WebPs the pages show.
Also a new picture with the name of one of the site's pictures, and any figure in a caption that is not in that
page's specifications.

## Not for the site

`NEAR` and `LIGHT_SWITCH_PREVIEW` build switches from two pairs that are not real (the old OFF-rig Ember frame and
the Core row's day frame) into `scratch/`. Retire them. `logo-sheet.html` is a review page.
