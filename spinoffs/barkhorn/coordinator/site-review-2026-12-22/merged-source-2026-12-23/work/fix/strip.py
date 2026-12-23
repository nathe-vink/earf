# The still strip for the owner: eight moments of the new opening from the lossless capture (cast.js), each the top-left
# 960 x 600 of the 1440 x 900 screen at 1x (where the globe turns, flies and lands), with the time under each; below, the
# header globe at 4x around the landing, with one line.
# python3 strip.py <cast dir> <out.png>
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]
c = json.load(open(os.path.join(d, 'cast.json')))
S, land = c['rec']['s'], c['land']
fr = sorted(c['frames'], key=lambda f: f['ms'])
box0 = next(s['fl']['box'] for s in S if s.get('fl') and s['fl'].get('box'))
move = next(s['ts'] for s in S if s.get('fl') and s['fl'].get('box') and abs(s['fl']['box'][2] - box0[2]) > 0.05)
def painted(f):
    im = Image.open(os.path.join(d, 'frames', f['name'])).convert('RGB')
    return not (im.getpixel((100, 800)) == (255, 255, 255) and im.getpixel((1340, 100)) == (255, 255, 255))
first = next(f['ms'] for f in fr if painted(f))
def at(t):   # the frame on screen at page time t
    best = fr[0]
    for f in fr:
        if f['ms'] <= t + 1e-6: best = f
        else: break
    return best
moments = [first, 500, move + 300, move + 500, move + 750, land - 100, land + 150, land + 1000]
close = [land - 150, land - 75, land, land + 75, land + 150, land + 225, land + 300, land + 1000]
ZX, ZY, ZW, ZH, Z = 30, 8, 72, 72, 4
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 24)
small = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 22)
CW, CH, GAP, LAB = 960, 600, 16, 44
sheet = Image.new('RGB', (4 * CW + 5 * GAP, 2 * (CH + LAB) + 3 * GAP + 50 + ZH * Z + 44), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
INK = (28, 26, 24)
for i, t in enumerate(moments):
    f = at(t)
    im = Image.open(os.path.join(d, 'frames', f['name'])).convert('RGB').crop((0, 0, CW, CH))
    x, y = GAP + (i % 4) * (CW + GAP), GAP + (i // 4) * (CH + LAB + GAP)
    sheet.paste(im, (x, y))
    dr.text((x, y + CH + 10), f"{t / 1000:.2f} s", fill=INK, font=font)
y0 = 2 * (CH + LAB) + 3 * GAP
dr.text((GAP, y0), f"The header globe at 4x around the landing ({land / 1000:.2f} s). The color globe gives way to the white one at the same angle.", fill=INK, font=font)
cw = (sheet.width - GAP) // len(close) - GAP
for i, t in enumerate(close):
    f = at(t)
    im = Image.open(os.path.join(d, 'frames', f['name'])).convert('RGB').crop((ZX, ZY, ZX + ZW, ZY + ZH)).resize((ZW * Z, ZH * Z), Image.NEAREST)
    x = GAP + i * (cw + GAP)
    sheet.paste(im, (x, y0 + 44))
    dr.text((x, y0 + 50 + ZH * Z), f"{t / 1000:.2f} s", fill=INK, font=small)
sheet.save(out, optimize=True)
print(json.dumps({'out': out, 'size': sheet.size, 'bytes': os.path.getsize(out), 'moments_s': [round(t / 1000, 3) for t in moments],
                  'close_s': [round(t / 1000, 3) for t in close], 'land_s': round(land / 1000, 3), 'flight_s': round(move / 1000, 3)}))
