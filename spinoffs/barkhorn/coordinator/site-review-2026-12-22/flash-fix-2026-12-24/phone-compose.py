#!/usr/bin/python3
# Side-by-side real-speed phone clip: with the fade (left) and without (right), synced on each tap; plus a mid-fade still.
import sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W_ = sys.argv[1]; out = sys.argv[2]; still = sys.argv[3]; LEFT = sys.argv[4] if len(sys.argv) > 4 else 'fade'
FPS, PRE, POST = 60, 0.45, 1.05
PW, PH = 360, 613
PADX, GAP, TOP, BOT = 28, 40, 100, 70
CW = PADX * 2 + PW * 2 + GAP; CH = TOP + PH + BOT; CW += CW % 2; CH += CH % 2
FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
NAMES = {'dust': 'Ember to Dust', 'ice': 'Dust to Ice', 'smoke': 'Ice to Smoke', 'fog': 'Smoke to Fog'}
def load(k):
    r = json.load(open(f'{W_}/{k}/rec.json')); fr = sorted(r['frames'], key=lambda f: f['ts']); return fr, r['presses']
takes = {'fade': load(LEFT), 'plain': load('plain')}
cache = {}
def img(path):
    if path not in cache:
        if len(cache) > 64: cache.clear()
        cache[path] = Image.open(path).convert('RGB').resize((PW, PH), Image.LANCZOS)
    return cache[path]
def at(frames, t):
    best = frames[0]
    for f in frames:
        if f['ts'] <= t: best = f
        else: break
    return best['file']
def canvas(left, right, label):
    c = Image.new('RGB', (CW, CH), (244, 242, 238)); d = ImageDraw.Draw(c)
    d.text((PADX, 18), 'Phone, scrolled down to the colors', font=FB, fill=(17, 17, 17))
    d.text((PADX, 56), 'Real speed. Tapping a color on a phone.', font=FS, fill=(60, 60, 60))
    c.paste(left, (PADX, TOP)); c.paste(right, (PADX + PW + GAP, TOP))
    d.text((PADX, TOP + PH + 12), 'With the fade', font=FS, fill=(40, 40, 40))
    d.text((PADX + PW + GAP, TOP + PH + 12), 'Without (today)', font=FS, fill=(40, 40, 40))
    d.text((PADX, TOP + PH + 38), label, font=FS, fill=(110, 110, 110))
    return c
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
nseg = len(takes['fade'][1])
for i in range(nseg):
    pf, pp = takes['fade'][1][i]['t'], takes['plain'][1][i]['t']; name = NAMES[takes['fade'][1][i]['to']]
    for k in range(int((PRE + POST) * FPS)):
        o = -PRE + k / FPS
        ff.stdin.write(canvas(img(at(takes['fade'][0], pf + o)), img(at(takes['plain'][0], pp + o)), name).tobytes())
ff.stdin.close(); ff.wait()
# the mid-fade still, first tap: the fade frame halfway between the old page and the settled new page
fr, pr = takes['fade']; t0 = pr[0]['t']
seg = [f for f in fr if t0 - 0.05 <= f['ts'] <= t0 + 1.0]
arr = lambda p: np.asarray(Image.open(p).convert('L'), float)
before, after = arr(at(fr, t0 - 0.02)), arr(seg[-1]['file'])
best, bd = None, 9
for f in seg:
    a = arr(f['file']); d1, d2 = np.abs(a - before).mean(), np.abs(a - after).mean()
    if d1 > 1 and d2 > 1:
        r = abs(d1 / (d1 + d2) - 0.5)
        if r < bd: best, bd = f, r
fp, pp = takes['plain']; tp = pp[0]['t'] + (best['ts'] - t0)
c = canvas(img(best['file']), img(at(fp, tp)), f'Ember to Dust, {int(round((best["ts"] - t0) * 1000))} ms after the tap')
c.save(still, quality=90)
print('frames', nseg * int((PRE + POST) * FPS), 'still at', round(best['ts'] - t0, 3), 's; balance', round(bd, 3))
