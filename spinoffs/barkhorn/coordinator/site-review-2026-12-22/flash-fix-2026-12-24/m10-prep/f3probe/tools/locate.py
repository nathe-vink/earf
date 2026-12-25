# find where a page screenshot sits inside a full-screen grab; prints {"x":..,"y":..,"err":..,"full_err":..}
# (m8d-frames: patch chosen where the screenshot is most textured, so a flat area cannot match anywhere; the match is
# verified on the whole screenshot, and the next most textured patch is tried if the whole image does not agree)
import sys, json
import numpy as np
from PIL import Image
t = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.int16)
f = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.int16)
th, tw = t.shape[:2]; fh, fw = f.shape[:2]
ph, pw = 64, 96
cands = []
for py in range(0, th - ph, 32):
    for px in range(0, tw - pw, 48):
        cands.append((float(t[py:py + ph, px:px + pw].std()), py, px))
cands.sort(reverse=True)
out = None
for sd, py, px in cands[:6]:
    P = t[py:py + ph, px:px + pw]; best = None
    for y in range(0, fh - th + 1):
        row = f[y + py:y + py + ph]
        for x in range(0, min(fw - tw, 60) + 1):
            e = np.abs(row[:, x + px:x + px + pw] - P).mean()
            if best is None or e < best[0]: best = (e, x, y)
        if best[0] < 0.3: break
    e, x, y = best
    full_err = float(np.abs(f[y:y + th, x:x + tw] - t).mean())
    out = {'x': int(x), 'y': int(y), 'err': round(float(e), 3), 'full_err': round(full_err, 3), 'patch': [py, px], 'std': round(sd, 1)}
    if full_err < 3: break
print(json.dumps(out))
