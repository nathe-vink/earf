# A close-up strip of one region across a screencast's frames, at chosen page times (nearest frame to each).
# python3 closeup.py <cast dir> <out.png> <x> <y> <w> <h> <scale> <t0> <t1> <step> [label]
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from analyze import colour_k, mono_j
cast, out = sys.argv[1], sys.argv[2]
x, y, w, h, sc = map(int, sys.argv[3:8])
t0, t1, step = map(float, sys.argv[8:11])
label = sys.argv[11] if len(sys.argv) > 11 else ''
d = json.load(open(os.path.join(cast, 'samples.json')))
frames = sorted(d['frames'], key=lambda f: f['ms'])
S = d['rec']['s']
def state(t):
    s = min(S, key=lambda s: abs(s['ts'] - t))
    fl, sp = s.get('fl'), s.get('spin')
    fk = colour_k(fl['bp']) if fl else None
    j = mono_j(sp['bp']) if sp and sp['vis'] == 'visible' and s['tg'] and s['tg']['vis'] == 'visible' else None
    op = float(fl['op']) if fl else 0.0
    return fk, j, op, s['sp'] is not None
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except Exception:
    font = ImageFont.load_default()
ts = []
t = t0
while t <= t1 + 1e-6:
    ts.append(t); t += step
cw, ch = w * sc, h * sc
sheet = Image.new('RGB', (len(ts) * (cw + 6) + 6, ch + 70 + (22 if label else 0)), (250, 250, 250))
dr = ImageDraw.Draw(sheet)
if label:
    dr.text((6, 4), label, fill=(20, 20, 20), font=font)
oy = 24 if label else 4
for i, t in enumerate(ts):
    f = min(frames, key=lambda f: abs(f['ms'] - t))
    im = Image.open(os.path.join(cast, 'frames', f['name'])).convert('RGB').crop((x, y, x + w, y + h)).resize((cw, ch), Image.NEAREST)
    sheet.paste(im, (6 + i * (cw + 6), oy))
    fk, j, op, sp = state(f['ms'])
    txt = f"{f['ms'] - t0:+.0f} ms"
    txt2 = (f"colour {fk} x{op:.2f}" if fk is not None and op > 0.004 else 'no flyer') + ('' if j is None else f" / mono {j}")
    dr.text((6 + i * (cw + 6), oy + ch + 4), txt, fill=(20, 20, 20), font=font)
    dr.text((6 + i * (cw + 6), oy + ch + 22), txt2, fill=(60, 60, 60), font=font)
    dr.text((6 + i * (cw + 6), oy + ch + 40), 'ground on' if sp else '', fill=(60, 60, 60), font=font)
sheet.save(out)
print(out, sheet.size)
