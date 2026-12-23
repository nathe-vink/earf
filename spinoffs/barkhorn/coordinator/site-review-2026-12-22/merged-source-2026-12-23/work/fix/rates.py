# frame rates of a capture, per phase: the screencast's frames and the page's own drawn frames (sampler)
import json, sys
import numpy as np
d = json.load(open(sys.argv[1]))
fr = sorted(d['frames'], key=lambda f: f['ms']); S = d['rec']['s']; land = d['land']
move = next((s['ts'] for s in S if s['fl'] and s['fl']['box'] and abs(s['fl']['box'][2] - S[next(i for i, x in enumerate(S) if x['fl'] and x['fl']['box'])]['fl']['box'][2]) > 0.05), None)
t = np.array([f['ms'] for f in fr]); st = np.array([s['ts'] for s in S])
inv = sum(1 for a, b in zip(d['frames'], d['frames'][1:]) if b['ms'] < a['ms'])
print(sys.argv[1], 'land', land, 'move', move, 'frames', len(t), 'out of order', inv)
for a, b, what in ((0, move, 'wait'), (move, land, 'flight'), (land, land + 300, 'dissolve'), (land + 300, max(t[-1], st[-1]), 'after')):
    if a is None or b is None: continue
    m = (t >= a) & (t < b); ms = (st >= a) & (st < b)
    print(f'  {what:9s} {a:7.1f}-{b:7.1f}: cast {m.sum():3d} = {m.sum() / ((b - a) / 1000):5.1f}/s   page {ms.sum():3d} = {ms.sum() / ((b - a) / 1000):5.1f}/s')
