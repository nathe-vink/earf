#!/bin/bash
# THE CORD-ONLY PASS (the owner, 2026-12-08 about 23:16 UTC: "Yes cord alone"; the coordinator's plan 23:16): the final-black
# pass (renders/2026-12-07/.../final-black/run.sh, copied below unchanged but for this header and FINAL) with the lamp
# hung from its cord alone: CORD_STRAIGHT=1 (top A's cord-only meshes, no cables, the cord straight on the axis). Staging:
# this folder only, never final/; final-black/ stays as the record. Ember below (hemisphere-ember-below) is not re-rendered.
# THE FINAL PASS, inside black (the owner's pick, 2026-12-07 22:41 UTC; the coordinator's release 22:42): every live
# Hemisphere master (33) re-rendered with the owner's lamp, each at its own live settings, into this staging folder,
# never final/. The lamp (FINAL): top A, no lock, the v8 hanging, HEMI_COLLAR_CAP=1, CAP_BLACK=dielectric, COLLAR_PAINT=0
# (inside black), CLEAR_BOND=1 (the foot bonded to the rim), SWEEP_TOP=5 (the paper's back to 5 m).
# One master per job: ONLY=<name> run.sh (required). Each: its audit (AUDIT=1, the live way), ten overlapping strips
# (resumable), joined by pass2/join.py at the height the audit prints (FRAMESIZE), RGBA with Blender's chunks.
# The live settings, by source: Ember and Acid/Ice/Haze, Smoke's hero: 2026-11-16 final-mix/mix.sh; Smoke's direct and
# under: 2026-11-10 final/smoke.sh (HV = mix's LIT + DENOISE=1); Dust/Poison/Fog hero and direct, the row, the cluster:
# 2026-11-17 step2.sh (LIT2), the cluster's CORD_TOP and Ember in use's CORD_TOP/CANOPY: 2026-11-25 support/fix.sh;
# Dust/Poison/Fog under: mix.sh's (the coordinator, 22:46; their live ones views.sh's, bare).
[ -n "$ONLY" ] || { echo "ONLY=<master> required"; exit 2; }
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
J=/home/user/earf/renders/2026-12-06/barkhorn/lamp-site/pass2/join.py
L=/home/user/earf/renders/2026-11-12/barkhorn/lamp-site/legible
mkdir -p $D/strips $D/audit $D/masks
FINAL=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric COLLAR_PAINT=0 CLEAR_BOND=1 SWEEP_TOP=5 CORD_STRAIGHT=1)
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
LIT2=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' EXR=0 DENOISE=1)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
DCAM='((0.04,-0.66,0.98),(0.0,-0.05,0.34),45.0)'; DIR='((0.0,-1.04,0.55),(0.0,0.0,0.55),90.0)'
UND='((0.287,-0.496,0.10),(0.0,0.0,0.52),60.0)'; BELOW='((0.0,0.0,0.03),(0.0,0.0,0.5),50.0)'
OFF=(WB=5000 STUDIO_K=5000 LIGHTS_OFF=1 STUDIO=12 KEY_STRIP=3.0,0.5 'KEY_POS=(0.0,-0.5,2.2)' 'KEY_AIM=(0,0,0.55)' STUDIO_OFF=fill 'DOMECAM=((0.0,-1.04,0.55),(0.0,0.0,0.55),90.0)')
CAP=(WB=5000 STUDIO_K=5000 LIGHTS_OFF=1 STUDIO=8 KEY_STRIP=3.0,0.6 'KEY_POS=(0.0,0.9,1.5)' 'KEY_AIM=(0,0,0.62)' 'DOMECAM=((0.12,-0.60,0.73),(0.0,0.0,0.645),100.0)')
RIM=(WB=4000 STUDIO_K=4000 EV=-3.5 'DOMECAM=((0.15,-0.50,0.43),(0.0,-0.05,0.535),100.0)')
B2=(PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0 DENOISE=1)
spp() { [ "$1" = red ] && echo $(( $2 * 3 )) || echo $2; }    # mix.sh: Ember at 3x
# one(name, frame, spp, env...): the audit, the ten strips (STRIPS to split), the join
one() { n=$1; f=$2; s=$3; shift 3; [ "$ONLY" = "$n" ] || return 0
  [ -s $D/$n.png ] && { echo "$n done"; return 0; }
  [ -s $D/audit/$n.txt ] || { env "$@" "${FINAL[@]}" AUDIT=1 MASK=$D/masks/$n.png python3.11 lamp_site.py $f > $D/audit/$n.tmp 2>&1; mv $D/audit/$n.tmp $D/audit/$n.txt; }
  SD=$D/strips/$n; mkdir -p $SD
  for k in ${STRIPS:-0 1 2 3 4 5 6 7 8 9}; do o=$SD/s$k.png; [ -s $o ] && continue
    b=$(python3 -c "k=$k; print(f'0,1,{max(0.0, k/10-0.012):.4f},{min(1.0, (k+1)/10+0.012):.4f}')"); t0=$(date +%s)
    env "$@" "${FINAL[@]}" BORDER=$b LAMP_OUT=$SD/t$k.png python3.11 lamp_site.py $f --samples $s --scale 1.0 > $SD/s$k.log 2>&1 && mv $SD/t$k.png $o
    echo "$n strip $k $(( $(date +%s) - t0 )) s $(date -u +%T)" | tee -a $D/strips/times.txt
  done
  for k in 0 1 2 3 4 5 6 7 8 9; do [ -s $SD/s$k.png ] || return 0; done
  H=$(awk '$1=="FRAMESIZE"{print $3}' $D/audit/$n.txt); [ -n "$H" ] || { echo "JOIN FAIL $n: no FRAMESIZE in its audit"; return 1; }
  python3 $J $SD $D/$n.png $H > $D/strips/join-$n.txt || { cat $D/strips/join-$n.txt; return 1; }; tail -1 $D/strips/join-$n.txt
}
# Ember (mix.sh G1 and G2; the in-use picture fix.sh's)
one hemisphere-ember dome-red $(spp red 192) "${LIT[@]}" "${NH[@]}" DOMECAM="$DCAM" DENOISE=1
one hemisphere-ember-direct dome-red $(spp red 128) "${LIT[@]}" "${NH[@]}" DENOISE=1 DOMECAM="$DIR"
one hemisphere-ember-under dome-red $(spp red 128) "${LIT[@]}" DENOISE=1 DOMECAM="$UND"
one hemisphere-ember-off dome-red 128 "${B2[@]}" "${OFF[@]}"
one hemisphere-ember-cap dome-red 128 "${B2[@]}" "${CAP[@]}"
one hemisphere-ember-rim dome-red 192 "${B2[@]}" "${RIM[@]}" FSTOP=4 'FOCUS=(0.0,-0.095,0.50)'
one hemisphere-ember-below dome-red 192 "${LIT[@]}" DOMECAM="$BELOW" STUDIO_OFF=key DENOISE=1
one cutaway-raw cutaway 192 "${LIT[@]}" DENOISE=1
if [ "$ONLY" = cutaway-raw ] && [ -s $D/cutaway-raw.png ]; then
  [ -s $D/hemisphere-ember-cutaway.png ] || python3 $L/label.py $D/cutaway-raw.png $D/audit/cutaway-raw.txt $D/hemisphere-ember-cutaway.png
  [ -s $D/hemisphere-ember-cutaway-phone.png ] || python3 $L/label.py $D/cutaway-raw.png $D/audit/cutaway-raw.txt $D/hemisphere-ember-cutaway-phone.png phone
