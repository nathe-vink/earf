"""The owner's video of the switch, from cast-switch.js recordings (lossless PNG screencast frames on the page's clock):
each segment runs from 1 s before the first press to 1.3 s after the second; a constant 60 fps sequence takes, for each
tick, the last frame drawn at or before it (a frame stays on screen until the next one is drawn). A cursor is drawn in
(headless screenshots have none): it travels to the switch, and each press shows as a ring around its tip. Then
ffmpeg, libx264 -crf 18, yuv420p, BT.709 and tagged so (the merge stage's video.py settings).
Usage: /usr/bin/python3 -I switch-video.py <out.mp4> <seq dir> <cast dir> [<cast dir> ...]"""
import sys, os, json, bisect, shutil, subprocess
from PIL import Image, ImageDraw

FF = '/usr/bin/ffmpeg'
out, seqdir, casts = sys.argv[1], sys.argv[2], sys.argv[3:]
FPS = 60
SS = 4                                            # the cursor is drawn 4x and scaled down (smooth edges)
ARROW = [(0, 0), (0, 16.5), (4.1, 12.6), (6.9, 19.0), (9.7, 17.8), (6.9, 11.6), (12.2, 11.6)]


def arrow(scale):
    w, h = int(16 * SS * scale) + 8, int(22 * SS * scale) + 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(2 * SS + x * SS * scale * 1.15, 2 * SS + y * SS * scale * 1.15) for x, y in ARROW]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=int(1.3 * SS))
    return im.resize((w // SS, h // SS), Image.LANCZOS), (2, 2)     # the sprite and where its tip is


def ring(p):
    """The press: a ring that grows from the tip and fades (p from 0 to 1)."""
    r = (7 + 18 * p) * SS
    a = int(235 * (1 - p) ** 1.5)
    size = int(2 * r + 8 * SS)
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    d.ellipse([c - r - 1.5 * SS, c - r - 1.5 * SS, c + r + 1.5 * SS, c + r + 1.5 * SS], outline=(0, 0, 0, a // 2), width=int(1.2 * SS))
    d.ellipse([c - r, c - r, c + r, c + r], outline=(255, 255, 255, a), width=int(2.2 * SS))
    im = im.resize((size // SS, size // SS), Image.LANCZOS)
    return im, (size // SS) // 2


SPR = {s: arrow(s) for s in (1.0, 0.88)}
smooth = lambda u: 0 if u <= 0 else 1 if u >= 1 else u * u * (3 - 2 * u)
if os.path.isdir(seqdir):
    shutil.rmtree(seqdir)
os.makedirs(seqdir)
n = 0
log = []
for cd in casts:
    c = json.load(open(os.path.join(cd, 'cast.json')))
    fr = sorted(c['frames'], key=lambda f: f['ms'])
    ms = [f['ms'] for f in fr]
    downs = [p['page'] for p in c['presses'] if p['type'] == 'pointerdown']
    ups = [p['page'] for p in c['presses'] if p['type'] == 'pointerup']
    assert len(downs) == 2 and len(ups) == 2, c['presses']
    bx, by, bw, bh = c['button']
    end = (bx + bw / 2, by + bh / 2)
    start = (end[0] - 330, end[1] - 250)
    t0, t1 = downs[0] - 1000, ups[1] + 300 + 1000
    move0, move1 = t0 + 120, downs[0] - 200
    k = 0
    cache = {}
    while t0 + k * 1000 / FPS <= t1 + 1e-6:
        t = t0 + k * 1000 / FPS
        i = bisect.bisect_right(ms, t) - 1
        assert i >= 0, f'no frame before {t}'
        name = fr[i]['name']
        if name not in cache:
            cache.clear()
            cache[name] = Image.open(os.path.join(cd, 'frames', name)).convert('RGB')
        im = cache[name].copy()
        u = smooth((t - move0) / (move1 - move0))
        x, y = start[0] + (end[0] - start[0]) * u, start[1] + (end[1] - start[1]) * u
        for dn in downs:
            if dn <= t <= dn + 450:
                rg, rc = ring((t - dn) / 450)
                im.paste(rg, (round(x - rc), round(y - rc)), rg)
        down = any(dn <= t <= up for dn, up in zip(downs, ups))
        spr, (tx, ty) = SPR[0.88 if down else 1.0]
        im.paste(spr, (round(x - tx), round(y - ty)), spr)
        im.save(os.path.join(seqdir, f'{n:05d}.png'), compress_level=1)
        n += 1; k += 1
    log.append(dict(cast=cd, frames_in=len(fr), ticks=k, start_ms=round(t0, 1), end_ms=round(t1, 1),
                    presses_ms=[round(v, 1) for v in downs], releases_ms=[round(v, 1) for v in ups],
                    longest_gap_between_drawn_frames_during_fades_ms=round(max(
                        (b - a for a, b in zip(ms, ms[1:]) if any(u0 <= a and b <= u0 + 310 for u0 in ups)), default=0), 1)))
subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(seqdir, '%05d.png'),
                '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', out], check=True)
print(json.dumps(dict(mp4=out, frames=n, seconds=round(n / FPS, 2), bytes=os.path.getsize(out), segments=log)))
