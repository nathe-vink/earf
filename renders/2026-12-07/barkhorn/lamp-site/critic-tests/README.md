# The critic's Ember review: causes (2026-12-07)

Cheap tests on today's lamp (pass2's flags, inside white) for the coordinator's 04:53 list. `test.sh`, `test2.sh`,
`test3.sh` make the PNGs here; `probe.py` names what camera rays hit (it also wrote a stray 1-sample render, removed).

- **A, the cutaway's slot.** `cut-now` against `cut-clear0` (CLEAR_CLOSE=0): the tan ribs in live were the lit opal seen
  through the clear shell's open foot; the foot was closed on 2026-11-21 (the CAD's solid). The slot now looks through
  the clear section, out its foot, across a 0.6-0.9 mm air gap (foot z 4.42-4.71, rim top 3.8), through the rim to the
  room: black, with the grey paper as the blobs. The blobs are in `cut-now-nodn` (no denoiser) and in `cut-now-384`
  (4x samples): a real image, not denoiser noise.
- **B, the shade off.** Mean R in the critic's box (quarter size): live 21.3; today 44.7; CLEAR_CLOSE=0 44.5; LIP_CLOSE=0
  44.8; both 44.5; POURS=mix (the 17 Nov dye mix the live masters used) 21.2. The owner's pours (2026-11-21: Ember's
  shade 0.7x the base dye, against 1.8x in the mix) are the whole difference.
- **Rim's circles.** `rim-now` against `rim-studio0` (STUDIO=0), high-passed: they vanish with the studio off. The
  key's and fill's elliptical softboxes reflected in the inner shells.

## Round 4, the coordinator's calls (test4.sh)

- **A, bonded.** `cut-bond` (CLEAR_BOND=1, half size, 96 spp, white): the clear shell's foot in optical contact with the
  rim, as the CAD bonds it (crystal.py, `Part('rim', ...)`, its note: the rim "closes the three layers at the mouth, bonded
  and polished with them"). The model: the shell's two walls run down from 4.71 / 4.42 to the rim's top at 3.8; the rim's
  top face under the foot passes light unbent. The grey blobs are gone; the slot reads dark, the rim's red at its edges.
  The ribs do not return (they were the open foot).
- **2, the sweep at 5 m** (SWEEP_TOP=5, SEED=1, quarter size). -under: the top-left wedge is gone (corner 0 to 26 levels,
  now 26, the paper). -direct, 3 m against 5 m: blurred difference mean 0.255 levels, against 0.239 between two seeds of
  the same 3 m frame (`direct-sweep3-seed2`); its mean 0.10 level lower: within noise, no visible change.
