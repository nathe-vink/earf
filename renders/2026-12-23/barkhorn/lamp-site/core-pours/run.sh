#!/bin/bash
# CORE IN THE OWNER'S POURS (the owner, 2026-12-23 18:01 UTC via the coordinator: "yes re-render the cores in the new
# colors"): every Core picture on the site again from HEAD 654afbd7a3, whose defaults carry the 21 Nov pours and the 20-21 Nov
# base, each with its live recipe unchanged but for the code, and each single and the row with an unlit match (LIGHTS_OFF=1:
# the lamp's LED at 0, lamp_site.py 847/849; nothing else). Masters only, staged here; never final/.
#   core-<tint>, core-<tint>-unlit: final-mix/mix.sh G3 (5fa6ef946): ORBCAM, LIT + NC, STUDIO 0.5, EV -1, 256 spp, one pass,
#     no denoiser; fit (RGBA kept unless over 5 MB).
#   core-row, core-row-unlit: 2026-11-17 step2.sh: lamps-orbs, its LIT (with DENOISE=1) + NC, STUDIO 0.5, EV -1, 256 spp;
#     fit (RGB when the alpha is opaque).
#   core-row-day: mix.sh's DAY rig: lamps-orbs, 256 spp, the lamps off by that rig; mix.sh's fit.
# One picture per job: ONLY=<name> run.sh. Each writes its audit (AUDIT=1, the live way), then the frame; reruns skip both.
[ -n "$ONLY" ] || { echo "ONLY=<name> required"; exit 2; }
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
mkdir -p $D/audit $D/masks
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)                     # mix.sh
LITR=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' EXR=0 DENOISE=1)                          # step2.sh
NC=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,1.3)' 'FILL_AIM=(0.0,1.0,1.3)' FILL_W=0.25 WORLD='#FFD4A5' WORLD_STR=0.38)
DAY=(PAPER='#9A9A9A' WORLD='#BDA999' EXR=0 WB=5000 STUDIO_K=5000 LIGHTS_OFF=1 STUDIO=12 EV=-1 KEY_STRIP=3.0,0.5 'KEY_POS=(0.0,-0.6,2.0)' 'KEY_AIM=(0,0,0.10)' STUDIO_OFF=fill WORLD_STR=2.8)
ORB='((0.09,-0.86,0.21),(0.0,0.0,0.10),70.0)'
fit() { python3 -c "
from PIL import Image; import os,sys
p, rgb = sys.argv[1], sys.argv[2] == 'rgb'; im=Image.open(p)
if (rgb or os.path.getsize(p)>5e6) and im.mode=='RGBA' and im.getchannel('A').getextrema()==(255,255): im=im.convert('RGB')
im.save(p,optimize=True); print(p, im.size, im.mode, os.path.getsize(p))" "$1" "$2"; }
one() { n=$1; f=$2; s=$3; m=$4; shift 4; [ "$ONLY" = "$n" ] || return 0
  [ -s $D/$n.png ] && { echo "$n done"; return 0; }
  [ -s $D/audit/$n.txt ] || { env "$@" AUDIT=1 MASK=$D/masks/$n.png python3.11 lamp_site.py $f > $D/audit/$n.tmp 2>&1; mv $D/audit/$n.tmp $D/audit/$n.txt; }
  t0=$(date +%s)
  env "$@" LAMP_OUT=$D/$n.tmp.png python3.11 lamp_site.py $f --samples $s --scale 1.0 > $D/audit/$n.log 2>&1 && mv $D/$n.tmp.png $D/$n.png && fit $D/$n.png $m
  echo "$n $(( $(date +%s) - t0 )) s $(date -u +%T)" | tee -a $D/times.txt
}
for kv in red:ember orange:dust amber:acid green:poison blue:ice violet:haze ice:fog black:smoke; do k=${kv%%:*}; t=${kv##*:}
  one core-$t orb-$k 256 keep "${LIT[@]}" "${NC[@]}" STUDIO=0.5 EV=-1 ORBCAM="$ORB"
  one core-$t-unlit orb-$k 256 keep "${LIT[@]}" "${NC[@]}" STUDIO=0.5 EV=-1 ORBCAM="$ORB" LIGHTS_OFF=1
done
one core-row lamps-orbs 256 rgb "${LITR[@]}" "${NC[@]}" STUDIO=0.5 EV=-1
one core-row-unlit lamps-orbs 256 rgb "${LITR[@]}" "${NC[@]}" STUDIO=0.5 EV=-1 LIGHTS_OFF=1
one core-row-day lamps-orbs 256 keep "${DAY[@]}"
echo "JOB-END $ONLY $(date -u +%T)"
