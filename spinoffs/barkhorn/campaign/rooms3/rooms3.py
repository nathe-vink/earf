"""Two rooms rebuilt from real references (the coordinator's 14 Dec brief, after the owner turned down the 24 Nov
rooms2 proofs as "awfully bland and not tasteful... they don't look lived in", and the cozy corner's floor lamp as its
main light). The owner: "Mix the references together". References are named by ID only; no image of them is used.

  speakers' room (S1 layout, S2/S1 shell, S3/S4 life, S5 density): an older flat 4.5 x 5.5 x 3.0 m, plaster and a run
      cornice, a tall leaded window, worn boards under two overlapping worn Persian-style rugs. One hero wall: the Tropos
      pair (Ember) at its ends, between them a packed cube wall of LPs with books in the top rows and a low oak console
      with an amp and Mantle (the live asset), art hung low. A slouched tweed sofa with kilim cushions and a throw, a low
      plank table with records, magazines, a mug and a candle, plants, crates, stacks of books, loose cables.
      Evening: a woven table lamp (350 lm, 2400 K), a salt lamp (20 lm, 2200 K), a candle, the window's last light.
  the Core's corner (C4 layout, C1 wall, C2 leaf shadows, C3 window, C5 cabinet): a rattan hoop chair with a deep
      cushion and a throw, a side table at its arm with the Core (Fog), a book stack and a mug; a low bookcase of
      paperbacks with a framed print and a branch in a jar; a big-leaved plant by the Core; a window with a deep-blue
      night and curtains; a low cabinet with a small hi-fi and records in shadow. The Core is the only lamp.

    python3 spinoffs/barkhorn/campaign/rooms3/rooms3.py OUTDIR   ->  OUTDIR/<shot>.json  (w1 w2 k1 k2 test)
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import shots                                    # noqa: E402

EXT = 'spinoffs/barkhorn/campaign/rooms3/rooms3_ext.py'
LIV = 'spinoffs/barkhorn/campaign/living/living_ext.py'
RECWALL = 'spinoffs/barkhorn/campaign/bar_life/record_wall.py'
W, D, H = 4.5, 5.5, 3.0
X0, X1, Y0, Y1 = -W / 2, W / 2, -D / 2, D / 2          # the walls' faces; the hero wall is the back (y = Y1)
LM_W = 0.0065                                            # the lamps lane's watts a lumen
PROOF = dict(samples=48, adaptive=0.02)
SIZE = (960, 640)
TINT = 'ember'
WINDOW = {'wall': 'left', 'along': 0.55, 'sill': 0.62, 'size': [1.10, 2.05], 'mullions': [1, 2], 'frame_w': 0.05, 'frame_d': 0.07}
SKY_DUSK = {'kind': 'gradient', 'zenith': '#24345E', 'horizon': '#B27E5C', 'ground': '#1B1D24', 'strength': 0.6}
SKY_NIGHT = {'kind': 'gradient', 'zenith': '#0B1430', 'horizon': '#1D2E5C', 'ground': '#0A0C12', 'strength': 0.12}


def ext(fn, **kw):
    return {'kind': 'kit', 'shape': 'ext', 'path': EXT, 'fn': fn, **kw}


def box(size, pos, rz=0.0, **mat):
    """A box by its centre (the kit places a box by its foot)."""
    return {'kind': 'kit', 'shape': 'box', 'size': size, 'position': [pos[0], pos[1], round(pos[2] - size[2] / 2, 5)], 'rotate': [0, 0, rz], **mat}


def asset(model, x, y, rz=0.0, z=0.0, scale=1.0):
    return {'kind': 'kit', 'shape': 'asset', 'model': model, 'res': '2k', 'position': [x, y, z], 'rotate': [0, 0, rz], 'scale': scale}


OAK = {'material': 'pbr', 'texture': 'old_wooden_floor_02', 'tex_res': '2k', 'tint': '#5A4430', 'tint_mix': 0.35}
OAKB = {'material': 'pbr', 'texture': 'rectangular_parquet', 'tex_res': '2k', 'tint': '#6B4E33', 'tint_mix': 0.55, 'gain': 0.8}
SHELF = {'material': 'plain', 'color': '#E7E1D6', 'roughness': 0.55}


def shell(window=WINDOW, wall='#D9CFBF'):
    """The flat: the room, its boards, the cornice, the plaster's relief, the radiator under the window."""
    s = shots._cast_base()
    s['set'] = {'kind': 'room', 'size': [W, D, H], 'center': [0.0, 0.0], 'wall': {'color': wall, 'bump': 0.05, 'drift': 0.07},
                'ceiling': '#E9E3D7', 'frame': '#E4DDD0', 'skirting': {'h': 0.17, 'color': '#E1D9CB', 't': 0.022},
                'windows': [window], 'props': []}
    s['set']['props'] += [
        box([W - 0.002, D - 0.002, 0.02], [0.0, 0.0, -0.01], **OAK),                     # worn boards, their top at 0
        ext('cornice', box=[X0, Y0, X1, Y1], top=H),
        ext('plaster_relief', materials=['wall'], hills=0.35),
        {'kind': 'kit', 'shape': 'ext', 'path': LIV, 'fn': 'no_portal', 'windows': ['wall-left']},
    ]
    s.pop('haze', None); s.pop('sun', None); s.pop('finish', None)
    s['materials'] = {k: v for k, v in s.get('materials', {}).items() if k != 'sweep'}
    s['size'] = list(SIZE)
    s['render'] = {**s['render'], 'caustics_refractive': True, 'caustics_reflective': True, 'samples': 48, 'adaptive': 0.02,
                   'denoise': True, 'clamp': 0, 'view': 'AgX', 'look': 'AgX - Base Contrast', 'exposure': 5.0,
                   'white_balance_k': 3400, 'white_balance_tint': 0.0, 'filter_glossy': 0.0}
    s['lights'] = {}
    return s


