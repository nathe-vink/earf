#!/bin/bash
# Pass v2, step 2 (the coordinator, 2026-12-06 20:59 UTC: the owner keeps the top's inside white): every live Hemisphere
# master re-rendered with the owner's lamp, each with its own live settings (2026-11-16 final-mix/mix.sh; the in-use
# picture from 2026-11-25 support/fix.sh), into this staging folder, never final/. The lamp (PASS2): top A, no lock, the
# v8 hanging, HEMI_COLLAR_CAP=1, CAP_BLACK=dielectric, COLLAR_PAINT at its default (painted).
# Each frame: its audit (AUDIT=1, the live way), then ten overlapping strips (BORDER), each kept as it finishes, joined at
# the nominal lines; a restart costs one strip. Resumable: rerun it. Each frame twice (2026-12-06 21:02): inside-white/
# (COLLAR_PAINT=1) and inside-black/ (COLLAR_PAINT=0).
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
L=/home/user/earf/renders/2026-11-12/barkhorn/lamp-site/legible
mkdir -p $D/strips
PASS2=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric)
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
DCAM='((0.04,-0.66,0.98),(0.0,-0.05,0.34),45.0)'; DIR='((0.0,-1.04,0.55),(0.0,0.0,0.55),90.0)'
UND='((0.287,-0.496,0.10),(0.0,0.0,0.52),60.0)'; BELOW='((0.0,0.0,0.03),(0.0,0.0,0.5),50.0)'
OFF=(WB=5000 STUDIO_K=5000 LIGHTS_OFF=1 STUDIO=12 KEY_STRIP=3.0,0.5 'KEY_POS=(0.0,-0.5,2.2)' 'KEY_AIM=(0,0,0.55)' STUDIO_OFF=fill 'DOMECAM=((0.0,-1.04,0.55),(0.0,0.0,0.55),90.0)')
CAP=(WB=5000 STUDIO_K=5000 LIGHTS_OFF=1 STUDIO=8 KEY_STRIP=3.0,0.6 'KEY_POS=(0.0,0.9,1.5)' 'KEY_AIM=(0,0,0.62)' 'DOMECAM=((0.12,-0.60,0.73),(0.0,0.0,0.645),100.0)')
RIM=(WB=4000 STUDIO_K=4000 EV=-3.5 'DOMECAM=((0.15,-0.50,0.43),(0.0,-0.05,0.535),100.0)')
B2=(PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0 DENOISE=1)
spp() { [ "$1" = red ] && echo $(( $2 * ${RED_X:-3} )) || echo $2; }
# one(name, frame, spp, env...): the audit, the ten strips, the join
one() { V=$1; n=$2; f=$3; s=$4; shift 4; O=$D/inside-$V; X=$([ $V = black ] && echo COLLAR_PAINT=0 || echo COLLAR_PAINT=1)
  mkdir -p $O/audit $D/masks/$V
  [ -s $O/$n.png ] && return 0
  [ -n "$ONLY" ] && [ "$ONLY" != "$V:$n" ] && return 0   # ONLY=white:frame runs that one frame (one bounded job each)
  [ -s $O/audit/$n.txt ] || { env "$@" "${PASS2[@]}" $X AUDIT=1 MASK=$D/masks/$V/$n.png python3.11 lamp_site.py $f > $O/audit/$n.tmp 2>&1; mv $O/audit/$n.tmp $O/audit/$n.txt; }
  SD=$D/strips/$V-$n; mkdir -p $SD
  for k in ${STRIPS:-0 1 2 3 4 5 6 7 8 9}; do o=$SD/s$k.png; [ -s $o ] && continue
    b=$(python3 -c "k=$k; print(f'0,1,{max(0.0, k/10-0.012):.4f},{min(1.0, (k+1)/10+0.012):.4f}')"); t0=$(date +%s)
    env "$@" "${PASS2[@]}" $X BORDER=$b LAMP_OUT=$SD/t$k.png python3.11 lamp_site.py $f --samples $s --scale 1.0 > $SD/s$k.log 2>&1 && mv $SD/t$k.png $o
    echo "$V $n strip $k $(( $(date +%s) - t0 )) s $(date -u +%T)" | tee -a $D/strips/times.txt
  done
  for k in 0 1 2 3 4 5 6 7 8 9; do [ -s $SD/s$k.png ] || return 0; done   # STRIPS split a frame: join once all are in
  python3 - $SD $O/$n.png <<'PY'
import sys
from PIL import Image
S, out = sys.argv[1], sys.argv[2]
ims = [Image.open(f'{S}/s{k}.png') for k in range(10)]
W = ims[0].size[0]; H = round(ims[4].size[1] / 0.124); ov = round(0.012 * H)
mode = 'RGBA' if any(i.mode == 'RGBA' for i in ims) else 'RGB'
c = Image.new(mode, (W, H))
tops = [round(H * (1 - min(1.0, (k + 1) / 10 + 0.012))) for k in range(10)]
for k in range(10):                                   # full strips first (no gaps from rounding)
    c.paste(ims[k].convert(mode), (0, tops[k]))
for k in range(10):                                   # then each trimmed to its nominal lines
    t = ov if k < 9 else 0; b = ov if k > 0 else 0
    c.paste(ims[k].convert(mode).crop((0, t, W, ims[k].size[1] - b)), (0, tops[k] + t))
c.save(out, optimize=True); print(out, c.size)
PY
}
# same(name, frame, env...): a quick pair (32 spp, quarter size, no denoiser, Cycles' fixed seed) white and black; prints
# the largest difference in 8-bit levels. 1 or under: the frame is rendered once and copied (the owner's rule)
same() { n=$1; f=$2; shift 2; q=$D/strips/same-$n; mkdir -p $q
  for V in white black; do X=$([ $V = black ] && echo COLLAR_PAINT=0 || echo COLLAR_PAINT=1)
    [ -s $q/$V.png ] || env "$@" "${PASS2[@]}" $X DENOISE=0 LAMP_OUT=$q/$V.png python3.11 lamp_site.py $f --samples 32 --scale 0.25 > $q/$V.log 2>&1; done
  python3 -c "
from PIL import Image; import numpy as np
a=np.asarray(Image.open('$q/white.png').convert('RGB')).astype(int); b=np.asarray(Image.open('$q/black.png').convert('RGB')).astype(int)
print(int(abs(a-b).max()))"; }
pair() { n=$1; f=$2; s=$3; shift 3
  if [ -n "$TRY_SAME" ]; then d=$(same $n $f "$@"); echo "$n white-black max diff $d" | tee -a $D/strips/same.txt
    if [ "$d" -le 1 ]; then one white $n $f $s "$@"; mkdir -p $D/inside-black/audit; cp $D/inside-white/$n.png $D/inside-black/$n.png; cp $D/inside-white/audit/$n.txt $D/inside-black/audit/$n.txt; echo "$n: one render (within 1 level), copied to inside-black" >> $D/same-as-white.txt; return; fi; fi
  one white $n $f $s "$@"; one black $n $f $s "$@"; }
# Ember, both insides (the coordinator, 21:02 UTC): the hero black first (its white is the test frame, copied); then each
# other frame white then black. Off and cap (lamp off) are tested for a difference first.
one black hemisphere-ember dome-red $(spp red 192) "${LIT[@]}" "${NH[@]}" DOMECAM="$DCAM" DENOISE=1
echo HERO-PAIR-DONE $(date -u +%T)
pair hemisphere-ember-direct dome-red $(spp red 128) "${LIT[@]}" "${NH[@]}" DENOISE=1 DOMECAM="$DIR"
pair hemisphere-ember-under dome-red $(spp red 128) "${LIT[@]}" DENOISE=1 DOMECAM="$UND"
TRY_SAME=1 pair hemisphere-ember-off dome-red 128 "${B2[@]}" "${OFF[@]}"
TRY_SAME=1 pair hemisphere-ember-cap dome-red 128 "${B2[@]}" "${CAP[@]}"
pair hemisphere-ember-rim dome-red 192 "${B2[@]}" "${RIM[@]}" FSTOP=4 'FOCUS=(0.0,-0.095,0.50)'
pair hemisphere-ember-below dome-red 192 "${LIT[@]}" DOMECAM="$BELOW" STUDIO_OFF=key DENOISE=1
pair cutaway-raw cutaway 192 "${LIT[@]}" DENOISE=1
for V in white black; do O=$D/inside-$V; [ -s $O/cutaway-raw.png ] || continue
  [ -s $O/hemisphere-ember-cutaway.png ] || python3 $L/label.py $O/cutaway-raw.png $O/audit/cutaway-raw.txt $O/hemisphere-ember-cutaway.png
  [ -s $O/hemisphere-ember-cutaway-phone.png ] || python3 $L/label.py $O/cutaway-raw.png $O/audit/cutaway-raw.txt $O/hemisphere-ember-cutaway-phone.png phone
done
pair hemisphere-ember-inuse inuse 256 "${LIT[@]}" DENOISE=1 ROOM_FILL=6 EV=-0.5 CORD_TOP=2.35 CANOPY=1
echo EMBER-DONE $(date -u +%T)
