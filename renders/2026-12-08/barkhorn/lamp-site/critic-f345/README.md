# The final-black critic's F2-F5 (2026-12-08): quick tests, not finals

The coordinator's asks of 13:50 UTC. Nothing in final/ or final-black/ was re-rendered.

- **F5, cutaway cord (fixed in code).** `section()` left only an object named `cord` whole; since the v6 hanging the cord is
  `cord-v6`, so it was bisected on y = 0. A cord bowed 21.7 mm in +y, cut on a plane, leaves a slanted, tapering wedge.
  Now every `cord*` stays whole. **A-cutaway.png** (half size, 64 spp): a round cord, its width steady to 4 px. It still
  leans about 26 px over 270 at full size: the designed bow, seen three-quarter. Live's was straight because it used the
  old straight `cord`.
- **F3, cluster cable tops.** The dark part is the CORD_TOP run (the 1/16 in steel continued straight to the ceiling); a ray
  probe puts it on its own cable's top (rim + 765.1) to 0.1 mm, so it does not float. It shaded dark because
  `primitive_cylinder_add` makes end caps, and smooth shading averages the side normals with the caps', tilting them
  along the whole run; the glint is the tilted joint. `RUN_CAPS=0` builds the run open. **B1-caps.png** vs
  **B0-open.png** (the cluster's top, full size, 128 spp): the run reads 11-13 above the joint and 24-26 below it with
  caps, and 24-28 throughout when open. The dark tip is gone.
- **F4, Poison's cables across Ember.** With no lock the cables hang at 0/180, side by side in this view. Turning Poison
  (`CLUSTER_ROT=green:270`, **C-rot.png**, half size) tucks them behind and in front of its cord, but turns the cord's
  21.7 mm bow sideways: a visible curve across Ember instead. No clean cheap fix; leaving it is the recommendation.
- **F2, Haze (record).** **H0-black.png** (inside black) vs **H1-before.png** (the inside as before), same pours, half size:
  the glow's brightest 1 % is 209/160/210 vs 212/164/213, and the final-black master's is 209/160/211 (live's 156/108/208).
  The black inside does not move Haze's colour; the pour does. It darkens the pool on the paper.

## F5 re-rendered (2026-12-08 14:52 UTC, the coordinator's go)

cutaway-raw re-rendered into final-black/ with the fix (section() now skips exactly 'sweep', 'cord', 'cord-v6' and
'cord-run'; the cutaway has one such object, 'cord-v6', of 45), then label.py for the full and phone frames.
**F5-cord-old-new.png**: x 900-1020, y 0-300 of hemisphere-ember-cutaway.png, brightened, 2x; old left, new right. Old: the left
edge curves in toward the cap (the bisected wedge). New: parallel edges to the cap and the orange ring back where it meets
it. The silhouette at y 100 is unchanged (x 937-982 in both); 1,335 pixels differ by more than 20 levels in the frame, along
the cord's edge and inside the cut hub, where the cord now runs whole, as live's did.
