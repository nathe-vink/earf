# f3probe evidence: crops around the lazy picture box: old page as pressed | the given frames | new page at rest.
# usage: evid95.py <rundir> <out.png> [frame indices; default: the bad frames from ana.json, else the 3 frames after reveal]
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D, OUT = sys.argv[1], sys.argv[2]
A = json.load(open(os.path.join(D, 'ana.json'))); M = json.load(open(os.path.join(D, 'meta.json')))
W, H = M['W'], M['H']; rows = {r['i']: r for r in A['rows']}
want = [int(x) for x in sys.argv[3:]] or sorted({r['i'] for r in A['rows'] for q in r['b'] if q['kind'] != 'ok'})
if not want:
    fi = [r['i'] for r in A['rows'] if r['dO'] > 0.4][:3]; want = fi
i0 = min(rows) - 2; last = max(rows)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'cap.mkv'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
F = {}; i = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i in want or i in (i0, last): F[i] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    i += 1
p.wait()
bx = A['summary']['boxes'][0]['r']
y0 = max(0, bx[1] - (60 if W > 1000 else 120)); y1 = min(H, bx[3]); x0, x1 = 0, W
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
panels = [('old page as pressed', F[i0])] + [(f"frame {k}: {rows[k]['t']:.0f} ms after the press, fade alpha {rows[k]['a']:.2f}, box {rows[k]['b'][0]['kind']} dev {rows[k]['b'][0]['dev']}", F[k]) for k in want if k in F] + [('new page at rest', F[last])]
ph = y1 - y0; pw = x1 - x0; sc = 1 if pw <= 1300 else 0.5
im = Image.new('RGB', (int(pw * sc), int((ph * sc + 26) * len(panels))), (255, 255, 255)); d = ImageDraw.Draw(im)
for j, (lab, fr) in enumerate(panels):
    y = int(j * (ph * sc + 26))
    d.text((6, y + 4), lab, font=font, fill=(0, 0, 0))
    crop = Image.fromarray(fr[y0:y1, x0:x1]);
    if sc != 1: crop = crop.resize((int(pw * sc), int(ph * sc)), Image.LANCZOS)
    im.paste(crop, (0, y + 24))
    d.rectangle([int((bx[0] - x0) * sc), y + 24 + int((bx[1] - y0) * sc), int((bx[2] - x0) * sc) - 1, y + 24 + int((bx[3] - y0) * sc) - 1], outline=(255, 0, 0))
im.save(OUT)
print(OUT, 'frames', want)
