# K1 alt-text check, per glyph: in each shot, the glyph cores are the pixels within 40 levels of the ink; each connected
# group (a glyph or part of one, 6 px or more, outside the broken-picture icon) is measured against the median colour of a
# ring 2-4 px around it (outside every glyph): WCAG contrast. Per pair: the worst glyph and the median glyph; M7C vs NEW.
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
rec = json.load(open(sys.argv[1] + '/rec.json'))
def lum(c):
    c = np.asarray(c, float) / 255; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4); return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
def cr(a, b): la, lb = lum(a), lum(b); return (max(la, lb) + .05) / (min(la, lb) + .05)
out = {}
for r in rec:
    if not r.get('file'): continue
    im = np.asarray(Image.open(r['file']).convert('RGB')).astype(int); s = r['dsf']
    ink = [int(v) for v in r['ink'][r['ink'].index('(') + 1:-1].split(',')[:3]]
    m = np.abs(im - ink).max(2) < 40
    m[:int(24 * s), :int(24 * s)] = False                      # the broken-picture icon
    lab, n = nd.label(m); allg = nd.binary_dilation(m, iterations=int(2 * s))
    vals = []
    for k, sl in enumerate(nd.find_objects(lab), 1):
        comp = lab[sl] == k
        if comp.sum() < 6 * s * s: continue
        if sl[0].stop - sl[0].start > 22 * s or sl[1].stop - sl[1].start > 60 * s: continue   # not a glyph: a dark or light area of the blur itself
        y0, y1, x0, x1 = max(0, sl[0].start - 8), sl[0].stop + 8, max(0, sl[1].start - 8), sl[1].stop + 8
        c = lab[y0:y1, x0:x1] == k
        ring = nd.binary_dilation(c, iterations=int(4 * s)) & ~allg[y0:y1, x0:x1]
        if ring.sum() < 4: continue
        bg = np.median(im[y0:y1, x0:x1][ring], 0); vals.append(cr(ink, bg))
    key = (r['vp'], r['page'], r['src']); out.setdefault(key, {})[r['tree']] = (round(min(vals), 2), round(float(np.median(vals)), 2), len(vals), round(float(np.percentile(vals, 10)), 2)) if vals else None
trees = sorted({r['tree'] for r in rec}); bad = []; worse = []
for k, v in sorted(out.items()):
    line = f"{k[0]:5s} {k[1]:16s} {k[2].split('/')[-1]:30s} " + '  '.join(f"{t}: " + (f"min {v[t][0]:5.2f} med {v[t][1]:5.2f} n {v[t][2]:3d}" if v.get(t) else 'none') for t in trees)
    print(line)
    for t in trees:
        if t != 'M7C' and v.get(t) and v[t][0] < 4.5: bad.append(line)
        if t != 'M7C' and v.get(t) and v.get('M7C') and v[t][0] < v['M7C'][0] - 0.05: worse.append(line)
print(f"\n{len(out)} pairs (page x picture x viewport); NEW worst glyph under 4.5:1: {len(bad)}; NEW worse than M7C (worst glyph): {len(worse)}")
for t in trees: print(t, 'worst glyph overall', min(v[t][0] for v in out.values() if v.get(t)), 'worst median', min(v[t][1] for v in out.values() if v.get(t)))
