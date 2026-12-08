PHOTOMETRY, INSIDE BLACK (2026-12-08 13:32-13:36 UTC; phot.sh). The FINAL lamp (HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1
CAP_BLACK=dielectric COLLAR_PAINT=0 CLEAR_BOND=1 SWEEP_TOP=5), the default pours (the owner's, 2026-11-21; what the
masters use). Method as 2026-11-16 final-mix G4: launch/isphere.py (lm, BOUNCES=64, 128 spp); LUXPROBE on the table
0.5 m below the rim, paper #9A9A9A (albedo 0.323), LUX_SPAN=1.4, 256 spp; points are 40 mm squares, 0.3/0.6 m the mean
of +x and -x. Raw lines: <tint>.txt.

Tint   | lm out (below/above, down %)    | lux centre / 0.3 m / 0.6 m
-------|---------------------------------|---------------------------
Ember  |  257.2 (159.8/ 97.3, 62 % down) |  195 / 141 / 50
Dust   |  281.7 (168.9/112.8, 60 % down) |  201 / 144 / 51
Acid   |  322.4 (184.2/138.2, 57 % down) |  201 / 144 / 53
Poison |  196.7 (138.3/ 58.5, 70 % down) |  197 / 141 / 49
Ice    |  219.6 (145.8/ 73.8, 66 % down) |  200 / 143 / 50
Haze   |  196.0 (137.2/ 58.8, 70 % down) |  198 / 141 / 49
Fog    |  414.7 (218.8/195.9, 53 % down) |  202 / 144 / 55
Smoke  |  178.2 (130.7/ 47.4, 73 % down) |  199 / 143 / 49

Control, Ember, the same flags without COLLAR_PAINT=0 (the inside as before): 401.8 lm (270.0/131.8);
lux 450 / 270 / 81. So inside black, in this model, takes the centre from 450 to 195 lux (-57 %) and the lm by a third.