def pair(s, tint=TINT, xs=(-1.88, 1.88), y=None):   # Tropos is 0.56 wide: its inner edges at x -1.60 and 1.60
    k = shots.HERO_ORDER.index(tint)
    y = y if y is not None else Y1 - 0.22 - 0.214
    out = []
    for blk in s['products']:
        i = blk['instances'][k]
        out.append({**blk, 'instances': [{**copy.deepcopy(i), 'position': [x, y, 0.0], 'rotate_z': 0.0} for x in xs]})
    s['products'] = out
    shots._approved(s, order=[tint, tint])


# ---- the speakers' room ----------------------------------------------------------------------------------------
SHELF_X0, CELL, NCX, NCZ = -1.53, 0.36, 5, 6           # the cube wall: 5 x 6 cells from x -1.44, on a 0.06 plinth
SHELF_D, SHELF_Z0 = 0.38, 0.08
CON = {'x0': 0.38, 'x1': 1.50, 'd': 0.44, 'h': 0.52}    # the low console
CON_Y = Y1 - 0.03 - CON['d'] / 2
SALT = (0.47, CON_Y - 0.02)
SOFA = (0.55, -1.05)
TABLE = (0.35, 0.05)
LAMP_TABLE = (-1.62, -1.55)                             # the woven lamp's side table, far from the pair
TABLE_TOP = 0.42


def _cube_wall():
    """The carcass: boards 18 mm, a back panel; record_wall fills the open cells; the top row takes books instead."""
    x0, z0 = SHELF_X0, SHELF_Z0; w = NCX * CELL; h = NCZ * CELL; yb = Y1 - 0.012; yf = yb - SHELF_D
    t = 0.018
    out = [box([w + t, 0.012, h + t], [x0 + w / 2, yb + 0.006 - 0.0005, z0 + h / 2], **SHELF)]                 # back
    out.append(box([w + t, SHELF_D, z0], [x0 + w / 2, yf + SHELF_D / 2, z0 / 2], material='plain', color='#2B2622', roughness=0.6))
    for i in range(NCX + 1):
        out.append(box([t, SHELF_D, h + t], [x0 + i * CELL, yf + SHELF_D / 2, z0 + h / 2], **SHELF))
    for k in range(NCZ + 1):
        out.append(box([w + t, SHELF_D, t], [x0 + w / 2, yf + SHELF_D / 2, z0 + k * CELL], **SHELF))
    rec = {'kind': 'kit', 'shape': 'ext', 'path': RECWALL, 'fn': 'build', 'x0': x0, 'x1': x0 + w, 'z0': z0, 'z1': z0 + (NCZ - 1) * CELL,
           'cell': CELL, 'y': yf, 'back': yb, 'eye_z': 1.25, 'seed': 2026}
    out.append(rec)
    for i in range(NCX):                                    # the top row: books, one cell a plant
        if i == 3:
            continue
        out.append(ext('books', mode='row', start=[x0 + i * CELL + 0.012, yf + 0.03, z0 + (NCZ - 1) * CELL + t / 2 + 0.0005],
                       length=CELL - 0.026, max_h=CELL - 0.03, depth=0.26, seed=100 + i))
    return out


