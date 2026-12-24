# For each recorded switch: per frame, the first-picture box's mean color and spread; a frame is "flat" if the box is a single color (spread < 3).
import json, sys, os, glob
from PIL import Image, ImageStat
root = sys.argv[1]; rows = json.load(open(f'{root}/smoke.json')); bad = 0
for r in rows:
    d = f"{root}/{r['p']}-{r['a']}-{r['b']}-{r['w']}"; x, y, w, h = r['box']
    fl = []; n = 0
    for fp in sorted(glob.glob(f'{d}/f*.png')):
        im = Image.open(fp).convert('RGB'); W, H = im.size
        bx = (max(0,int(x+w*0.1)), max(0,int(y+h*0.1)), min(W,int(x+w*0.9)), min(H,int(y+min(h*0.9, H-y-1))))
        if bx[3] - bx[1] < 20: continue
        st = ImageStat.Stat(im.crop(bx)); spread = max(st.stddev); n += 1
        if spread < 3: fl.append((os.path.basename(fp), [round(v) for v in st.mean], round(spread,2)))
    bad += bool(fl)
    print(f"{r['p']:10} {r['a']:>6}->{r['b']:<6} {r['w']:>4}  frames {n:3}  flat-box frames {len(fl)}  loaded {r['loaded']}  aboutH {r['aboutH']}  html bg '{r['htmlBg']}'  errors {len(r['errs'])}", (fl[:2] if fl else ''))
print('SWITCHES WITH A FLAT BOX:', bad, 'of', len(rows))
