#!/bin/bash
# Pass v2, step 1 (the coordinator, 2026-12-02): one test frame, the site's main view (final/hemisphere-ember.png, made by
# 2026-11-16 final-mix/mix.sh's G1 loop), with the owner's top: A without the lock, the v8 hanging, HEMI_COLLAR_CAP=1, and
# V13's dielectric black (CAP_BLACK's default). Everything else as mix.sh drew the live frame.
cd /home/user/earf/spinoffs/barkhorn/companions
D=/home/user/earf/renders/2026-12-02/barkhorn/lamp-site/pass2-test
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
DCAM='((0.04,-0.66,0.98),(0.0,-0.05,0.34),45.0)'
V2=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric)
t0=$(date +%s)
[ -s $D/audit/hemisphere-ember.txt ] || env "${LIT[@]}" "${NH[@]}" "${V2[@]}" DOMECAM="$DCAM" AUDIT=1 MASK=$D/audit/hemisphere-ember-mask.png python3.11 lamp_site.py dome-red > $D/audit/hemisphere-ember.txt 2>&1
t1=$(date +%s); echo "audit $((t1-t0)) s"
env "${LIT[@]}" "${NH[@]}" "${V2[@]}" DOMECAM="$DCAM" DENOISE=1 LAMP_OUT=$D/hemisphere-ember-v2.png python3.11 lamp_site.py dome-red --samples 576 --scale 1.0 > $D/audit/render.log 2>&1
t2=$(date +%s); echo "render $((t2-t1)) s"
