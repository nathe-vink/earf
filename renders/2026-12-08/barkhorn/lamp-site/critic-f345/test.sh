#!/bin/bash
# The final-black critic's F5, F3, F4 (the coordinator, 2026-12-08 13:50): quick tests, not finals.
# A: the cutaway, the cord left whole (section() now skips 'cord-v6' too), half size, 64 spp.
# B0/B1: the cluster's top (x 0.15-0.55, the top 12 %), full size, 128 spp: the cable runs as built (RUN_CAPS=1) and open (0).
# C: the cluster, half size, 128 spp, RUN_CAPS=0 and CLUSTER_ROT=green:270 (Poison's cables front to back).
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
FINAL=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric COLLAR_PAINT=0 CLEAR_BOND=1 SWEEP_TOP=5)
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
LIT2=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' EXR=0 DENOISE=1)
CL=("${LIT2[@]}" STUDIO_OFF=key,fill WORLD='#FFD4A5' WORLD_STR=1.0 CORD_TOP=1.75)
r() { o=$1; shift; [ -s $D/$o ] && return; t0=$(date +%s); env "${FINAL[@]}" LAMP_OUT=$D/t-$o "$@" > $D/${o%.png}.log 2>&1 && mv $D/t-$o $D/$o; echo "$o $(( $(date +%s) - t0 )) s $(date -u +%T)"; }
r A-cutaway.png "${LIT[@]}" DENOISE=1 python3.11 lamp_site.py cutaway --samples 64 --scale 0.5
r B1-caps.png "${CL[@]}" RUN_CAPS=1 BORDER=0.15,0.55,0.88,1.0 python3.11 lamp_site.py cluster --samples 128 --scale 1.0
r B0-open.png "${CL[@]}" RUN_CAPS=0 BORDER=0.15,0.55,0.88,1.0 python3.11 lamp_site.py cluster --samples 128 --scale 1.0
r C-rot.png "${CL[@]}" RUN_CAPS=0 CLUSTER_ROT=green:270 python3.11 lamp_site.py cluster --samples 128 --scale 0.5
# B2 (the coordinator, 14:26): RUN_CAPS=0 and CABLE_STRAIGHT=1 (each cable one straight line from its hub exit to CORD_TOP)
r B2-straight.png "${CL[@]}" RUN_CAPS=0 CABLE_STRAIGHT=1 BORDER=0.15,0.55,0.88,1.0 python3.11 lamp_site.py cluster --samples 128 --scale 1.0
echo "TEST-END $(date -u +%T)"
