# (M9) the restore blink: after the chip switch (scrolled ember > dust), back restores ember from the cache. Every frame
# between the last dust frame and the first frame equal to the scrolled ember is counted; any of them that is not dust
# or scrolled ember (the page's top, or a mix) is a blink frame. Also: the frames of the forward restore likewise.
import sys, json, subprocess, numpy as np
rows = []
for d in sys.argv[1:]:
    info = json.load(open(d + '/marks.json')); W = info['W']; fw, fh = W['width'] - 40, W['height'] - 120
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/v.mkv', '-vf', 'crop=%d:%d:20:180' % (fw, fh), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    n = len(raw) // (fw * fh); F = np.frombuffer(raw[:n * fw * fh], np.uint8).reshape(n, fh, fw)[:, ::2, ::2].astype(np.float32)
    diff = np.array([0] + [np.abs(F[i] - F[i - 1]).mean() for i in range(1, n)])
    seg = []; s = 0
    for i in range(1, n):
        if diff[i] > 0.5: seg.append((s, i - 1)); s = i
    seg.append((s, n - 1)); st = [(a, b) for a, b in seg if b - a >= 20]
    if len(st) < 5: print(d.split('/')[-1], 'recording incomplete (stable runs %d of 5, %d frames): not counted' % (len(st), n)); continue
    top, scr, dust = F[st[0][1]], F[st[1][1]], F[st[2][1]]
    def lab(i):
        ds = [np.abs(F[i] - r).mean() for r in (top, scr, dust)]; k = int(np.argmin(ds)); return ('top', 'scrolled', 'dust')[k] if ds[k] < 1.5 else 'mix'
    # back: from the end of the dust run to the start of the next stable run (scrolled ember)
    a, b = st[2][1] + 1, st[3][0]; back = [lab(i) for i in range(a, b + 1)]
    bad = [x for x in back if x not in ('dust', 'scrolled')]
    # forward: from the end of that run to the next stable run (dust)
    fw_ = [lab(i) for i in range(st[3][1] + 1, st[4][0] + 1)] if len(st) > 4 else []
    badf = [x for x in fw_ if x not in ('dust', 'scrolled')]
    rows.append((d.split('/')[-1], len(bad), len(badf)))
    print(d.split('/')[-1], 'back frames', ' '.join(back) or '-', '| blink frames', len(bad), '| forward blink frames', len(badf))
print('runs with a blink on back:', sum(1 for r in rows if r[1]), '/', len(rows), ' frames:', sum(r[1] for r in rows), ' | on forward:', sum(1 for r in rows if r[2]), '/', len(rows))