def speakers_room():
    s = shell()
    pair(s)
    cy = CON_Y; top = CON['h']
    s['products'].append(shots._mantle(1.20, cy - 0.01, top + 0.001, 4.0, tint=TINT))
    P = s['set']['props']
    P += _cube_wall()
    cx0, cx1 = CON['x0'], CON['x1']; cw = cx1 - cx0
    P += [                                                 # the console: oak boards on a plinth, an open shelf of records
        box([cw, CON['d'], 0.03], [(cx0 + cx1) / 2, cy, top - 0.015], **OAKB),
        box([0.03, CON['d'], top - 0.03 - 0.06], [cx0 + 0.015, cy, 0.06 + (top - 0.09) / 2], **OAKB),
        box([0.03, CON['d'], top - 0.03 - 0.06], [cx1 - 0.015, cy, 0.06 + (top - 0.09) / 2], **OAKB),
        box([cw - 0.06, CON['d'] - 0.01, 0.025], [(cx0 + cx1) / 2, cy, 0.06 + 0.0125], **OAKB),
        box([cw - 0.08, CON['d'] - 0.04, 0.06], [(cx0 + cx1) / 2, cy, 0.03], material='plain', color='#211B16', roughness=0.7),
        ext('sleeves', count=58, start=[cx0 + 0.05, cy - 0.17, 0.085 + 0.0005], rotate=-90, lean=2, seed=31),
        # the amp beside Mantle: a plain brushed front, two knobs, no marks
        box([0.32, 0.30, 0.09], [0.71, cy + 0.02, top + 0.045], material='plain', color='#B9B6AE', roughness=0.35, metal=0.9),
        {'kind': 'kit', 'shape': 'cylinder', 'radius': 0.018, 'height': 0.02, 'position': [0.63, cy - 0.13, top + 0.045], 'rotate': [90, 0, 0],
         'material': 'plain', 'color': '#2A2827', 'roughness': 0.4},
        {'kind': 'kit', 'shape': 'cylinder', 'radius': 0.012, 'height': 0.018, 'position': [0.79, cy - 0.13, top + 0.045], 'rotate': [90, 0, 0],
         'material': 'plain', 'color': '#2A2827', 'roughness': 0.4},
        ext('salt_lamp', position=[SALT[0], SALT[1], top + 0.0005], size=[0.11, 0.09, 0.16]),
        # art hung low above the console, a framed sleeve leaning on the wall behind Mantle
        ext('framed', image='print-ink.jpg', size=[0.62, 0.78], moulding=0.025, color='#E9E4DA', mount=0.06, position=[0.95, Y1, 1.40]),
    ]
    # the side walls: posters and a big photograph, framed sleeves
    P += [
        ext('framed', image='photo.jpg', size=[1.05, 0.78], moulding=0.03, color='#1A1715', mount=0.08, position=[X1, 0.6, 1.55], rotate=90),
        ext('framed', image='poster-0.jpg', size=[0.52, 0.70], moulding=0.02, color='#2A2420', mount=0.0, position=[X1, -0.55, 1.5], rotate=90),
        ext('framed', image='cover-03.png', size=[0.34, 0.34], moulding=0.015, color='#141210', mount=0.0, position=[X1, -1.25, 1.62], rotate=90),
        ext('framed', image='cover-11.png', size=[0.34, 0.34], moulding=0.015, color='#141210', mount=0.0, position=[X1, -1.25, 1.22], rotate=90),
        ext('framed', image='poster-1.jpg', size=[0.50, 0.70], moulding=0.02, color='#141210', mount=0.0, position=[X0, -1.45, 1.55], rotate=-90),
    ]
    # the window's leaded upper lights and the radiator under it
    P += [ext('leaded', x=X0, along=WINDOW['along'], sill=WINDOW['sill'], size=WINDOW['size'], cols=4, rows=3, upper=0.32,
              tints={'0,1': '#7C9A6A', '3,1': '#7C9A6A', '1,2': '#C9A24A', '2,2': '#C9A24A', '0,0': '#5E7FA0', '3,0': '#5E7FA0'}),
          ext('radiator', x=X0, along=WINDOW['along'], cols=14, h=0.58)]
    # the rugs: the big one first, the smaller worn one over its corner
    P += [ext('rug', image='rug-b', size=[1.6, 2.4], position=[1.05, 0.55], rotate=78, t=0.007, ripple=0.004, seed=3, fringe=0.05),
          ext('rug', image='rug-a', size=[2.0, 3.0], position=[0.15, -0.45], rotate=92, t=0.008, ripple=0.006, curl=[2, 0.03, 0.22],
              seed=4, fringe=0.06, over=[[1.05, 0.55, 1.6, 2.4, 78, 0.0075]])]
    # the sofa, its cushions and throw; the low table and what is on it
    sx, sy = SOFA
    P += [ext('sofa', position=[sx, sy], rotate=180, w=2.05, d=0.92, seat=0.44, back=0.80, fabric='poly_wool_herringbone', tint='#5E5A50', seed=3, z=0.009),
          ext('cushion', image='kilim', size=[0.46, 0.46, 0.15], position=[sx + 0.72, sy - 0.20, 0.62], rotate=[72, 0, 180 + 8]),
          ext('cushion', image='kilim', size=[0.42, 0.42, 0.14], position=[sx - 0.70, sy - 0.22, 0.61], rotate=[70, 0, 180 - 14], uv_scale=(0.7, 0.4)),
          # the throw over the sofa's back, hanging down its back toward the room (the sofa faces +y: its back's rear edge at
          # sy - 0.46, its top at 0.80 on the 9 mm the rug lifts it)
          ext('throw', x0=sx - 0.62, w=0.78, edge=sy - 0.46, top=0.80 + 0.009 + 0.001, on=0.17, drop=0.34, r=0.05, image='kilim',
              uv_scale=(1.5, 1.5), seed=7)]
    tx, ty = TABLE; tz = 0.010; th = 0.40
    P += [box([1.10, 0.55, 0.045], [tx, ty, tz + th - 0.0225], 2.0, **OAKB)]          # the low plank table
    for lx in (-0.49, 0.49):
        for ly in (-0.22, 0.22):
            P.append(box([0.055, 0.055, th - 0.045], [tx + lx, ty + ly, tz + (th - 0.045) / 2], 2.0, **OAKB))
    T = tz + th
    P += [ext('magazines', position=[tx - 0.28, ty + 0.05, T + 0.0005], count=5, size=[0.315, 0.315, 0.003], seed=4, rotate=8,
              images=[f'cover-{k:02d}.png' for k in range(16)]),
          ext('magazines', position=[tx + 0.14, ty - 0.06, T + 0.0005], count=3, seed=6, rotate=-14),
          ext('mug', position=[tx + 0.38, ty + 0.12, T + 0.0005], fill=0.07, rotate=40, color='#3E4A52'),
          ext('candle', position=[tx + 0.40, ty - 0.14, T + 0.0005], r=0.034, h=0.085, lm=12),
          ext('books', mode='stack', start=[tx + 0.12, ty + 0.17, T + 0.0005], count=3, seed=8)]
    # the woven lamp on its side table, by the window, far from the pair
    lx, ly = LAMP_TABLE
    P += [asset('side_table_01', lx, ly, 10.0),
          ext('woven_lamp', position=[lx + 0.02, ly + 0.02, SIDE_TOP + 0.0005], base_h=0.26, shade_r=[0.19, 0.12], shade_h=0.26),
          ext('books', mode='stack', start=[lx - 0.12, ly - 0.10, SIDE_TOP + 0.0005], count=2, seed=12)]
    # plants: pots on soil, the clumps from their packs
    P += potted('pachira_aquatica_01', [6, 7], -1.85, -0.40, 0.0, 1.8, 1.0)
    P += [asset('potted_plant_02', 2.02, 1.98, 30.0, 0.0, 1.3), asset('potted_plant_02', -1.95, 1.55, 160.0, 0.0, 0.9),
          asset('potted_plant_01', -0.18, SHELF_Y + SHELF_D / 2, 0.0, SHELF_TOP + 0.0005, 0.62),
          asset('potted_plant_01', 2.02, -0.25, 70.0, 0.0, 1.05)]
    P += potted('calathea_orbifolia_01', [0], -0.70, -1.62, 0.0, 1.3, 1.0)
    P += potted('fern_02', [0], -1.25, SHELF_Y + SHELF_D / 2, SHELF_TOP + 0.0005, 0.9, 0.7)
    P += potted('anthurium_botany_01', [2], 2.0, -2.35, 0.0, 1.3, 1.0)
    P += potted('calathea_orbifolia_01', [2], -0.78, SHELF_Y + SHELF_D / 2, SHELF_TOP + 0.0005, 0.8, 1.0)
    P += potted('anthurium_botany_01', [4], 0.27, SHELF_Y + SHELF_D / 2 - 0.02, SHELF_TOP + 0.0005, 0.8, 0.9)
    P += potted('fern_02', [2], -2.0, -2.2, 0.0, 1.1, 1.0)
    # density: crates of records at the shelf's foot, book stacks on the floor, a boombox, cables
    for k, (cx_, rz) in enumerate(((-1.20, 3.0), (-0.78, -4.0))):
        P += crate(cx_, SHELF_Y - 0.22, rz, 40 + k)
    P += [ext('books', mode='stack', start=[1.62, -0.45, 0.0005], count=9, seed=21),
          ext('books', mode='stack', start=[-1.05, 0.25, 0.0145], count=5, seed=22),
          ext('books', mode='stack', start=[0.62, SHELF_Y + 0.12, SHELF_TOP + 0.0005], count=4, seed=23),
          asset('boombox', 1.62, -0.85, -20.0, 0.0, 1.0),
          asset('Ottoman_01', -1.15, -0.95, 15.0, 0.0115, 1.0)]
    P += cables(cy, top)
    s['set']['props'] = P
    sxl, syl = SALT
    s['lights'] = {
        'woven-bulb': {'type': 'point', 'position': [lx + 0.02, ly + 0.02, SIDE_TOP + 0.0005 + 0.33], 'power_w': round(350 * LM_W, 4), 'color': 2400,
                       'radius_m': 0.022},
        'salt-bulb': {'type': 'point', 'position': [sxl, syl, top + 0.0005 + 0.04 + 0.08], 'power_w': round(20 * LM_W, 4), 'color': 2200, 'radius_m': 0.012}}
    s['sky'] = dict(SKY_DUSK)
    return s


