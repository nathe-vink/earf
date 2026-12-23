# Aligns a recordVideo file with the page's own clock: reads the globe's pose in each video frame before the flight (the
# 200 px flyer in the middle of the ground, matched against the 120 colour tiles), looks up when the page drew that pose
# (samples.json), and takes the median offset. Writes align.json: the page time of the video's first frame, the
# landing in video seconds.
# python3 align.py <rec dir> <img dir with globe-frames-*.webp> [--box=620,350,200]
import sys, os, json, glob
import numpy as np
from PIL import Image
R, IMG = sys.argv[1], sys.argv[2]
bx = [a for a in sys.argv if a.startswith('--box=')]
X, Y, P = map(int, (bx[0][6:] if bx else '620,350,200').split(','))
d = json.load(open(os.path.join(R, 'samples.json')))
S = d['rec']['s']
sys.path.insert(0, os.path.dirname(__file__))
from analyze import colour_k
ground = np.array([244, 241, 236], float) if not d.get('dark') else np.array([16, 15, 18], float)
sheets = [Image.open(os.path.join(IMG, f'globe-frames-{i}.webp')).convert('RGBA') for i in range(4)]
tiles = []
for k in range(120):
    s = sheets[k // 30]; j = k % 30
    t = s.crop(((j % 6) * 240, (j // 6) * 240, (j % 6) * 240 + 240, (j // 6) * 240 + 240)).resize((P, P), Image.LANCZOS)
    a = np.asarray(t).astype(float)
    tiles.append(a[..., :3] * a[..., 3:] / 255 + ground * (1 - a[..., 3:] / 255))
tiles = np.array(tiles)
# when each pose was drawn on the page (before the flight)
flight = next(s['ts'] for s in S if s['fl'] and s['fl']['box'] and abs(s['fl']['box'][0] - X) > 0.05)
drawn = {}
for s in S:
    if s['ts'] >= flight: break
    k = colour_k(s['fl']['bp']) if s.get('fl') else None
    if k is not None:
        drawn.setdefault(k, [s['ts'], s['ts']]); drawn[k][1] = s['ts']
fs = sorted(glob.glob(os.path.join(R, 'fr', 'f*.png')))
offs = []
for i, f in enumerate(fs):
    vt = i / 25 * 1000
    a = np.asarray(Image.open(f).convert('RGB').crop((X, Y, X + P, Y + P))).astype(float)
    err = np.abs(tiles - a[None]).mean(axis=(1, 2, 3))
    k = int(err.argmin())
    if err[k] > 12 or k not in drawn:
        continue
    t0, t1 = drawn[k]
    # the page drew pose k from t0 until the next pose; the video frame shows it some time in that span
    offs.append(((t0 + t1 + 33.3) / 2) - vt)
    if len(offs) >= 20 or vt > flight - 200: break
off = float(np.median(offs))
land = next(s['ts'] for s in S if s['fl'] and s['sp'] is None)
res = dict(video_start_page_ms=round(off, 1), matched_frames=len(offs), spread_ms=round(float(np.percentile(offs, 90) - np.percentile(offs, 10)), 1),
           landing_page_ms=land, landing_video_s=round((land - off) / 1000, 3), video_s=len(fs) / 25)
json.dump(res, open(os.path.join(R, 'align.json'), 'w'))
print(json.dumps(res))
