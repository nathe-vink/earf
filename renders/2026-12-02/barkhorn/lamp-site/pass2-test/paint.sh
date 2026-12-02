#!/bin/bash
# Pass v2, the glow question (the coordinator, 02:24 UTC): is the brighter glow the collar's painted faces (v6), and what
# would painting them black instead do? Four configurations, each measured the same way:
#   todayB  today's top, the collar faces black (as every live frame drew them), the live metallic black
#   todayW  today's top, the faces painted white (v6), the live metallic black
#   AW      top A, painted white, the dielectric black (as the test frame)
#   AB      top A, the faces black (COLLAR_PAINT=0), the dielectric black: the owner's alternative
# For each: a quarter-size frame at 96 spp (the bowl and pool means, scaled to the test frame's regions), and the lux on a
# table 0.5 m below the rim (mix.sh G4's LUXPROBE, 256 spp). Full-quality crops (crops.sh's region and settings) for
# todayW (a) and AB (b). Resumable: each output is skipped once written.
cd /home/user/earf/spinoffs/barkhorn/companions
D=/home/user/earf/renders/2026-12-02/barkhorn/lamp-site/pass2-test; M=$D/paint; mkdir -p $M
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
DCAM='((0.04,-0.66,0.98),(0.0,-0.05,0.34),45.0)'
cfg() { case $1 in
  todayB) echo "HEMI_LOCK=0 CAP_BLACK=metal COLLAR_PAINT=0";;
  todayW) echo "HEMI_LOCK=0 CAP_BLACK=metal COLLAR_PAINT=1";;
  AW) echo "HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric COLLAR_PAINT=1";;
  AB) echo "HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric COLLAR_PAINT=0";; esac; }
for c in todayB todayW AW AB; do
  [ -s $M/q-$c.png ] || env "${LIT[@]}" "${NH[@]}" $(cfg $c) DOMECAM="$DCAM" DENOISE=1 LAMP_OUT=$M/q-$c.png python3.11 lamp_site.py dome-red --samples 96 --scale 0.5 > $M/q-$c.log 2>&1
  [ -s $M/lux-$c.txt ] || { env PAPER='#9A9A9A' $(cfg $c) LUX_SPAN=1.4 LUXPROBE=$M/lux-$c.exr python3.11 lamp_site.py dome-red --samples 256 2>&1 | grep -E '^LUXPTS|^LUX ' > $M/lux-$c.tmp && mv $M/lux-$c.tmp $M/lux-$c.txt; }
  echo "$c done $(date -u +%T)"
done
for c in todayW AB; do
  [ -s $D/top-crop-$c.png ] || env "${LIT[@]}" "${NH[@]}" $(cfg $c) DOMECAM="$DCAM" DENOISE=1 BORDER=0.33,0.67,0.76,1.0 \
    LAMP_OUT=$D/top-crop-$c.png python3.11 lamp_site.py dome-red --samples 576 --scale 1.0 > $M/crop-$c.log 2>&1
  echo "crop $c done $(date -u +%T)"
done