SHELF_Y = Y1 - 0.012 - SHELF_D                          # the cube wall's front face
SHELF_TOP = SHELF_Z0 + NCZ * CELL + 0.009
SIDE_TOP = 0.5507                                       # side_table_01's top


def potted(model, keep, x, y, z, pot_s, plant_s):
    """A clump from a pack, in a clay pot on its soil: planter_pot_clay is 0.22 tall, 0.27 across."""
    soil = z + 0.20 * pot_s
    return [asset('planter_pot_clay', x, y, 0.0, z, pot_s),
            {'kind': 'kit', 'shape': 'cylinder', 'radius': 0.117 * pot_s, 'height': 0.004, 'position': [x, y, soil - 0.004],
             'material': 'plain', 'color': '#2A2018', 'roughness': 0.95},
            ext('asset_part', model=model, keep=keep, position=[x, y, soil], scale=plant_s, rotate=(x * 97) % 360)]


def crate(x, y, rz, seed):
    """A slatted wooden crate (0.38 x 0.36, 0.30 tall) of LPs standing in it."""
    out = []; wood = dict(material='plain', color='#8A6A48', roughness=0.8)
    for sx in (-1, 1):
        for zz in (0.02, 0.13, 0.24):
            out.append(box([0.012, 0.36, 0.07], [x + sx * 0.184, y, zz + 0.035], rz, **wood))
            out.append(box([0.38, 0.012, 0.07], [x, y + sx * 0.174, zz + 0.035], rz, **wood))
    out.append(box([0.36, 0.34, 0.012], [x, y, 0.006], rz, **wood))
    out.append(ext('sleeves', count=34, start=[x - 0.16, y - 0.16, 0.0125], rotate=rz, lean=6, seed=seed))
    return out


