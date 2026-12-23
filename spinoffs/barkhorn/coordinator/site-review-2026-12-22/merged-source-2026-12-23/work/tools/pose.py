# Pose match: the colour turn's frames (globe-frames-0..3.webp, 120 x 240 px) against the one-colour spin
# (brand/spin/earf-globe-black-spin.webp, 40 x 96 px). For each colour frame k and each one-colour frame j, score how
# well the one-colour seams (the gaps between discs) fall on the colour render's edges (where one disc meets another).
import sys, json
import numpy as np
from PIL import Image, ImageFilter
T8, W = sys.argv[1], sys.argv[2]
P = 240
sheets = [Image.open(f'{T8}/img/globe-frames-{i}.webp').convert('RGBA') for i in range(4)]
def cf(k):
    s = sheets[k // 30]; j = k % 30; c = j % 6; r = j // 6
    return s.crop((c * 240, r * 240, c * 240 + 240, r * 240 + 240))
ws = Image.open(f'{W}/brand/spin/earf-globe-black-spin.webp').convert('RGBA')
def of(k):
    k %= 40; c = k % 10; r = k // 10
    return ws.crop((c * 96, r * 96, c * 96 + 96, r * 96 + 96))
def edges(k):
    im = cf(k)
    a = np.asarray(im).astype(float)
    rgb = a[..., :3] * (a[..., 3:] / 255) + 255 * (1 - a[..., 3:] / 255)
    g = np.zeros(rgb.shape[:2])
    for ch in range(3):
        x = rgb[..., ch]
        gx = np.zeros_like(x); gy = np.zeros_like(x)
        gx[:, 1:-1] = x[:, 2:] - x[:, :-2]; gy[1:-1, :] = x[2:, :] - x[:-2, :]
        g += np.hypot(gx, gy)
    inside = a[..., 3] > 250
    m = Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))
    g *= (np.asarray(m) > 0)                       # only well inside the silhouette (no outline)
    return g
def seams(j, scale=1.0):
    o = of(j).resize((P, P), Image.LANCZOS)
    a = np.asarray(o)[..., 3].astype(float) / 255
    m = Image.fromarray(((a > 0.5) * 255).astype(np.uint8))
    closed = np.asarray(m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15))) > 128
    s = (closed & (a < 0.5)).astype(float)
    inner = np.asarray(m.filter(ImageFilter.MinFilter(9))) > 0
    filled = np.asarray(Image.fromarray((closed * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 0
    s *= filled
    return np.asarray(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0))).astype(float)
E = [edges(k) for k in range(120)]
Sm = [seams(j) for j in range(40)]
def z(x):
    x = x - x.mean(); n = np.sqrt((x * x).sum()); return x / n if n else x
Ez = [z(e) for e in E]; Sz = [z(s) for s in Sm]
score = np.array([[float((Ez[k] * Sz[j]).sum()) for j in range(40)] for k in range(120)])
best = score.argmax(axis=1)
off = [(int(best[k]) - k) % 40 for k in range(120)]
res = {'best_j_for_k': [int(b) for b in best], 'offset_j_minus_k_mod40': off,
       'score_at_same_index': [round(float(score[k, k % 40]), 3) for k in range(120)],
       'score_at_best': [round(float(score[k, best[k]]), 3) for k in range(120)]}
json.dump(res, open(f'{W}/work/probe/pose-scores.json', 'w'), indent=0)
from collections import Counter
print('offset histogram (j - k mod 40):', Counter(off).most_common(6))
print('k: best j, score(best) vs score(k mod 40)')
for k in list(range(0, 120, 6)):
    print(k, int(best[k]), round(float(score[k, best[k]]), 3), round(float(score[k, k % 40]), 3))
print('score profile for k=0 over j=0..39:')
print(' '.join(f'{v:.2f}' for v in score[0]))
print('score profile for k=20 over j=0..39:')
print(' '.join(f'{v:.2f}' for v in score[20]))
np.save(f'{W}/work/probe/pose-score.npy', score)
