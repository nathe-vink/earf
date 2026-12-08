#!/bin/bash
# F2 (record): does the black inside also move Haze's glow? Haze's hero, half size, 96 spp, its live settings, the FINAL lamp
# with COLLAR_PAINT=0 (H0, inside black) and without it (H1, the inside as before). Same pours (the default, 2026-11-21).
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
F=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric CLEAR_BOND=1 SWEEP_TOP=5)
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
DCAM='((0.04,-0.66,0.98),(0.0,-0.05,0.34),45.0)'
r() { o=$1; shift; [ -s $D/$o ] && return; t0=$(date +%s); env "${F[@]}" "$@" "${LIT[@]}" "${NH[@]}" DOMECAM="$DCAM" DENOISE=1 LAMP_OUT=$D/t-$o python3.11 lamp_site.py dome-violet --samples 96 --scale 0.5 > $D/${o%.png}.log 2>&1 && mv $D/t-$o $D/$o; echo "$o $(( $(date +%s) - t0 )) s $(date -u +%T)"; }
r H0-black.png COLLAR_PAINT=0
r H1-before.png
echo "HAZE-END $(date -u +%T)"
