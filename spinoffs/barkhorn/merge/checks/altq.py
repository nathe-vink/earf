import json, sys, re
import numpy as np
from PIL import Image
d = sys.argv[1]; rows = json.load(open(d + '/rows.json'))
def lum(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
res = []
for r in rows:
    a = np.asarray(Image.open(f"{d}/{r['tag']}-a.png").convert('RGB')).astype(int); b = np.asarray(Image.open(f"{d}/{r['tag']}-b.png").convert('RGB')).astype(int)
    ink = [int(x) for x in re.findall(r'\d+', r['ink'])[:3]]; li = lum(ink)
    allc = []; lines = []
    for (x0, y0, x1, y1) in r['quads']:
        x0, y0 = max(0, int(round(x0))), max(0, int(round(y0))); x1, y1 = min(a.shape[1], int(round(x1))), min(a.shape[0], int(round(y1)))
        if x1 <= x0 or y1 <= y0: continue
        keep = np.ones((y1 - y0, x1 - x0), bool)
        for (cx0, cy0, cx1, cy1) in r.get('cover', []):
            keep[max(0, int(cy0) - y0):max(0, int(np.ceil(cy1)) - y0), max(0, int(cx0) - x0):max(0, int(np.ceil(cx1)) - x0)] = False
        if not keep.any(): continue
        bg = lum(b[y0:y1, x0:x1][keep]); c = (np.maximum(li, bg) + .05) / (np.minimum(li, bg) + .05)
        allc.append(c); lines.append(round(float(np.median(c)), 2))
    if not allc: res.append(dict(tag=r['tag'], med=None)); continue
    c = np.concatenate(allc)
    res.append(dict(tag=r['tag'], med=round(float(np.median(c)), 3), p10=round(float(np.percentile(c, 10)), 3), lines=lines))
json.dump(res, open(d + '/res.json', 'w'))
ok = [x for x in res if x['med'] is not None]
for k in ('med', 'p10'):
    v = sorted(x[k] for x in ok); print(k, 'min', v[0], 'median', v[len(v) // 2], 'max', v[-1])
print('cases', len(res), 'no quads', [x['tag'] for x in res if x['med'] is None])
print('lowest 5 by p10:'); [print(' ', x['tag'], x['p10'], 'med', x['med'], 'lines', x['lines']) for x in sorted(ok, key=lambda x: x['p10'])[:5]]
print('under 4.5:', len([x for x in ok if x['p10'] < 4.5]), 'under 3:', len([x for x in ok if x['p10'] < 3]))
