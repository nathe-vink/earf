# The final pass, inside black (staging)

The owner picked inside black (2026-12-07 22:41 UTC); the coordinator released the pass at 22:42. Every live Hemisphere
master (33: Ember's ten, hero/direct/under for the other seven, the row, the cluster) re-rendered here with the owner's
lamp, never in final/. Nothing goes live until the owner has seen the set.

- **The lamp (FINAL):** HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric COLLAR_PAINT=0 CLEAR_BOND=1 SWEEP_TOP=5.
- **The settings:** each master's live script's (run.sh names them), so only the lamp changes, with one exception:
  - **Dust, Poison and Fog's under views** (the coordinator, 22:46): their live ones are still 11 Nov's, bare (views.sh:
    the default pale paper and white balance, no denoiser). Here they take mix.sh's under settings (LIT + DENOISE=1),
    as Ember, Acid, Ice, Haze and Smoke do, so all eight under views match.
- **How:** run.sh, one master per job (ONLY=<master>); each its audit, ten overlapping strips, joined by
  pass2/join.py at the audit's FRAMESIZE height, RGBA with Blender's chunks.
