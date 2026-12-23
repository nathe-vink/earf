# The owner's videos, from lossless screencast frames (cast.js): each frame stays on screen until the next one was drawn,
# so a constant-rate sequence is taken from the frames by their time on the page's clock.
# python3 video.py one <cast dir> <out prefix>            -> <prefix>.mp4 (60 fps, H.264, yuv420p) and <prefix>.gif (960 px, 20 fps)
# python3 video.py pair <live cast> <new cast> <out.mp4>  -> live left, new right, labeled, 60 fps
# The clip runs from the page's first painted frame to 3 s after the landing.
import sys, os, json, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont
FF = '/usr/bin/ffmpeg'

def cast(d):
    c = json.load(open(os.path.join(d, 'cast.json')))
    fr = sorted(c['frames'], key=lambda f: f['ms'])
    def blank(f):
        im = Image.open(os.path.join(d, 'frames', f['name'])).convert('RGB')
        return im.getpixel((100, 800)) == (255, 255, 255) and im.getpixel((1340, 100)) == (255, 255, 255)
    first = next(f['ms'] for f in fr if not blank(f))
    return c, fr, first

def at(fr, t):
    best = fr[0]
    for f in fr:
        if f['ms'] <= t + 1e-6: best = f
        else: break
    return best

def ticks(t0, t1, fps):
    n = int((t1 - t0) * fps / 1000) + 1
    return [t0 + i * 1000 / fps for i in range(n)]

def seq(d, fr, ts, out):
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(out)
    for i, t in enumerate(ts):
        os.symlink(os.path.abspath(os.path.join(d, 'frames', at(fr, t)['name'])), os.path.join(out, f'{i:05d}.png'))

def mp4(src, fps, out):
    # BT.709, and tagged so: a player reads untagged HD video as BT.709, and the Ember red would come out orange
    subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(src, '%05d.png'),
                    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', out], check=True)

def gif(src, fps, out):
    vf = (f'scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff:max_colors=256[p];'
          f'[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle')
    subprocess.run([FF, '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(src, '%05d.png'), '-filter_complex', vf, '-loop', '0', out], check=True)

if sys.argv[1] == 'one':
    d, pre = sys.argv[2], sys.argv[3]
    c, fr, first = cast(d)
    t1 = c['land'] + 3000
    seq(d, fr, ticks(first, t1, 60), pre + '-seq60')
    mp4(pre + '-seq60', 60, pre + '.mp4')
    seq(d, fr, ticks(first, t1, 20), pre + '-seq20')
    gif(pre + '-seq20', 20, pre + '.gif')
    print(json.dumps({'mp4': pre + '.mp4', 'gif': pre + '.gif', 'starts_ms_after_navigation': round(first, 1), 'land_ms': round(c['land'], 1),
                      'ends_ms': round(t1, 1), 'mp4_bytes': os.path.getsize(pre + '.mp4'), 'gif_bytes': os.path.getsize(pre + '.gif')}))
elif sys.argv[1] == 'pair':
    dl, dn, out = sys.argv[2], sys.argv[3], sys.argv[4]
    (cl, fl, sl), (cn, fn, sn) = cast(dl), cast(dn)
    t0, t1 = max(sl, sn), max(cl['land'], cn['land']) + 3000
    font = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 26)
    W, H, GAP, BAR = 960, 600, 16, 48
    tmp = out[:-4] + '-seq'
    if os.path.isdir(tmp): shutil.rmtree(tmp)
    os.makedirs(tmp)
    cache = {}
    def half(d, f):
        k = (d, f['name'])
        if k not in cache:
            cache.clear() if len(cache) > 8 else None
            cache[k] = Image.open(os.path.join(d, 'frames', f['name'])).convert('RGB').resize((W, H), Image.LANCZOS)
        return cache[k]
    for i, t in enumerate(ticks(t0, t1, 60)):
        im = Image.new('RGB', (2 * W + GAP, H + BAR), (255, 255, 255))
        dr = ImageDraw.Draw(im)
        dr.text((12, 10), 'Live site today', fill=(28, 26, 24), font=font)
        dr.text((W + GAP + 12, 10), 'New design', fill=(28, 26, 24), font=font)
        im.paste(half(dl, at(fl, t)), (0, BAR)); im.paste(half(dn, at(fn, t)), (W + GAP, BAR))
        im.save(os.path.join(tmp, f'{i:05d}.png'), compress_level=1)
    mp4(tmp, 60, out)
    print(json.dumps({'mp4': out, 'starts_ms_after_navigation': round(t0, 1), 'ends_ms': round(t1, 1), 'bytes': os.path.getsize(out),
                      'live_land': round(cl['land'], 1), 'new_land': round(cn['land'], 1)}))
