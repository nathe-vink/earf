#!/bin/bash
# Round 4 (2026-12-07, the coordinator's calls): A the cutaway with CLEAR_BOND=1 (white, half size, as cut-now); 2 the
# sweep's back at 5 m: -under (quarter size) at 3 m and 5 m, and -direct likewise to confirm no other frame changes.
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
PASS2=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric)
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
UND='((0.287,-0.496,0.10),(0.0,0.0,0.52),60.0)'; DIR='((0.0,-1.04,0.55),(0.0,0.0,0.55),90.0)'
r() { o=$D/$1.png; f=$2; sp=$3; sc=$4; shift 4; [ -s $o ] && return; t=$(date +%s); env "$@" LAMP_OUT=$o python3.11 lamp_site.py $f --samples $sp --scale $sc > ${o%.png}.log 2>&1; echo "$(basename $o) $(( $(date +%s)-t )) s"; }
r cut-bond cutaway 96 0.5 "${LIT[@]}" DENOISE=1 "${PASS2[@]}" CLEAR_BOND=1
for t in 3 5; do r under-sweep$t dome-red 128 0.25 "${LIT[@]}" DENOISE=1 DOMECAM="$UND" "${PASS2[@]}" SWEEP_TOP=$t SEED=1; done
for t in 3 5; do r direct-sweep$t dome-red 128 0.25 "${LIT[@]}" "${NH[@]}" DENOISE=1 DOMECAM="$DIR" "${PASS2[@]}" SWEEP_TOP=$t SEED=1; done
echo TESTS4-DONE
