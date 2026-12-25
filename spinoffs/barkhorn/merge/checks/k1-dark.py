# full-screen dark frames (a flat frame: colour spread under 3 levels) in the first half of each recording, by tree
import json, subprocess, numpy as np, glob, collections, sys
tot = collections.defaultdict(lambda: [0, 0, 0, []])
for d in sorted(glob.glob(sys.argv[1] + '/*')):
    info = json.load(open(d + '/marks.json')); W, H = info['W']
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/v.mkv', '-vf', f'scale={W//8}:{H//8}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n = len(raw) // (W // 8 * H // 8 * 3); F = np.frombuffer(raw[:n * (W // 8) * (H // 8) * 3], np.uint8).reshape(n, H // 8, W // 8, 3).astype(float)
    dark = [i for i in range(int(n * 0.5)) if F[i].std(axis=(0, 1)).mean() < 3]
    t = tot[d.split('/')[-1].split('-')[0]]; t[0] += 1; t[1] += len(dark); t[2] += 1 if dark else 0; t[3].append(info.get('stall'))
for k, v in sorted(tot.items()): print(k, 'runs', v[0], 'runs with a dark frame', v[2], 'dark frames', v[1], 'CPU stall ms median', sorted(x for x in v[3] if x is not None)[len(v[3]) // 2] if v[3] else '-')
