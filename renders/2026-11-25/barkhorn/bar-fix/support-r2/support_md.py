"""support.md for bar round 2 (1 Dec), from render.py --support and measure.py, run in the same built scene:
    python3 renders/2026-11-25/barkhorn/bar-fix/support-r2/support_md.py > renders/2026-11-25/barkhorn/bar-fix/support.md
Each FRAME.support.json / FRAME.measure.json here comes from measure.py on the round-2 shot file (bar_fix.py)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
SHOT = os.path.join(HERE, '..', '{}.shot.json')
FRAMES = ['fixed9', 'bar-hero', 'bar-backbar-portrait', 'bar-pendants', 'mantle-bar']


def what(shot, grp):
    m = re.match(r'prop(\d+)', grp)
    if not m:
        return grp.replace('.json', '')
    p = shot['set']['props'][int(m.group(1))]
    fn = p.get('fn') or p.get('shape')
    if fn == 'boards' and '-kit-' in grp:
        return 'board ' + p['boards'][int(grp.rsplit('-', 1)[-1])]['image'].split('/')[-1].replace('.png', '')
    if fn == 'water_glass':
        return f"glass, fill {p['fill'] * 1000:.0f} mm, at ({p['position'][0]:.2f}, {p['position'][1]:.2f})"
    if fn == 'lathe':
        return ('glass' if p.get('material') == 'glass' else 'drink (liquid)') + f" at ({p['position'][0]:.2f}, {p['position'][1]:.2f})"
    if fn == 'box' and p.get('material') == 'frosted':
        return 'ice cube'
    if fn == 'tube':
        return 'orange twist'
    if fn == 'fold':
        return 'wool throw'
    if fn == 'lamps':
        return 'lamp ' + grp.split(' ', 1)[1]
    return f"{fn} ({grp})"


print('# Bar set, round 2 (1 Dec): what each thing stands on, each pulled sleeve, each ice cube\n')
print('From `render.py --support` and `support-r2/measure.py`, run in the same built scene from each frame\'s round-2 shot '
      'file (bar_fix.py). Support: rays cast straight down from 4 mm over each thing\'s lowest point; "contact" is the share '
      'of its lowest vertices with a top within 5 mm under them. Lamps that hang and the Tropos\' inner parts (barkhorn-variants) '
      'are left out. Sleeves: the smallest distance from the sleeve\'s mesh to every mesh in its cell (BVH nearest, both ways). '
      'Ice: each cube\'s lowest vertex against the glass\'s floor (a ray cast down from it onto the glass\'s own meshes) and its '
      'top against the liquid\'s real surface (a water glass\'s flat water top under the meniscus; a lathe drink\'s top).\n')
for n in FRAMES:
    shot = json.load(open(SHOT.format(n)))
    sup = json.load(open(os.path.join(HERE, n + '.support.json')))['groups']
    mea = json.load(open(os.path.join(HERE, n + '.measure.json')))
    print(f'## {n}\n\n| thing | on | gap | contact | footprint | edge margin |\n|---|---|---|---|---|---|')
    for g in sup:
        if 'variants' in g['group'] or (not g['standing'] and 'lamps' in g['group']):
            continue
        gap = g['gap_below_m']; gap = f"{gap * 1000:.1f} mm" if isinstance(gap, (int, float)) else '-'
        mg = g['edge_margin_m']; mg = f"{mg * 100:.0f} cm" if isinstance(mg, (int, float)) else '-'
        on = ', '.join(g['on']) if g['on'] else (f"nothing; over {g['below']}" if g['below'] else 'nothing')
        print(f"| {what(shot, g['group'])} | {on} | {gap} | {g['contact_supported']:.2f} | {g['footprint_supported']:.2f} | {mg} |")
    if mea['sleeves']:
        print('\nBF-2, the pulled sleeves (face-out, leaning 6 degrees on their cell\'s contents):\n')
        print('| sleeve | cell | foot y | bottom edge over the shelf | back rests on | back gap | nearest meshes in the cell (mm) | overlap |\n|---|---|---|---|---|---|---|---|')
        for x in mea['sleeves']:
            b = x['back_touch'] or {}
            near = '; '.join(f"{q['mesh']} {q['min_mm']}" for q in x['meshes'][:4])
            ov = 'none' if not any(q['overlap'] for q in x['meshes']) else ', '.join(q['mesh'] for q in x['meshes'] if q['overlap'])
            at = b.get('at'); where = f"{b.get('mesh')} at z {at[2]:.3f}" if at else '-'
            print(f"| {x['image'].split('/')[-1][:-4]} | ({x['cell'][0]}, {x['cell'][1]}) | {x['foot_y']} | {x['bottom_gap_mm']} mm | {where} | {b.get('min_mm')} mm | {near} | {ov} |")
    if mea['ice']:
        print('\nBF-4, the ice:\n')
        print('| glass | cube | rule | lowest corner over the floor | top over the surface | share under |\n|---|---|---|---|---|---|')
        for x in mea['ice']:
            print(f"| ({x['glass'][0]}, {x['glass'][1]}) | {x['cube']} | {x.get('rule', '-')} | {x['lowest_minus_real_floor_mm']} mm | {x.get('top_minus_real_surface_mm')} mm | {x['under_share'] * 100:.0f} % |")
    if n == 'mantle-bar':
        print('\nThe stand sleeve (cover-07): 0.6 mm up and leaned 14.16 degrees, its back on the rail\'s top-front edge (prop16 above).')
    print()
