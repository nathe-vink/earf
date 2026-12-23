# Exports the brand's own files the header needs, by running the brand's own code unchanged (read from the barkhorn
# tree; nothing is written there). Each export is what that code writes for the brand set:
#   brand/small/earf-globe-<black|white>-<64|32>.svg  mark.py write(): the one-ink small cuts (seam 0.05 of the radius up
#                                                      to 64 px, 0.06 up to 32 px), for the 36 px and 30 px header globe
#   brand/spin/earf-globe-black-spin.png               mark.py spin_svg('discs', INK, ...): the black spin's frames, its
#                                                      ground left out (none), as one sheet: 60 degrees in 40 frames
#                                                      (the brand's 45 degrees a second at 30 fps), the mask for the turn
#   brand/icons/icon-<name>-<black|white>.svg          icons_real.files(): each colour's icon, solid, in one ink
# First it checks that the same code reproduces brand/earth-discs-<black|white>.svg byte for byte, so the exports are
# the owner's marks and not a redraw.
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BRANDCODE = '/tmp/claude-0/-home-user-super-hot/f4a25b5c-7cd5-585d-b4f3-c7ba36b6c676/scratchpad/gate/tree4/spinoffs/barkhorn'
sys.path.insert(0, os.path.join(OUT, 'work', 'pylib'))      # shapely, installed for this
sys.path.insert(0, BRANDCODE)
import earth as E                                           # noqa: E402
import mark as MK                                           # noqa: E402
import icons as IC                                          # noqa: E402
import icons_real as IR                                     # noqa: E402

BR = os.path.join(OUT, 'brand')
for tag, ink in (('white', E.WHITE), ('black', E.INK)):
    ref = open(os.path.join(BR, f'earth-discs-{tag}.svg'), encoding='utf-8').read()
    assert E.mark_svg('discs', ink, label=f'EARF globe, discs, {tag}') == ref, f'the brand code no longer draws earth-discs-{tag}.svg'
print('brand code reproduces earth-discs-white.svg and earth-discs-black.svg byte for byte')

# the small cuts, exactly as mark.py write() makes them
os.makedirs(os.path.join(BR, 'small'), exist_ok=True)
for tag, ink, g in MK.INKS:
    for px in (64, 32):
        f = os.path.join(BR, 'small', f'earf-globe-{tag}-{px}.svg')
        open(f, 'w', encoding='utf-8').write(E.mark_svg('discs', ink, label=f'EARF globe, {tag}, up to {px} px', ground=g, px=px))
        print('wrote', os.path.relpath(f, OUT))

# the icons, as icons_real.files() makes the solid ones
os.makedirs(os.path.join(BR, 'icons'), exist_ok=True)
for name, _ in IC.ICONS:
    for tag, ink in (('black', E.INK), ('white', E.WHITE)):
        f = os.path.join(BR, 'icons', f'icon-{name.lower()}-{tag}.svg')
        open(f, 'w', encoding='utf-8').write(IR._svg(IR.solid(name, ink), f'{name}, {tag}'))
print('wrote 16 icons')

# the black spin: one loop of the one-ink discs is 60 degrees (each meridian back in a neighbour's place), so the turn is
# 60 degrees; frames at the brand's own step (rate 45 degrees a second at 30 fps: 1.5 degrees), framed as the still mark
SPIN = os.path.join(BR, 'spin'); os.makedirs(SPIN, exist_ok=True)
STEP = MK.SPIN['rate'] / MK.SPIN['fps']
N, COLS, CELL = round(60 / STEP), 10, 96
frames = [MK.spin_svg('discs', E.INK, 'none', STEP * i) for i in range(N)]
rows = (N + COLS - 1) // COLS
cells = ''.join(f'<svg x="{(i % COLS) * CELL}" y="{(i // COLS) * CELL}" width="{CELL}" height="{CELL}"'
                + f[f.index(' viewBox='):] for i, f in enumerate(frames))
sheet = f'<svg xmlns="http://www.w3.org/2000/svg" width="{COLS * CELL}" height="{rows * CELL}">{cells}</svg>'
svgf = os.path.join(OUT, 'work', 'spin-sheet.svg')
open(svgf, 'w', encoding='utf-8').write(sheet)
json.dump(dict(frames=N, cols=COLS, rows=rows, cell=CELL, degrees=60, step=STEP), open(os.path.join(SPIN, 'spin.json'), 'w'))
# rasterize in Chromium (no rsvg here): the sheet at its own size, transparent
png = os.path.join(SPIN, 'earf-globe-black-spin.png')
js = f'''const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage({{ viewport: {{ width: {COLS * CELL}, height: {rows * CELL} }} }});
  await p.goto('file://{svgf}'); await p.screenshot({{ path: '{png}', omitBackground: true }}); await b.close(); }})();'''
subprocess.run(['node', '-e', js], check=True, cwd=OUT)
# one sheet per ink: the black spin's coverage in the black ink (#1C1A18) and in the white (#F6F5F2), as the one-ink
# set prints its discs in either. (A CSS mask filled with currentColor would need one sheet, but a mask image is a CORS
# fetch, which a page opened from file:// cannot make; a background image can.)
from PIL import Image
a = Image.open(png).getchannel('A')
for tag, ink in (('black', E.INK), ('white', E.WHITE)):
    rgb = [Image.new('L', a.size, int(ink[i:i + 2], 16)) for i in (1, 3, 5)]
    webp = os.path.join(SPIN, f'earf-globe-{tag}-spin.webp')
    Image.merge('RGBA', rgb + [a]).save(webp, lossless=True, quality=100, method=6)
    print('wrote', os.path.relpath(webp, OUT), N, 'frames,', COLS, 'x', rows, 'cells of', CELL, 'px,', os.path.getsize(webp) // 1024, 'KB')
os.remove(png)
