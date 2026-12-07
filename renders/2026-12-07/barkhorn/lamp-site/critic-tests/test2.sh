#!/bin/bash
# Round 2 of the cause tests (2026-12-07): B with the 17 Nov dye mix (POURS=mix, the live masters' loading), and the rim's
# two circles with the studio lights off (STUDIO=0) against on. Resumable.
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
PASS2=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric)
B2=(PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0 DENOISE=1)
OFF=(WB=5000 STUDIO_K=5000 LIGHTS_OFF=1 STUDIO=12 KEY_STRIP=3.0,0.5 'KEY_POS=(0.0,-0.5,2.2)' 'KEY_AIM=(0,0,0.55)' STUDIO_OFF=fill 'DOMECAM=((0.0,-1.04,0.55),(0.0,0.0,0.55),90.0)')
RIM=(WB=4000 STUDIO_K=4000 EV=-3.5 'DOMECAM=((0.15,-0.50,0.43),(0.0,-0.05,0.535),100.0)')
r() { o=$D/$1.png; f=$2; sp=$3; sc=$4; shift 4; [ -s $o ] && return; t=$(date +%s); env "$@" LAMP_OUT=$o python3.11 lamp_site.py $f --samples $sp --scale $sc > ${o%.png}.log 2>&1; echo "$(basename $o) $(( $(date +%s)-t )) s"; }
r off-poursmix dome-red 128 0.25 "${B2[@]}" "${OFF[@]}" "${PASS2[@]}" POURS=mix
r rim-now dome-red 96 0.5 "${B2[@]}" "${RIM[@]}" FSTOP=4 'FOCUS=(0.0,-0.095,0.50)' "${PASS2[@]}"
r rim-studio0 dome-red 96 0.5 "${B2[@]}" "${RIM[@]}" FSTOP=4 'FOCUS=(0.0,-0.095,0.50)' "${PASS2[@]}" STUDIO=0
echo TESTS2-DONE
