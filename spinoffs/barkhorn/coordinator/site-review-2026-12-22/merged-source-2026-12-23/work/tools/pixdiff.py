# Pixel compare of pixshot.js screenshots, pair by pair, the header globe masked (the union of both pages' boxes,
# rounded outwards). /usr/bin/python3 pixdiff.py <pairs.json> <out.json>
# pairs.json: [{ label, a: <dir/id>, b: <dir/id> }] (the .png and .json of each)
import sys, json, math
import numpy as np
from PIL import Image
pairs = json.load(open(sys.argv[1]))
res = []
for p in pairs:
    ia, ib = Image.open(p['a'] + '.png').convert('RGB'), Image.open(p['b'] + '.png').convert('RGB')
    ja, jb = json.load(open(p['a'] + '.json')), json.load(open(p['b'] + '.json'))
    r = dict(label=p['label'], size_a=ia.size, size_b=ib.size, imgs=(ja['n'], jb['n']),
             not_loaded=(ja['notLoaded'], jb['notLoaded']), errs=(ja['errs'], jb['errs']), masked=None)
    if ia.size != ib.size:
        r.update(diff_px=None, verdict='size differs')
        res.append(r); continue
    a, b = np.asarray(ia).astype(int), np.asarray(ib).astype(int)
    d = np.abs(a - b).max(axis=2)
    keep = np.ones(d.shape, bool)
    boxes = [m for m in (ja['mask'], jb['mask']) if m]
    for x, y, w, h in boxes:
        x0, y0, x1, y1 = math.floor(x), math.floor(y), math.ceil(x + w), math.ceil(y + h)
        keep[max(0, y0):y1, max(0, x0):x1] = False
    if boxes:
        r['masked'] = [[round(v, 1) for v in m] for m in boxes]
    bad = (d > 0) & keep
    r['diff_px'] = int(bad.sum())
    r['diff_px_in_mask'] = int(((d > 0) & ~keep).sum())
    if r['diff_px']:
        ys, xs = np.nonzero(bad)
        r['diff_box'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        r['max_channel_diff'] = int(d[bad].max())
    r['verdict'] = 'same' if r['diff_px'] == 0 and not any(r['not_loaded']) else 'DIFFERENT' if r['diff_px'] else 'pictures missing'
    res.append(r)
json.dump(res, open(sys.argv[2], 'w'), indent=1)
same = sum(1 for r in res if r['verdict'] == 'same')
print(f'{len(res)} pairs: {same} same, {len(res) - same} not')
for r in res:
    if r['verdict'] != 'same':
        print('  ', r['label'], r['verdict'], r.get('diff_px'), r.get('diff_box'), r.get('max_channel_diff'), r['not_loaded'], r['errs'])
print('pictures per page:', min(min(r['imgs']) for r in res), '-', max(max(r['imgs']) for r in res),
      '| pages with a picture not loaded:', sum(1 for r in res if any(r['not_loaded'])),
      '| pixels inside the masks that differed (not counted):', sum(r.get('diff_px_in_mask', 0) for r in res))
