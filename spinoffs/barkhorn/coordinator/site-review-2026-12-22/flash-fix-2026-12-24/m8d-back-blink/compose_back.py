# Owner clip: one phone-size run (switch color from partway down, then back) at real speed, then the back moment 8x slower.
# usage: compose_back.py <rundir> <out.mp4> <still.jpg>
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D, OUT, STILL = sys.argv[1:4]
W, H = 780, 1328
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'cap.mkv'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
q = json.load(open(os.path.join(D, 'seq.json'))); seq = q['seq']; s1 = q['s1']
tap = next(k for k in range(len(seq)) if seq[k] != 'scrolled')          # first frame after the tap
bk = s1[1] + 1                                                           # first frame after the back press
blink = [k for k in range(bk, len(seq)) if seq[k] == 'top']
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
A, B = max(0, tap - 30), min(len(F), bk + 66)
for i in range(A, B):
    lab = 'Tap Dust' if tap - 2 <= i < tap + 46 else ('Back' if bk - 1 <= i < bk + 46 else '')
    frames.append(card(i, 'Real speed', lab))
frames += [frames[-1]] * 30
for i in range(bk - 7, bk + 12):
    lab = '1 frame (1/60 of a second)' if i in blink else ('Back' if i >= bk - 1 else '')
    c = card(i, '8 times slower', lab)
    frames += [c] * 8
frames += [frames[-1]] * 36
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', '60', '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f in frames: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
# still: before / the blink / after
pw, ph = 390, 664
st = Image.new('RGB', (PADX * 2 + pw * 3 + 2 * 24, 70 + ph + 56), (246, 245, 242)); d = ImageDraw.Draw(st)
d.text((PADX, 20), 'Going back, frame by frame', font=FB, fill=(17, 17, 17))
for j, (i, lab) in enumerate([(bk - 1, 'Before'), (blink[0], '1 frame'), (blink[-1] + 1, 'Next frame')]):
    x = PADX + j * (pw + 24)
    st.paste(Image.fromarray(F[i]).resize((pw, ph), Image.LANCZOS), (x, 70)); d.rectangle([x - 1, 69, x + pw, 70 + ph], outline=(200, 198, 194))
    d.text((x, 70 + ph + 16), lab, font=FS, fill=(40, 40, 40))
st.save(STILL, quality=90)
print('tap', tap, 'back', bk, 'blink', blink, 'frames', len(frames), 'canvas', CW, CH)
