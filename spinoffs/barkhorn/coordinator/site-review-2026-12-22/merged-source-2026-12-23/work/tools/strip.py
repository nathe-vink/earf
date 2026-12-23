# The still strip: moments of the opening from a lossless capture, each the top-left 960 x 600 of the 1440 x 900
# screen at 1x (where the globe turns, flies and lands), in a 4 x 2 grid with the page time under each.
# python3 strip.py <cast dir> <out.png>
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from analyze import colour_k, mono_j
cast, out = sys.argv[1], sys.argv[2]
d = json.load(open(os.path.join(cast, 'samples.json')))
S = d['rec']['s']
frames = sorted(d['frames'], key=lambda f: f['ms'])
land = next(s['ts'] for s in S if s['fl'] and s['sp'] is None)
move = next(s['ts'] for s in S if s['fl'] and s['fl']['box'] and abs(s['fl']['box'][2] - 200) > 0.05)
# the opening's first frame: the first screen the page painted with its ground and globe (not the blank before it)
t_fl = next(s['ts'] for s in S if s.get('fl'))
def painted(f):
    im = Image.open(os.path.join(cast, 'frames', f['name'])).convert('RGB')
    return im.getpixel((720, 450)) != (255, 255, 255) and im.getpixel((100, 800)) != (255, 255, 255)
first = next(f['ms'] for f in frames if f['ms'] >= t_fl - 1 and painted(f))
moments = [(first, 'first frame'), (500, 'turning on its ground'), (move + 380, 'the flight'), (move + 500, 'mid-flight'),
           (move + 620, 'the flight'), (land - 110, 'the ground closes in'), (land + 150, 'the handover'), (land + 1000, '1 s after landing')]
# the bottom row: the header globe at 4x (each pixel as four), around the landing
close = [(land - 60, 'before landing'), (land, 'landed'), (land + 60, ''), (land + 120, ''), (land + 180, ''), (land + 240, ''),
         (land + 320, 'handed over'), (land + 1000, '1 s after landing')]
ZX, ZY, ZW, ZH, Z = 30, 8, 72, 72, 4
def state(t):
    s = min(S, key=lambda s: abs(s['ts'] - t))
    fl, sp, tg = s.get('fl'), s.get('spin'), s.get('tg')
    k = colour_k(fl['bp']) if fl else None
    j = mono_j(sp['bp']) if sp and sp['vis'] == 'visible' and tg and tg['vis'] == 'visible' else None
    return k, (float(fl['op']) if fl else 0.0), j
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 22)
small = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 18)
CW, CH, GAP, LAB = 960, 600, 16, 70
ROW = ZH * Z + 80
sheet = Image.new('RGB', (4 * CW + 5 * GAP, 2 * (CH + LAB) + 3 * GAP + 44 + ROW), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
for i, (t, what) in enumerate(moments):
    f = min(frames, key=lambda f: abs(f['ms'] - t))
    im = Image.open(os.path.join(cast, 'frames', f['name'])).convert('RGB').crop((0, 0, CW, CH))
    x, y = GAP + (i % 4) * (CW + GAP), GAP + (i // 4) * (CH + LAB + GAP)
    sheet.paste(im, (x, y))
    k, op, j = state(f['ms'])
    poses = []
    if k is not None and op > 0.004:
        poses.append(f'color frame {k}' + (f' at {op:.0%}' if op < 0.999 else ''))
    if j is not None:
        poses.append(f'white frame {j}')
    dr.text((x, y + CH + 10), f"{f['ms'] / 1000:.2f} s  {what}", fill=(28, 26, 24), font=font)
    if not poses and i == 0:
        poses.append('color frame 0, the still inside the page, until the frame sheets arrive')
    dr.text((x, y + CH + 40), ' over '.join(poses) if poses else '', fill=(80, 76, 70), font=small)
y0 = 2 * (CH + LAB) + 3 * GAP
dr.text((GAP, y0), 'The header globe at 4x, around the landing (each screen pixel shown as a 4 x 4 block)', fill=(28, 26, 24), font=font)
cw = (sheet.width - GAP) // len(close) - GAP
for i, (t, what) in enumerate(close):
    f = min(frames, key=lambda f: abs(f['ms'] - t))
    im = Image.open(os.path.join(cast, 'frames', f['name'])).convert('RGB').crop((ZX, ZY, ZX + ZW, ZY + ZH)).resize((ZW * Z, ZH * Z), Image.NEAREST)
    x = GAP + i * (cw + GAP)
    sheet.paste(im, (x, y0 + 40))
    k, op, j = state(f['ms'])
    poses = []
    if k is not None and op > 0.004:
        poses.append(f'color {k}' + (f' at {op:.0%}' if op < 0.999 else ''))
    if j is not None:
        poses.append(f'white {j}')
    v = round(f['ms'] - land)
    dr.text((x, y0 + 46 + ZH * Z), (f"{v:+d} ms {what}" if v else f"0 ms {what}").rstrip(), fill=(28, 26, 24), font=small)
    dr.text((x, y0 + 68 + ZH * Z), ' over '.join(poses), fill=(80, 76, 70), font=small)
sheet.save(out, optimize=True)
print(out, sheet.size, os.path.getsize(out))
