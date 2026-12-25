# the old snapshot during the forward fade's hold against the scroll-0 frame: per-frame mean and max abs difference (grey, full res)
import sys, json, subprocess, numpy as np
for d in sys.argv[1:]:
    info = json.load(open(d + '/marks.json')); W = info['W']; fw, fh = W['width'] - 40, W['height'] - 120
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/v.mkv', '-vf', 'crop=%d:%d:20:180' % (fw, fh), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    n = len(raw) // (fw * fh); F = np.frombuffer(raw[:n * fw * fh], np.uint8).reshape(n, fh, fw).astype(np.int16)
    top = F[60]; diff = [np.abs(F[i] - F[i - 1]).mean() for i in range(1, n)]
    # the scrolled run: first change after frame 60 starts it; the hold is the frames after the next change that equal top
    ch = [i + 1 for i, x in enumerate(diff) if x > 0.5 and i > 60]; s0 = ch[0]; s1 = [c for c in ch if c > s0 + 10][0]
    hold = []
    for i in range(s1, s1 + 12):
        m = np.abs(F[i] - top); hold.append((i, round(float(m.mean()), 3), int(m.max())))
    print(d.split('/')[-1], 'scrolled from', s0, 'jump at', s1, [h for h in hold if h[1] < 1.5])
