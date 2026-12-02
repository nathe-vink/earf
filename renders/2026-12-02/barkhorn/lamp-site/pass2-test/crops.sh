#!/bin/bash
# Pass v2, step 1 addendum (the coordinator, 00:58 UTC): the top only (BORDER, the same camera and settings as test.sh),
# once in the live pictures' metallic black (CAP_BLACK=metal) and once in V12-13's dielectric black, side by side.
cd /home/user/earf/spinoffs/barkhorn/companions
D=/home/user/earf/renders/2026-12-02/barkhorn/lamp-site/pass2-test
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
DCAM='((0.04,-0.66,0.98),(0.0,-0.05,0.34),45.0)'
for cb in metal dielectric; do
  t0=$(date +%s)
  env "${LIT[@]}" "${NH[@]}" HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=$cb DOMECAM="$DCAM" DENOISE=1 BORDER=0.33,0.67,0.76,1.0 \
    LAMP_OUT=$D/top-crop-$cb.png python3.11 lamp_site.py dome-red --samples 576 --scale 1.0 > $D/audit/crop-$cb.log 2>&1
  echo "crop $cb $(( $(date +%s) - t0 )) s"
done
