#!/bin/bash
# The critic's majors on Ember (the coordinator, 2026-12-07 04:53): A the cutaway's clear-shell slot, B the shade's
# brightness with the lamp off. Cheap tests on today's lamp (pass2's PASS2 flags, inside white) toggling what changed
# since the live masters (2026-11-17): CLEAR_CLOSE (2026-11-21) and LIP_CLOSE (2026-11-20). Resumable: skips done files.
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
PASS2=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric)
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
B2=(PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0 DENOISE=1)
OFF=(WB=5000 STUDIO_K=5000 LIGHTS_OFF=1 STUDIO=12 KEY_STRIP=3.0,0.5 'KEY_POS=(0.0,-0.5,2.2)' 'KEY_AIM=(0,0,0.55)' STUDIO_OFF=fill 'DOMECAM=((0.0,-1.04,0.55),(0.0,0.0,0.55),90.0)')
r() { o=$D/$1.png; f=$2; sp=$3; sc=$4; shift 4; [ -s $o ] && return; t=$(date +%s); env "$@" LAMP_OUT=$o python3.11 lamp_site.py $f --samples $sp --scale $sc > ${o%.png}.log 2>&1; echo "$(basename $o) $(( $(date +%s)-t )) s"; }
for v in "now" "clear0 CLEAR_CLOSE=0" "lip0 LIP_CLOSE=0" "both0 CLEAR_CLOSE=0 LIP_CLOSE=0"; do set -- $v; n=$1; shift
  r off-$n dome-red 128 0.25 "${B2[@]}" "${OFF[@]}" "${PASS2[@]}" "$@"
done
for v in "now" "clear0 CLEAR_CLOSE=0"; do set -- $v; n=$1; shift
  r cut-$n cutaway 96 0.5 "${LIT[@]}" DENOISE=1 "${PASS2[@]}" "$@"
  r cut-$n-nodn cutaway 96 0.5 "${LIT[@]}" DENOISE=0 "${PASS2[@]}" "$@"
done
echo TESTS-DONE
