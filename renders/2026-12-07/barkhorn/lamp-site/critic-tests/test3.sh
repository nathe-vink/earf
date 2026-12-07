#!/bin/bash
# Round 3 (2026-12-07): the cutaway's slot at 4x the samples (384, half size, denoised): do the grey blobs (the paper
# seen through the closed clear foot and the rim) resolve into a clean image with samples? Resumable.
D=$(cd "$(dirname "$0")" && pwd); cd /home/user/earf/spinoffs/barkhorn/companions
PASS2=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric)
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
o=$D/cut-now-384.png; [ -s $o ] || env "${LIT[@]}" DENOISE=1 "${PASS2[@]}" LAMP_OUT=$o python3.11 lamp_site.py cutaway --samples 384 --scale 0.5 > ${o%.png}.log 2>&1
echo TESTS3-DONE
