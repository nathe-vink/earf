#!/bin/bash
# Pass v2, step 1 (after two container restarts killed the whole-frame render): the same frame as test.sh, rendered in
# ten horizontal strips (BORDER, each overlapping the next by 0.012 of the frame), each saved as it finishes, so a restart
# loses one strip at most; then joined at the overlaps' middles. Then the two top crops (crops.sh). Resumable: rerun it.
cd /home/user/earf/spinoffs/barkhorn/companions
D=/home/user/earf/renders/2026-12-02/barkhorn/lamp-site/pass2-test; S=$D/strips; mkdir -p $S
LIT=(WB=4000 STUDIO_K=4000 PAPER='#9A9A9A' WORLD='#BDBDBD' EXR=0)
NH=(STUDIO_OFF=key 'FILL_POS=(0.0,0.55,2.1)' 'FILL_AIM=(0.0,1.0,2.1)' FILL_W=0.105 WORLD='#FFD4A5' WORLD_STR=0.82)
DCAM='((0.04,-0.66,0.98),(0.0,-0.05,0.34),45.0)'
V2=(HEMI_TOP=A HEMI_LOCK=0 HEMI_COLLAR_CAP=1 CAP_BLACK=dielectric)
for k in 0 1 2 3 4 5 6 7 8 9; do
  o=$S/strip-$k.png; [ -s $o ] && continue
  b=$(python3 -c "k=$k; print(f'0,1,{max(0.0, k/10-0.012):.4f},{min(1.0, (k+1)/10+0.012):.4f}')")
  t0=$(date +%s)
  env "${LIT[@]}" "${NH[@]}" "${V2[@]}" DOMECAM="$DCAM" DENOISE=1 BORDER=$b LAMP_OUT=$S/tmp-$k.png python3.11 lamp_site.py dome-red --samples 576 --scale 1.0 > $S/strip-$k.log 2>&1 && mv $S/tmp-$k.png $o
  echo "strip $k $b $(( $(date +%s) - t0 )) s" | tee -a $S/times.txt
done
python3 - "$S" "$D/hemisphere-ember-v2.png" <<'PY'
import sys
from PIL import Image
S, out = sys.argv[1], sys.argv[2]
W, H = 1600, 2000; ov = round(0.012 * H)
canvas = Image.new('RGB', (W, H))
for k in range(10):
    im = Image.open(f'{S}/strip-{k}.png').convert('RGB')
    y_bot = max(0.0, k / 10 - 0.012); y_top = min(1.0, (k + 1) / 10 + 0.012)
    top_px = round(H * (1 - y_top))                      # the strip's top row in the frame
    t = ov if k < 9 else 0                               # its extension above, under the next strip
    b = ov if k > 0 else 0                               # its extension below
    canvas.paste(im.crop((0, t, W, im.size[1] - b)), (0, top_px + t))   # each joined at the nominal line, inside both overlaps
canvas.save(out, optimize=True); print(out)
PY
bash $D/crops.sh
