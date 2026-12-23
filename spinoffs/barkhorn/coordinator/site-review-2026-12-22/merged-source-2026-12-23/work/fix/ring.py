# Around the landing: what the ground leaves outside the globe. For each captured frame from -300 ms to +100 ms (page time
# from the landing), counts the pixels within 60 px of the header globe's centre that lie outside the globe (outside the
# flyer's own disc with 2 px for its soft edge, and the header globe's disc with 1 px) and differ from the same pixel 1.5 s after the landing by
# more than 24 in a channel; and draws the frames as close-ups.
# python3 ring.py <out.png> <label>=<cast dir> [<label>=<cast dir> ...] [--json out.json]
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
args = [a for a in sys.argv[1:] if not a.startswith('--')]
jout = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
if jout in args: args.remove(jout)
out, runs = args[0], [a.split('=', 1) for a in args[1:]]
font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Regular.otf', 15)
bold = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 17)
OFFS = [-300, -250, -200, -167, -150, -133, -117, -100, -83, -67, -50, -33, -17, 0, 17, 33, 67, 100]
X0, Y0, CW, CH, Z = 0, 0, 180, 130, 2
rows, report = [], {}
for label, d in runs:
    c = json.load(open(os.path.join(d, 'cast.json')))
    S, land = c['rec']['s'], c['land']
    fr = sorted(c['frames'], key=lambda f: f['ms'])
    tb = next(s['tg']['box'] for s in S if s.get('tg') and s['tg']['box'])
    cx, cy, r0 = tb[0] + tb[2] / 2, tb[1] + tb[3] / 2, tb[2] / 2
    def frame_at(t):   # the frame on screen at page time t: the last one captured at or before t
        cand = [f for f in fr if f['ms'] <= t + 0.5]
        return cand[-1] if cand else fr[0]
    def sample_at(t):
        cand = [s for s in S if s['ts'] <= t + 0.5]
        return cand[-1] if cand else S[0]
    load = lambda f: np.asarray(Image.open(os.path.join(d, 'frames', f['name'])).convert('RGB')).astype(int)
    ref = load(frame_at(land + 1500))
    yy, xx = np.mgrid[0:ref.shape[0], 0:ref.shape[1]]
    near = (xx - cx) ** 2 + (yy - cy) ** 2 <= 60 ** 2
    res, seen = [], set()
    for f in fr:
        if not (land - 300 <= f['ms'] <= land + 100) or f['name'] in seen:
            continue
        seen.add(f['name'])
        im, s = load(f), sample_at(f['ms'])
        out_m = near & ((xx - cx) ** 2 + (yy - cy) ** 2 > (r0 + 1) ** 2)
        if s.get('fl') and s['fl'].get('box'):
            b = s['fl']['box']; fx, fy, fr_ = b[0] + b[2] / 2, b[1] + b[3] / 2, b[2] / 2
            out_m &= (xx - fx) ** 2 + (yy - fy) ** 2 > (fr_ + 2) ** 2
        diff = np.abs(im - ref).max(axis=2)
        bad = out_m & (diff > 24)
        res.append(dict(ms=round(f['ms'] - land, 1), px=int(bad.sum()), max=int(diff[out_m].max()) if out_m.any() else 0,
                        splash=(s.get('sp') or {}).get('clip') is not None))
    report[label] = dict(land=land, centre=[cx, cy], frames=res,
                         last_bad_ms=max([r['ms'] for r in res if r['px'] > 0], default=None),
                         bad_from_minus150=sum(r['px'] for r in res if r['ms'] >= -150))
    tiles = []
    for o in OFFS:
        f = frame_at(land + o)
        im = Image.open(os.path.join(d, 'frames', f['name'])).convert('RGB').crop((X0, Y0, X0 + CW, Y0 + CH)).resize((CW * Z, CH * Z), Image.NEAREST)
        tiles.append((o, im))
    rows.append((label, tiles))
cols = 9
tw, th = CW * Z, CH * Z
H = sum(30 + ((len(t) + cols - 1) // cols) * (th + 24) for _, t in rows) + 10
sheet = Image.new('RGB', (cols * (tw + 6) + 6, H), (255, 255, 255))
dr = ImageDraw.Draw(sheet)
y = 6
for label, tiles in rows:
    dr.text((6, y), label, fill=(28, 26, 24), font=bold); y += 26
    for i, (o, im) in enumerate(tiles):
        x = 6 + (i % cols) * (tw + 6); yy_ = y + (i // cols) * (th + 24)
        sheet.paste(im, (x, yy_)); dr.text((x, yy_ + th + 3), f'{o:+d} ms' if o else '0 ms (landed)', fill=(60, 56, 52), font=font)
    y += ((len(tiles) + cols - 1) // cols) * (th + 24) + 4
sheet.save(out)
for k, v in report.items():
    print(k, 'last frame with ground outside the globe: %s ms;' % v['last_bad_ms'], 'pixels from -150 ms on:', v['bad_from_minus150'],
          ' '.join(f"{r['ms']:+.0f}:{r['px']}" for r in v['frames'] if r['ms'] >= -260))
if jout:
    json.dump(report, open(jout, 'w'))