fi
one hemisphere-ember-inuse inuse 256 "${LIT[@]}" DENOISE=1 ROOM_FILL=6 EV=-0.5 CORD_TOP=2.35 CANOPY=1
# Acid, Ice, Haze (mix.sh G1); Smoke (its hero mix.sh's; direct and under smoke.sh's HV, the same set)
for kv in amber:acid blue:ice violet:haze black:smoke; do k=${kv%%:*}; t=${kv##*:}
  one hemisphere-$t dome-$k 192 "${LIT[@]}" "${NH[@]}" DOMECAM="$DCAM" DENOISE=1
  one hemisphere-$t-direct dome-$k 128 "${LIT[@]}" "${NH[@]}" DENOISE=1 DOMECAM="$DIR"
  one hemisphere-$t-under dome-$k 128 "${LIT[@]}" DENOISE=1 DOMECAM="$UND"
done
# Dust, Poison, Fog (step2.sh's hero and direct; their under mix.sh's, not views.sh's bare: README)
for kv in orange:dust green:poison ice:fog; do k=${kv%%:*}; t=${kv##*:}
  one hemisphere-$t dome-$k 192 "${LIT2[@]}" "${NH[@]}" DOMECAM="$DCAM"
  one hemisphere-$t-direct dome-$k 128 "${LIT2[@]}" "${NH[@]}" DOMECAM="$DIR"
  one hemisphere-$t-under dome-$k 128 "${LIT[@]}" DENOISE=1 DOMECAM="$UND"   # mix.sh's under (the coordinator, 22:46: all eight match)
done
# the row and the cluster (step2.sh; the cluster's CORD_TOP fix.sh's)
one hemisphere-row lamps-domes 768 "${LIT2[@]}" "${NH[@]}"
one hemisphere-cluster cluster 512 "${LIT2[@]}" STUDIO_OFF=key,fill WORLD='#FFD4A5' WORLD_STR=1.0 CORD_TOP=1.75 RUN_CAPS=0 CABLE_STRAIGHT=1   # F3, the coordinator 14:58
echo "JOB-END $ONLY $(date -u +%T)"