def cables(cy, top):
    """Speaker leads from the amp's back down the console's back and along the skirting to each speaker; a power
    lead to the socket; the lamp's lead along the floor."""
    k = {'kind': 'kit', 'shape': 'tube', 'radius': 0.0035, 'sides': 10, 'material': 'plain', 'color': '#151413', 'roughness': 0.5}
    yb = Y1 - 0.012
    return [dict(k, points=[[0.71, cy + 0.17, top + 0.03], [0.70, yb - 0.004, top - 0.05], [0.66, yb - 0.004, 0.0035], [-0.3, yb - 0.25, 0.0035],
                            [-1.40, SHELF_Y - 0.05, 0.0035], [-1.62, Y1 - 0.25, 0.0035], [-1.70, Y1 - 0.40, 0.04]]),
            dict(k, points=[[0.75, cy + 0.17, top + 0.03], [0.80, yb - 0.004, top - 0.05], [0.95, yb - 0.004, 0.0035], [1.55, yb - 0.02, 0.0035],
                            [1.70, Y1 - 0.40, 0.04]]),
            dict(k, radius=0.003, color='#E7E2D8', points=[[1.40, yb - 0.004, top - 0.02], [1.44, yb - 0.004, 0.0035], [1.48, yb - 0.004, 0.0035]]),
            dict(k, radius=0.003, color='#E7E2D8', points=[[LAMP_TABLE[0] + 0.02, LAMP_TABLE[1] + 0.1, 0.55], [LAMP_TABLE[0] - 0.05, LAMP_TABLE[1] + 0.2, 0.003],
                                                           [X0 + 0.03, LAMP_TABLE[1] + 0.45, 0.003]])]


