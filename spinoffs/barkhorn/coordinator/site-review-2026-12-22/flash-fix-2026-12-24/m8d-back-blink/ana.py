# classify every frame of a rec_back.js run: 'top' (FROM at scroll 0), 'scrolled' (FROM at its chip scroll), 'dust' (the colour
# switched to, taken from the long still stretch before back), else 'fade'/'other'. Reports the forward and back sequences.
# usage: ana.py <rundir>...   (prints one line per run, writes seq.json)
import sys, os, json, subprocess
import numpy as np
from PIL import Image
for D in sys.argv[1:]:
    W, H = 780, 1328
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'cap.mkv'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    g = lambda a: a[::2, ::2].astype(np.int16)
    R = {k: g(np.asarray(Image.open(os.path.join(D, k + '.png')).convert('RGB'))) for k in ('top', 'scrolled')}
    d = [0.0] + [float(np.abs(g(F[i]) - g(F[i - 1])).mean()) for i in range(1, len(F))]
    # stable runs
    runs, cur = [], [0, 0]
    for i in range(1, len(F)):
        if d[i] < 0.6: cur[1] = i
        else: runs.append(tuple(cur)); cur = [i, i]
    runs.append(tuple(cur))
    long = [r for r in runs if r[1] - r[0] >= 20]
    # the switched-to colour: the longest still stretch that is not 'scrolled'
    cand = [r for r in long if np.abs(g(F[(r[0] + r[1]) // 2]) - R['scrolled']).mean() > 6]
    s1 = max(cand, key=lambda r: r[1] - r[0])
    R['dust'] = g(F[(s1[0] + s1[1]) // 2])
    seq = []
    for i in range(len(F)):
        x = g(F[i]); dd = {k: float(np.abs(x - v).mean()) for k, v in R.items()}
        k = min(dd, key=dd.get); seq.append(k if dd[k] < 3 else 'other')
    def rl(a, b):
        out = []
        for i in range(a, b):
            if out and out[-1][0] == seq[i]: out[-1][1] += 1
            else: out.append([seq[i], 1])
        return ' '.join(f'{k}x{n}' for k, n in out)
    fwd = rl(0, s1[0] + 3); bk = rl(s1[1] - 2, len(F))
    blink = 0; seen_dust = False; i = s1[1]
    for i in range(s1[1], len(F)):
        if seq[i] == 'top': blink += 1
    json.dump({'seq': seq, 's1': s1}, open(os.path.join(D, 'seq.json'), 'w'))
    print(f"{os.path.basename(D)} frames {len(F)} | fwd: {fwd} | back: {bk} | top frames after back: {blink}")
