#!/bin/bash
# Pass v2, step 2 (the coordinator, 2026-12-06 20:59 UTC: the owner keeps the top's inside white): every live Hemisphere
# master re-rendered with the owner's lamp, each with its own live settings (2026-11-16 final-mix/mix.sh; the in-use
# picture from 2026-11-25 support/fix.sh), into this staging folder, never final/. The lamp (PASS2): top A, no lock, the
# v8 hanging, HEMI_COLLAR_CAP=1, CAP_BLACK=dielectric, COLLAR_PAINT at its default (painted).
# Each frame: its audit (AUDIT=1, the live way), then ten overlapping strips (BORDER), each kept as it finishes, joined at
# the nominal lines; a restart costs one strip. Resumable: rerun it. GROUP=ember (default) or rest.
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
L=/home/user/earf/renders/2026-11-12/barkhorn/lamp-site/legible
mkdir -p $D/audit $D/masks $D/strips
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
one() { n=$1; f=$2; s=$3; shift 3
  [ -s $D/$n.png ] && return 0
  [ -s $D/audit/$n.txt ] || { env "$@" "${PASS2[@]}" AUDIT=1 MASK=$D/masks/$n.png python3.11 lamp_site.py $f > $D/audit/$n.tmp 2>&1; mv $D/audit/$n.tmp $D/audit/$n.txt; }
  mkdir -p $D/strips/$n
  for k in 0 1 2 3 4 5 6 7 8 9; do o=$D/strips/$n/s$k.png; [ -s $o ] && continue
    b=$(python3 -c "k=$k; print(f'0,1,{max(0.0, k/10-0.012):.4f},{min(1.0, (k+1)/10+0.012):.4f}')"); t0=$(date +%s)
    env "$@" "${PASS2[@]}" BORDER=$b LAMP_OUT=$D/strips/$n/t$k.png python3.11 lamp_site.py $f --samples $s --scale 1.0 > $D/strips/$n/s$k.log 2>&1 && mv $D/strips/$n/t$k.png $o
    echo "$n strip $k $(( $(date +%s) - t0 )) s $(date -u +%T)" | tee -a $D/strips/times.txt
  done
  python3 - $D/strips/$n $D/$n.png <<'PY'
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
if [ "${GROUP:-ember}" = ember ]; then
  one hemisphere-ember dome-red $(spp red 192) "${LIT[@]}" "${NH[@]}" DOMECAM="$DCAM" DENOISE=1
  one hemisphere-ember-direct dome-red $(spp red 128) "${LIT[@]}" "${NH[@]}" DENOISE=1 DOMECAM="$DIR"
  one hemisphere-ember-under dome-red $(spp red 128) "${LIT[@]}" DENOISE=1 DOMECAM="$UND"
  one hemisphere-ember-off dome-red 128 "${B2[@]}" "${OFF[@]}"
  one hemisphere-ember-cap dome-red 128 "${B2[@]}" "${CAP[@]}"
  one hemisphere-ember-rim dome-red 192 "${B2[@]}" "${RIM[@]}" FSTOP=4 'FOCUS=(0.0,-0.095,0.50)'
  one hemisphere-ember-below dome-red 192 "${LIT[@]}" DOMECAM="$BELOW" STUDIO_OFF=key DENOISE=1
  one cutaway-raw cutaway 192 "${LIT[@]}" DENOISE=1
  [ -s $D/hemisphere-ember-cutaway.png ] || python3 $L/label.py $D/cutaway-raw.png $D/audit/cutaway-raw.txt $D/hemisphere-ember-cutaway.png
  [ -s $D/hemisphere-ember-cutaway-phone.png ] || python3 $L/label.py $D/cutaway-raw.png $D/audit/cutaway-raw.txt $D/hemisphere-ember-cutaway-phone.png phone
  one hemisphere-ember-inuse inuse 256 "${LIT[@]}" DENOISE=1 ROOM_FILL=6 EV=-0.5 CORD_TOP=2.35 CANOPY=1
  echo EMBER-DONE $(date -u +%T)
fi
