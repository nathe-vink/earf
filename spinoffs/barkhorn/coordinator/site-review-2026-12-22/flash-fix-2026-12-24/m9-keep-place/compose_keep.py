# Owner clip: keep-your-place fade. Real speed (tap Dust, tap Acid, Back), then the first switch 8x slower.
# usage: compose_keep.py <rundir> <out.mp4> <still.jpg>
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D, OUT, STILL = sys.argv[1:4]
W, H = 780, 1328
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'cap.mkv'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
n = len(F)
small = F[:, ::4, ::4].astype(np.int16)
dprev = np.array([0.0] + [float(np.abs(small[i] - small[i - 1]).mean()) for i in range(1, n)])
moving = dprev > 0.6
# change segments
segs = []; i = 0
while i < n:
    if moving[i]:
        j = i
        while j + 1 < n and (moving[j + 1] or (j + 2 < n and moving[j + 2])): j += 1
        segs.append((i, j)); i = j + 1
    else: i += 1
m = []
for a, b in segs:
    if m and a - m[-1][1] <= 5: m[-1] = (m[-1][0], b)
    else: m.append((a, b))
segs = m
print('frames', n, 'segments', segs)
assert len(segs) >= 3, segs
(a1, b1), (a2, b2), (a3, b3) = segs[0], segs[1], segs[2]
# check the back: every frame in the back segment should be the acid page (before) or the dust page (after), nothing else
before, after = F[a3 - 2].astype(np.int16), F[min(n - 1, b3 + 6)].astype(np.int16)
odd = []
for k in range(a3, b3 + 1):
    e1 = float(np.abs(F[k].astype(np.int16) - before).mean()); e2 = float(np.abs(F[k].astype(np.int16) - after).mean())
    if min(e1, e2) > 1.0: odd.append((k, round(e1, 2), round(e2, 2)))
print('back frames', a3, b3, 'frames that are neither page:', odd)
PW, PH = 546, 930; PADX, TOP, BOT = 28, 92, 64
CW = PADX * 2 + PW; CH = TOP + PH + BOT; CW += CW % 2; CH += CH % 2
FB = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 24)
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
FL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
def card(i, sub, label):
    im = Image.new('RGB', (CW, CH), (246, 245, 242)); d = ImageDraw.Draw(im)
    d.text((PADX, 18), 'Phone, scrolled down to the colors', font=FB, fill=(17, 17, 17))
    d.text((PADX, 54), sub, font=FS, fill=(70, 70, 70))
    ph = Image.fromarray(F[i]).resize((PW, PH), Image.LANCZOS); im.paste(ph, (PADX, TOP))
    d.rectangle([PADX - 1, TOP - 1, PADX + PW, TOP + PH], outline=(200, 198, 194))
    if label: d.text((PADX, TOP + PH + 18), label, font=FL, fill=(180, 40, 20))
    return np.asarray(im)
frames = []
A, B = max(0, a1 - 30), min(n, b3 + 50)
for i in range(A, B):
    lab = 'Tap Dust' if a1 - 4 <= i < a1 + 50 else ('Tap Acid' if a2 - 4 <= i < a2 + 50 else ('Back' if a3 - 4 <= i < a3 + 50 else ''))
    frames.append(card(i, 'Real speed', lab))
frames += [frames[-1]] * 30
for i in range(a1 - 6, b1 + 8):
    frames += [card(i, '8 times slower', 'Tap Dust')] * 8
frames += [frames[-1]] * 36
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', '60', '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f in frames: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
# still: before / halfway / after for the first switch
mid = a1 + int(np.argmin([abs(float(np.abs(F[k].astype(np.int16) - (F[a1 - 1].astype(np.int16) + F[b1 + 3].astype(np.int16)) / 2).mean())) for k in range(a1, b1 + 1)]))
pw, ph = 390, 664
st = Image.new('RGB', (PADX * 2 + pw * 3 + 2 * 24, 70 + ph + 56), (246, 245, 242)); d = ImageDraw.Draw(st)
d.text((PADX, 20), 'Tap Dust, scrolled down to the colors', font=FB, fill=(17, 17, 17))
for j, (i, lab) in enumerate([(a1 - 1, 'Before'), (mid, 'Halfway'), (b1 + 3, 'After')]):
    x = PADX + j * (pw + 24)
    st.paste(Image.fromarray(F[i]).resize((pw, ph), Image.LANCZOS), (x, 70)); d.rectangle([x - 1, 69, x + pw, 70 + ph], outline=(200, 198, 194))
    d.text((x, 70 + ph + 16), lab, font=FS, fill=(40, 40, 40))
st.save(STILL, quality=90)
print('first switch frames', a1, b1, '(', b1 - a1 + 1, 'frames ) mid', mid, 'clip frames', len(frames), 'canvas', CW, CH)
