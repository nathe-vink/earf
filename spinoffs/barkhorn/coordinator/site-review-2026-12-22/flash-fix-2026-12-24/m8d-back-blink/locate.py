# find where a page screenshot sits inside a full-screen grab (patch match); prints {"x":..,"y":..,"err":..}
import sys, json
import numpy as np
from PIL import Image
t = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.int16)
f = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.int16)
th, tw = t.shape[:2]; fh, fw = f.shape[:2]
py, px = th // 3, tw // 4; P = t[py:py + 96, px:px + 160]
best = None
for y in range(0, fh - th + 1, 1):
    row = f[y + py:y + py + 96]
    for x in range(0, min(fw - tw, 60) + 1):
        e = np.abs(row[:, x + px:x + px + 160] - P).mean()
        if best is None or e < best[0]: best = (e, x, y)
    if best and best[0] < 0.5: break
e, x, y = best
full_err = float(np.abs(f[y:y + th, x:x + tw] - t).mean())
print(json.dumps({'x': int(x), 'y': int(y), 'err': round(float(e), 3), 'full_err': round(full_err, 3)}))