def w1():
    s = speakers_room()
    s['title'] = 'Speakers\' room by evening: the hero wall (W1; S1 layout)'
    s['camera'] = {'position': [-0.35, Y0 + 0.30, 1.25], 'target': [0.0, Y1, 1.15], 'lens_mm': 28.0, 'level': True, 'fstop': 5.6}
    return s


def w2():
    s = speakers_room()
    s['title'] = 'Speakers\' room by evening: from the far corner toward the window (W2; S2 evening)'
    s['camera'] = {'position': [X1 - 0.35, Y0 + 0.35, 1.0], 'target': [X0 + 0.4, 1.3, 1.15], 'lens_mm': 24.0, 'level': True, 'fstop': 5.6}
    return s


def test():
    """The builders on a bare floor, for a first look."""
    s = shell()
    s['products'] = []
    P = s['set']['props']
    P += [ext('rug', image='rug-a', size=[2.0, 3.0], position=[0.0, 0.0], rotate=90, curl=[2, 0.03, 0.22], fringe=0.06),
          ext('sofa', position=[0.0, 1.6], rotate=180, z=0.0),
          ext('cushion', image='kilim', position=[0.6, 1.4, 0.62], rotate=[72, 0, 180]),
          ext('woven_lamp', position=[-1.5, 1.8, 0.0]),
          ext('salt_lamp', position=[-1.0, 1.8, 0.0]),
          ext('candle', position=[-0.7, 1.8, 0.0]),
          ext('books', mode='row', start=[0.4, 2.2, 0.0], length=0.5, seed=3),
          ext('books', mode='stack', start=[1.2, 2.2, 0.0], count=6, seed=4),
          ext('magazines', position=[1.6, 1.8, 0.0], count=4),
          ext('mug', position=[1.9, 1.6, 0.0], fill=0.07),
          ext('framed', image='print-ink.jpg', size=[0.6, 0.75], position=[0.0, Y1, 1.5]),
          ext('hoop_chair', position=[-1.4, 0.4], rotate=200),
          ext('sleeves', count=30, start=[1.5, 0.6, 0.0], rotate=-90, lean=8),
          ext('radiator', x=X0, along=WINDOW['along']),
          ext('leaded', x=X0, along=WINDOW['along'], sill=WINDOW['sill'], size=WINDOW['size'], cols=4, rows=3, upper=0.32,
              tints={'1,2': '#C9A24A'}),
          ext('asset_part', model='pachira_aquatica_01', keep=[6, 7], position=[1.2, 0.9, 0.0])]
    s['sky'] = dict(SKY_DUSK, strength=2.0)
    s['lights'] = {'woven': {'type': 'point', 'position': [-1.5, 1.8, 0.33], 'power_w': round(350 * LM_W, 3), 'color': 2400, 'radius_m': 0.02},
                   'salt': {'type': 'point', 'position': [-1.0, 1.8, 0.12], 'power_w': round(20 * LM_W, 3), 'color': 2200, 'radius_m': 0.01},
                   'fill': {'type': 'point', 'position': [0.0, -1.0, 2.6], 'power_w': 6.0, 'color': 3000, 'radius_m': 0.3}}
    s['title'] = 'rooms3 builders test'
    s['camera'] = {'position': [0.2, -2.4, 1.6], 'target': [0.0, 1.2, 0.5], 'lens_mm': 24.0, 'level': True, 'fstop': 8.0}
    return s


SHOTS = {'test': test, 'w1': w1, 'w2': w2}

if __name__ == '__main__':
    od = sys.argv[1]; os.makedirs(od, exist_ok=True)
    for n in (sys.argv[2:] or SHOTS):
        json.dump(SHOTS[n](), open(os.path.join(od, f'{n}.json'), 'w'), indent=1)
        print(n)
