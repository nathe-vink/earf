import json, sys, re
import numpy as np
from PIL import Image
d = sys.argv[1]; rows = json.load(open(d + '/rows.json'))
def lum(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def cr(a, b): la, lb = lum(a), lum(b); return (max(la, lb) + .05) / (min(la, lb) + .05)
res = []
for r in rows:
    a = np.asarray(Image.open(f"{d}/{r['tag']}-a.png").convert('RGB')).astype(int); b = np.asarray(Image.open(f"{d}/{r['tag']}-b.png").convert('RGB')).astype(int)
    m = np.abs(a - b).max(2) > 8
    ink = [int(x) for x in re.findall(r'\d+', r['ink'])[:3]]
    if not m.any(): res.append((r['tag'], None, ink, None)); continue
    ys, xs = np.nonzero(m)
    # the text's lines: the rows the text covers, full width of the text's extent, the background there
    bg = np.median(b[ys.min():ys.max() + 1, xs.min():xs.max() + 1].reshape(-1, 3), 0)
    res.append((r['tag'], round(cr(ink, bg), 2), ink, [int(x) for x in bg]))
vals = sorted(x[1] for x in res if x[1] is not None)
print('cases', len(res), 'min', vals[0], 'median', vals[len(vals) // 2], 'max', vals[-1], 'no text found', [x[0] for x in res if x[1] is None])
print('under 4.5:', [(x[0], x[1], '#%02X%02X%02X' % tuple(x[2]), '#%02X%02X%02X' % tuple(x[3])) for x in res if x[1] is not None and x[1] < 4.5])
