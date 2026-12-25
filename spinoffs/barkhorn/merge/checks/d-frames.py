# classify every frame of OUT/v.mkv against references taken from stable moments: ember top, ember scrolled, dust top
import sys, json, subprocess, numpy as np
d = sys.argv[1]; info = json.load(open(d + '/marks.json')); W = info['W']; w, h = W['width'] + 40, W['height'] + 200
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/v.mkv', '-vf', 'crop=%d:%d:20:%d' % (W['width'] - 40, W['height'] - 120, 180), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
fw, fh = W['width'] - 40, W['height'] - 120; n = len(raw) // (fw * fh); F = np.frombuffer(raw[:n * fw * fh], np.uint8).reshape(n, fh, fw)[:, ::2, ::2].astype(np.float32)
# frame changes: find runs of identical frames to locate the stable references by order of appearance
diff = np.array([0] + [np.abs(F[i] - F[i - 1]).mean() for i in range(1, n)])
# references: frame 30 (top), the last frame before the first big change after scrolling, etc. -> use marks relative order
seg = []; s = 0
for i in range(1, n):
    if diff[i] > 0.5: seg.append((s, i - 1)); s = i
seg.append((s, n - 1)); stable = [(a, b) for a, b in seg if b - a >= 20]
print('frames', n, 'stable runs', stable)
names = ['top', 'scrolled', 'dust']; refs = [F[stable[0][1]], F[stable[1][1]], F[stable[2][1]]]
lab = []
for i in range(n):
    dist = [np.abs(F[i] - r).mean() for r in refs]; k = int(np.argmin(dist)); lab.append(names[k] if dist[k] < 1.5 else 'mix(%s)' % '/'.join('%.0f' % x for x in dist))
# print the label sequence, run-length encoded
out = []; prev = None; cnt = 0
for l in lab:
    if l == prev: cnt += 1
    else:
        if prev: out.append('%s x%d' % (prev, cnt))
        prev, cnt = l, 1
out.append('%s x%d' % (prev, cnt)); print(' | '.join(out)); print('scroll after back', info['sy'])
