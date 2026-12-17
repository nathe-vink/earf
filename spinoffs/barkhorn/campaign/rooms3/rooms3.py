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
      cushion and a throw, a side table at its arm with the Core (Dust), a book stack and a mug; a low bookcase of
      paperbacks with a framed print and a branch in a jar; a big-leaved plant by the Core; a window with a deep-blue
      night and curtains; a low cabinet with a small hi-fi and records in shadow. The Core is the only lamp.

    python3 spinoffs/barkhorn/campaign/rooms3/rooms3.py OUTDIR   ->  OUTDIR/<shot>.json  (w1 w2 k1 k2 test)
"""
import copy, json, math, os, random, sys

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
WINDOW = {'wall': 'left', 'along': 0.55, 'sill': 0.62, 'size': [1.10, 2.05], 'mullions': [1, 1], 'frame_w': 0.05, 'frame_d': 0.07,
          'inset': 0.20}   # (round 7, W2-02) its box frame at the back of a 28 cm plastered reveal; the sashes are sash_window's
SKY_DUSK = {'kind': 'gradient', 'zenith': '#24345E', 'horizon': '#B27E5C', 'ground': '#1B1D24', 'strength': 0.015}
SKY_BLUE = {'kind': 'gradient', 'zenith': '#2B4A85', 'horizon': '#8C9DBF', 'ground': '#1C2028', 'strength': 0.04}   # blue hour
SKY_NIGHT = {'kind': 'gradient', 'zenith': '#0B1430', 'horizon': '#1D2E5C', 'ground': '#0A0C12', 'strength': 0.12}


def ext(fn, **kw):
    return {'kind': 'kit', 'shape': 'ext', 'path': EXT, 'fn': fn, **kw}


def box(size, pos, rz=0.0, **mat):
    """A box by its centre (the kit places a box by its foot)."""
    return {'kind': 'kit', 'shape': 'box', 'size': size, 'position': [pos[0], pos[1], round(pos[2] - size[2] / 2, 5)], 'rotate': [0, 0, rz], **mat}


CORE_FEET = os.environ.get('CORE_FEET', '1') == '1'
FOOT_H = 0.002                                           # the Core stands this much up, on its felt foot (core_foot)


def family(hemis=(), cores=()):
    """(K2 re-preview critic, fix 1) shots._family, every Core on its felt foot: the product's closed bottom."""
    if not CORE_FEET:
        return [shots._family(hemis=hemis, cores=cores)]
    up = [(t, x, y, z + FOOT_H, r) for t, x, y, z, r in cores]
    return [shots._family(hemis=hemis, cores=up)] + [ext('core_foot', position=[x, y, z]) for t, x, y, z, r in cores]


def asset(model, x, y, rz=0.0, z=0.0, scale=1.0):
    return {'kind': 'kit', 'shape': 'asset', 'model': model, 'res': '2k', 'position': [x, y, z], 'rotate': [0, 0, rz], 'scale': scale}


OAK = {'material': 'pbr', 'texture': 'old_wooden_floor_02', 'tex_res': '2k', 'tint': '#A88560', 'tint_mix': 0.25, 'gain': 1.15}   # round 4: lighter worn boards
OAKB = {'material': 'pbr', 'texture': 'rectangular_parquet', 'tex_res': '2k', 'tint': '#6B4E33', 'tint_mix': 0.55, 'gain': 0.8}
SHELF = {'material': 'plain', 'color': '#E7E1D6', 'roughness': 0.55}
# editorial (the owner, 06:05: "a little more like something you'd find in an architectural digest"): joinery in smoked
# walnut, the floor wide oak planks, the walls a warm putty limewash
WALNUT = {'material': 'pbr', 'texture': 'smoked_walnut_veneer', 'tex_res': '2k', 'tint': '#4A2E1C', 'tint_mix': 0.55, 'gain': 0.85}
WALNUT_UP = dict(WALNUT, grain_z=True)                  # (round 7, W1-18) the grain up the stiles, cheeks and dividers
PLINTH = {'material': 'plain', 'color': '#1C1612', 'roughness': 0.7}
PLANKS = {'material': 'pbr', 'texture': 'oak_wood_planks', 'tex_res': '2k', 'tint': '#B08E6A', 'tint_mix': 0.2, 'gain': 1.05}
LIMEWASH = '#C9B8A0'                                     # putty, albedo about 0.5 (was an off-white about 0.7)
RAIL_Z = 2.16                                            # the picture rail's top, level with the built-in's cornice


def shell(window=WINDOW, wall=LIMEWASH):                 # editorial: the putty limewash (was #E6DFD2)
    # (the window's wall is the one no_portal must leave open)
    """The flat: the room, its boards, the cornice, the plaster's relief, the radiator under the window."""
    s = shots._cast_base()
    # limewash: the slow colour drift stronger (+-10 %) and the trowel's bump up, so the wall has depth of tone
    s['set'] = {'kind': 'room', 'size': [W, D, H], 'center': [0.0, 0.0], 'wall': {'color': wall, 'bump': 0.07, 'drift': 0.10},
                'ceiling': '#E3DACB', 'frame': '#DCD2C2', 'skirting': {'h': 0.17, 'color': '#C4B39A', 't': 0.022},
                'windows': [window], 'props': []}
    s['set']['props'] += [
        box([W - 0.002, D - 0.002, 0.02], [0.0, 0.0, -0.0097], **PLANKS),                # wide oak planks, their top 0.3 mm over the room's floor plane
        # (round 4: at exactly 0 the two coplanar faces rendered the visible floor black, as Cycles does)
        ext('cornice', box=[X0, Y0, X1, Y1], top=H, color='#D3C4AE'),
        ext('plaster_relief', materials=['wall'], hills=0.0),       # (round 7, 13:40: the broad tilts made hue blotches in W2's two-colour light; K's since round 3)
        ext('limewash', materials=['wall'], cloud=0.045, cloud2=0.06, scale2=4.0, relief=float(os.environ.get('LW_RELIEF', '0.0008')), relief_scale=float(os.environ.get('LW_RSCALE', '14.0'))),   # editorial: a cloud and a brushed grain
        # (round 7, K1-02: raking lamplight must show the lime) its clouding in 10-40 cm patches (+-6 %) and 0.8 mm of relief at 2-10 cm
        # (10:08, the coordinator: W2's shadowed wall read as damp blotches; the broad cloud halved, 9 % to 4.5 %, the grain kept)
        {'kind': 'kit', 'shape': 'ext', 'path': LIV, 'fn': 'no_portal', 'windows': ['wall-' + window['wall']]},
    ]
    s.pop('haze', None); s.pop('sun', None); s.pop('finish', None)
    s['materials'] = {k: v for k, v in s.get('materials', {}).items() if k != 'sweep'}
    # (W1 final critic, fix 2: the right woofer's surround read olive, a glossy reflection) a satin rubber finish
    s['materials']['driver-surround'] = {**s['materials'].get('driver-surround', {}), 'roughness': 0.65}
    # (W1 final critic 17 Dec, fix 4: 312 of 347 olive px on the woofer frame, its e-coat's clear coat mirroring the plant) satin black
    s['materials']['driver-frame'] = {**s['materials'].get('driver-frame', {}), 'color': '#151515', 'roughness': 0.6, 'coat': 0.0}   # (W1 critic, fix 2: the right roll mirrored the plant, olive) was 0.45
    s['size'] = list(SIZE)
    s['render'] = {**s['render'], 'caustics_refractive': True, 'caustics_reflective': True, 'samples': 48, 'adaptive': 0.02,
                   'denoise': True, 'clamp': 0, 'view': 'AgX', 'look': 'AgX - Base Contrast', 'exposure': 6.0,
                   'white_balance_k': 3000, 'white_balance_tint': 0.0, 'filter_glossy': 0.0}   # (round 7) one camera setting, 3000 K
    s['lights'] = {}
    return s


def pair(s, tint=TINT, xs=(-1.88, 1.88), y=None, toe=0.0):   # Tropos is 0.56 wide; `toe` turns each in toward the room
    k = shots.HERO_ORDER.index(tint)
    y = y if y is not None else Y1 - 0.22 - 0.214
    out = []
    for blk in s['products']:
        i = blk['instances'][k]
        tl, tr = toe if isinstance(toe, (tuple, list)) else (toe, toe)   # round 5: each its own toe
        out.append({**blk, 'instances': [{**copy.deepcopy(i), 'position': [x, y, 0.0], 'rotate_z': (tl if x < 0 else -tr)} for x in xs]})
    s['products'] = out
    shots._approved(s, order=[tint, tint])


# ---- the speakers' room ----------------------------------------------------------------------------------------
# editorial: the record wall a built-in, 5 x 5 bays of 0.40 (was a 6 x 6 cube grid of 0.36), 0.42 deep, on a recessed
# plinth 0.10 tall, under a cornice 0.06 whose top (2.16) the picture rail meets. Inner stiles 22 mm (record_wall keeps
# 11.5 mm each side of a bay's line), the cheeks 40 mm, the shelves 25 mm with their tops on the bays' lines
SHELF_X0, CELL, NCX, NCZ = -1.00, 0.40, 5, 5
SHELF_D, SHELF_Z0 = 0.42, 0.10
SHELF_Y = Y1 - 0.012 - SHELF_D                          # the built-in's front face (the shelves' fronts)
BI_TOP = SHELF_Z0 + NCZ * CELL                          # the carcass's top, 2.10
TOPSTACK_H = {1: 0.0515, 3: 0.0327}                       # the top row's two flat stacks' heights (measured, --inbox)
SHELF_TOP = BI_TOP + 0.06                               # the cornice's top, 2.16 (what stands on the built-in stands here)
WIDE_COLS, WIDE_ROWS = (1, 2, 3), (2, 3)                # the wide bay for the painting (x -0.6..0.6, z 0.90..1.675)
PAIR_X = 1.40                                           # the pair's centres: their inner edges at x -1.12 and 1.12
TOE = 16.0                                              # round 3: toed in toward the sofa, so the fronts catch the room's lamps
# round 5 (the critic): the cabinets' sides caught the bright wall at grazing (cream strips): the left 5 degrees less, the
# right more, each nearer W1's eye on its own axis (W1 sees the left 4 degrees, the right 7 degrees off axis)
TOE_W = (11.0, 26.0)
CON = {'x0': -0.72, 'x1': 0.72, 'd': 0.50, 'h': 0.50}   # editorial: a walnut credenza (was an oak console) in front of the
                                                        # built-in; 0.50 deep so Mantle turned 18 degrees stands on it
CON_GAP = 0.0215                                         # (the clash audit) the bottom row's records stand 18 mm proud of the shelves
CON_Y = SHELF_Y - CON_GAP - CON['d'] / 2
ML = (0.84, SHELF_Y - 0.21, 0.31 + 0.018 + 0.0005)   # the small lamp beside Mantle: its foot on the right crate's board
ML_BH = 0.22   # its base: the bare bulb at z ~0.62, just above the deck, 1 cm inside an opaque drum's open bottom, so it sees
               # the deck's end and top edge directly and the camera sees only the drum
SOFA = (0.55, -1.05)
TABLE = (0.35, 0.05)
# editorial: one large cream wool rug under the sofa, the table, the chair and the credenza's front, 8 mm thick and flat;
# 5 mm short of the radiator's feet (x -2.13), 9 cm short of the Tropos' fronts (y 2.12)
RUG_T = float(os.environ.get('RUG_T', '0.022'))     # (W2 final critic, fix 7) a 22 mm pile, was 8 mm
RUG_X, RUG_Y, RUG_TOP = (-2.0915, 1.75), (-1.88, 1.536), 0.0005 + RUG_T   # (clash audit) 5 mm short of the radiator's feet  (W2 fix 7: 1 cm in, clear of the sheers)
# (round 7, W1-17) the credenza wholly on the boards; (7b, W1-04) the rug's far edge 25 cm further back, a band of
# oak between it and the plinth
# (x -2.1065 since it came off the skirting) and its fringe (4.4 cm) 5 mm short of the right Tropos' foot (y 2.0256)
SHEER_L_DY = float(os.environ.get('SHEER_L_DY', '0.20'))   # (W2 final 19:03, blocker 1) the left sheer's stack and the rod's left end 20 cm toward the window
SOFA_V2 = os.environ.get('SOFA_V2', '1') == '1'
THROW = os.environ.get('THROW', 'folded')                  # (W2 critic 17 Dec, fix 2) 'arm' the old one, 'none' drops it
SOFA_FABRIC = os.environ.get('SOFA_FABRIC', 'linen')        # (W2 critic 17 Dec, fix 1) 'boucle' restores v4
THROW_SIDE = int(os.environ.get('THROW_SIDE', '1'))        # (W2 final 19:03, major 3) over the near arm, in the dome's and the Acid's light (on the far arm it read as a dark box)
PACH_RZ = float(os.environ.get('PACH_RZ', '0'))            # (W2 final 19:03, F3) on test
SOFA_E = dict(w=2.3, d=0.98, base=0.16, seat=0.38, back=0.68, back_d=0.25)   # the boucle sofa (its own builder)
# (the coordinator, 02:44: at (0.85, -0.12) W2 drew the ball as an egg, 1.18) Acid-alone W1 tests at 32 spp: the disc in the
# right cabinet shows for x <= 0.40 (0.00, 0.20, 0.30, 0.40 at y -0.16/-0.12; 0.40 at -0.24 too), a sliver at (0.45, -0.16),
# none at (0.45, -0.22), (0.50, -0.16), (0.60, -0.12); (0.50, -0.16) is the nearest to W2's axis without it
ACID_XY = tuple(json.loads(os.environ.get('ACID_XY', '[0.50, -0.16]')))   # the Acid Core on the travertine table (model x, y)
TABLE_E = (0.45, 0.02, 0.34)                            # the travertine block: centre, height (1.10 x 0.62)
LAMP_TABLE = (-1.62, -1.63)                             # the first woven lamp's side table, by the window
FLOOR_LAMP = (1.78, -1.42)                              # the pleated floor lamp at the sofa's right end (out of W1's frame)
FRONT_LAMP = (-2.02, 1.25)                              # the critic: a floor lamp left of the left speaker, low light on the fronts
# (7b, W1-03, the coordinator's (3)) the chair and the Hemisphere serve W2 alone: in front of the window facing the speakers, out of
# W1's frame; in W2 the dome hangs over the window's glass, 30+ px clear of its edges, the sheers' edges and the tree's crown
# (W2 final critic, fix 1) the chair on the plant side, turned 45: the dome off the glass (its image at u ~570, left of 588);
# 6 cm further in than the test so its feet stay 5 cm inside the rug's rolled edge
CHAIR_W, CHAIR_RZ = tuple(json.loads(os.environ.get('CHAIR_W', '[-1.59, -0.25]'))), float(os.environ.get('CHAIR_RZ', 45.0))
HEMI_O = float(os.environ.get('HEMI_O', 0.25))                 # the dome 20 cm along the chair's facing; (7b sheet) centred in the
#   left lower pane (the panes are ~85 px wide in W2, so ~22 px clear of the frame and the mullion each side, not 30)   # (round 7, the rests-on audit) 20 cm forward, wholly on the rug (it ends at y 1.786); (14:19) 15 cm
# toward the room, so the Hemisphere over its front half hangs clear of the room's corner in W1
#                 # editorial: the oak lounge chair in the window/hero-wall corner (its
# frame 0.66 x 0.72: its back corners 3 cm off the curtain and 9 cm off the left Tropos' front; on the rug)
# (the critic: 16 cm toward the window, so air shows between it and the left Tropos in W2, and 10 cm right, so in W1 its
# front post stands inside the woofer's rim, not along it; its back 3 cm clear of the curtain)
# the Hemisphere over the chair's back shoulder (10 cm behind its centre), its rim at 1.55 m (reading height, clear of a
# seated head); its cord straight up to the canopy on the ceiling (CORD_TOP: the canopy's underside, 50 mm tall)
# (round 7, W1-07) its canopy 30 cm toward the room's centre, still over the chair, so the cord stands clear of the corner
# (14:19, the coordinator: the cord stood on W1's corner line, x 62-65 px) over the chair's front half, 25 cm along the way it
# faces from its centre: in W1 the cord projects to x 117 px, 51 px clear of the corner (66 px)
HEMI = (CHAIR_W[0] + HEMI_O * math.sin(math.radians(CHAIR_RZ)), CHAIR_W[1] - HEMI_O * math.cos(math.radians(CHAIR_RZ))); HEMI_RIM = 1.55
HEMI_ENV = {'HEMI_TOP': 'A', 'HEMI_LOCK': '0', 'HEMI_COLLAR_CAP': '1', 'CAP_BLACK': 'dielectric', 'COLLAR_PAINT': '0',
            'CLEAR_BOND': '1', 'CORD_STRAIGHT': '1', 'CORD_TOP': '2.9495', 'CANOPY': '1', 'HEMI_LM': '415',
            'CORE_DOCK': '0'}   # round 5 (the critic): the Cores off their docks, so no dock cable reads as a power cord
CORE_CON = (-0.12, CON_Y + 0.02)                         # the console's Core, where its linen lamp stood, beside Mantle
HOOK = (-1.35, 0.95)                                    # the hanging plant's ceiling hook (round 5: out of the Hemisphere's corner)
MID_SHELF, LOW_SHELF = 0.346, 0.044                     # side_table_01's two lower shelves (measured from the mesh)
# round 5 (the critic): Mantle 17 cm toward the console's Core and turned 18 degrees toward it, so the Core rakes across its
# top and the arm and counterweight stand against the lit cubby. Its origin is its plinth's front-left corner: the plinth
# 0.01-0.46 x 0.01-0.37 (the hinge blocks to 0.3795, a front part to -0.032), its top at 0.0941 (the asset, measured)
# (round 7, W1-06: its deck read black at every rung) turned 13 degrees back, so its front-left edge faces the Ember Core
# and the camera; its back corner still 5 mm inside the console's back edge (the rotated plinth and hinge blocks' reach)
MANTLE_RZ = float(os.environ.get('MANTLE_RZ', -8.0))                                       # (7b) 3 deg more, the Ember's highlight along the deck's front edge
_MB = max(x * math.sin(math.radians(MANTLE_RZ)) + y * math.cos(math.radians(MANTLE_RZ)) for x in (0.01, 0.46) for y in (-0.032, 0.3795))
MANTLE_O = (0.04, SHELF_Y - CON_GAP - 0.005 - _MB)       # its back 5 mm inside the console's back edge (the coordinator, 04:26: 10 cm
                                                        # nearer the Core still, its left edge 14 cm from the ball)


def _rot_off(x, y, rz, dx, dy):
    """(x, y) moved by (dx, dy) in a frame turned rz degrees."""
    a = math.radians(rz); return (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))


def LEAN_AT(deg, h=0.085 - 0.012, t=0.003):
    """How far a jacket's foot stands out from what it leans on, touching it `h` above its foot at `deg` degrees."""
    a = math.radians(deg); return t / math.cos(a) + h * math.tan(a)


SIDE_TOP = 0.5507                                       # side_table_01's top
BOOKS2_H = 0.0524                                        # the side table's two art_books (seed 12): their height, measured (--inbox)
MUSH = (-0.62, SHELF_Y + SHELF_D / 2)


def _cube_wall():
    """The built-in (editorial): smoked walnut, a back panel, cheeks 40 mm, inner stiles 22 mm and the cheeks 2 mm proud
    of the shelves (a face frame), shelves 25 mm, a recessed dark plinth, a cornice; record_wall fills the open bays and
    the top row takes books."""
    x0, z0 = SHELF_X0, SHELF_Z0; w = NCX * CELL; h = NCZ * CELL; yb = Y1 - 0.012; yf = yb - SHELF_D; x1 = x0 + w
    t = 0.022; ts = 0.025; ch = 0.04; ci = 0.0115                       # stile, shelf, cheek; record_wall's margin
    out = [box([w + 2 * ci, 0.012, h + ts], [x0 + w / 2, yb + 0.006 - 0.0005, z0 + h / 2 - ts / 2], **WALNUT)]       # back
    for xc in (x0 + ci - ch / 2 - 0.0005, x1 - ci + ch / 2 + 0.0005):                                                # cheeks
        out.append(box([ch, SHELF_D + 0.002, BI_TOP], [xc, yf + SHELF_D / 2 - 0.001, BI_TOP / 2], **WALNUT_UP))
    # (the coordinator's references, 07:09: the bays (1-3, 2-3) above the credenza opened into one wide bay for a painting,
    # records either side; the stiles 2 and 3 stop under it and start again over it, the shelf 3 runs only in the side bays)
    for i in range(1, NCX):                                                                                          # stiles
        # (round 7, W1-13: the upper runs started at 1.675, through the shelf above the wide bay: dark slots) from its top
        runs = [(z0, z0 + h)] if i not in WIDE_COLS[1:] else [(z0, z0 + WIDE_ROWS[0] * CELL - ts), (z0 + (WIDE_ROWS[-1] + 1) * CELL, z0 + h)]
        for za, zb in runs:
            out.append(box([t, SHELF_D + 0.002, zb - za], [x0 + i * CELL, yf + SHELF_D / 2 - 0.001, (za + zb) / 2], **WALNUT_UP))
    for k in range(NCZ + 1):                                    # shelves: their tops on the bays' lines (records stand there)
        if WIDE_ROWS[0] < k <= WIDE_ROWS[-1]:
            for xa, xb in ((x0 - ci + 0.0005, x0 + WIDE_COLS[0] * CELL + t / 2), (x0 + (WIDE_COLS[-1] + 1) * CELL - t / 2, x1 + ci - 0.0005)):
                out.append(box([xb - xa, SHELF_D, ts], [(xa + xb) / 2, yf + SHELF_D / 2, z0 + k * CELL - ts / 2], **WALNUT))
            continue
        out.append(box([w + 2 * ci - 0.001, SHELF_D, ts], [x0 + w / 2, yf + SHELF_D / 2, z0 + k * CELL - ts / 2], **WALNUT))
    # the painting in the wide bay, on its back, centred
    wx = x0 + (WIDE_COLS[0] + WIDE_COLS[-1] + 1) / 2 * CELL; wz = z0 + (WIDE_ROWS[0] * CELL + (WIDE_ROWS[-1] + 1) * CELL - ts) / 2
    out.append(ext('stretched_canvas', image='art-w1', bump='art-w1_h.png', size=[1.00, 0.62], position=[wx, yb - 0.001, wz], rotate=0))
    out.append(box([w + 2 * ci + 2 * (ch - ci) - 0.08, SHELF_D - 0.04, z0 - ts - 0.0005],                            # plinth
                   [x0 + w / 2, yf + 0.04 + (SHELF_D - 0.04) / 2, (z0 - ts - 0.0005) / 2], **PLINTH))
    cw = w + 2 * (ch - ci) + 0.04                                                                                    # cornice
    cd = SHELF_D + 0.012 + 0.02 - 0.0015                                                  # 2 cm proud, 0.5 mm off the wall
    out.append(box([cw, cd, 0.06], [x0 + w / 2, Y1 - 0.0005 - cd / 2, BI_TOP + 0.0002 + 0.03], **WALNUT))
    out.append({'kind': 'kit', 'shape': 'ext', 'path': RECWALL, 'fn': 'build', 'x0': x0, 'x1': x1, 'z0': z0, 'z1': z0 + (NCZ - 1) * CELL,
                'cell': CELL, 'y': yf, 'back': yb, 'eye_z': 1.25, 'seed': 2026,
                'full': [[2, 1], [3, 1], [4, 2], [0, 0]],   # (W1 final critic 17 Dec, fix 2) the bay behind the console's left end: LPs, not the black box
                   # (W1 final critic, fix 3b/3c) the shuffle drew the Ember bay as boxes and (4, 2) as a flat stack
                'setback': [[3, 1]],               # (W1 check b) Mantle's bay records too, set back, the 'now playing' sleeve leaning on them
                # the bays behind the credenza (row 1) all records, whatever stands in front, but the two display bays
                # behind the Core (2, 1) and Mantle (3, 1): linen-backed (the coordinator, 06:37), a few LPs at a side
                'fill': [[0, 1], [1, 1], [4, 1]], 'skip':   # (16 Dec) the bays forced full join after the shuffle ('full')   # (16:43, the coordinator's default) the Ember bay (2, 1) records too
                [[-0.01, 0.01, 0.69, 0.71], [0.39, 0.41, 0.69, 0.71],
                                                           [x0 + 0.5 * CELL - 0.01, x0 + 0.5 * CELL + 0.01, z0 + 3.5 * CELL - 0.01, z0 + 3.5 * CELL + 0.01]] +
                [[x0 + (i + 0.5) * CELL - 0.01, x0 + (i + 0.5) * CELL + 0.01, z0 + (k + 0.5) * CELL - 0.01, z0 + (k + 0.5) * CELL + 0.01]
                 for i in WIDE_COLS for k in WIDE_ROWS]})
    LINEN = {'material': 'pbr', 'texture': 'rough_linen', 'tex_res': '2k', 'tint': '#E4DBCA', 'tint_mix': 0.6, 'gain': 1.0}
    for i in ():                                        # (W1 check b: the linen bay read L* 15-21 behind the Mantle) no linen: records
        out.append(box([CELL - t - 0.002, 0.006, CELL - ts - 0.002], [x0 + (i + 0.5) * CELL, yb - 0.0005 - 0.003, z0 + CELL + (CELL - ts) / 2], **LINEN))
    zc = z0 + CELL + 0.0005 + 0.003 * math.sin(math.radians(8)); lean = math.radians(8)
    reach = 3 * (0.003 / math.cos(lean) + 0.0008) + 0.003 * math.cos(lean) + 0.315 * math.sin(lean)
    # (round 7b, W1-02: the dark face-out jacket behind Mantle killed its silhouette) pale covers
    reach3 = reach - (0.003 / math.cos(lean) + 0.0008)
    # (07:38, the coordinator) bay (0, 3), the left column's second row: the Haze Core stands in it (placed with the
    # lamps), a few LPs leaning on the back behind it, so the walnut bay holds its violet: a lit jewel in the shelving
    lean = math.radians(10); rch = 3 * (0.003 / math.cos(lean) + 0.0008) + 0.003 * math.cos(lean) + 0.315 * math.sin(lean)
    # (W1 final critic, fix 3a) the four LPs leaning on the Haze bay's back (a purple sleeve showed) gone: records only
    # (W1 final critic, fix 4: the Mantle a dark lump against the shaded bay) the 'now playing' sleeve, pale, standing
    # face out against the linen behind the deck, its foot on the bay's shelf
    l6 = math.radians(6); r6 = (0.003 / math.cos(l6) + 0.0008) + 0.003 * math.cos(l6) + 0.315 * math.sin(l6)
    out.append(ext('sleeves', count=1, t=0.003, scatter=0, lean=6, stack='x', seed=56, rotate=90.0, covers=['cream-b'],
                   start=[x0 + 3.5 * CELL + 0.1575, yf + 0.09 - 0.0003 - r6, z0 + CELL + 0.0005 + 0.003 * math.sin(l6)]))   # (check b) on the set-back records, in the Ember's light
    # (16:43, the coordinator's default: the bay holds records, not a glowing niche) spine-out LPs either side of the Haze
    # Core, leaning a little onto each stile, their spines 2 cm in from the shelf's front, so its light rakes across them
    zs = z0 + 3 * CELL + 0.0005 + 0.003 * math.sin(math.radians(3)); l3 = math.radians(3); r3 = 14 * (0.0035 / math.cos(l3) + 0.0008) + 0.0035 * math.cos(l3) + 0.315 * math.sin(l3)
    out.append(ext('sleeves', count=14, t=0.0035, scatter=0, lean=3, stack='x', seed=54, plain={'0': os.environ.get('HAZE_END', '#6E5C46')},   # (W1 critic, fix 1; check b: 40 % read as a pale slab, 25 % L* 70) the jacket facing the ball: dark kraft, ~15 %: L* 63
                   spines=['#2B2A28', '#6E5A44', '#1F2A33', '#8A7A62', '#3A2E2A', '#C9BFA9', '#4B5A55', '#2E2B30', '#7A4E3A', '#1C1C1E', '#9A8F7A', '#36404A', '#5A4636', '#232323'], rotate=180.0,
                   start=[x0 + t / 2 + 0.0003 + r3, yf + 0.02 + 0.315, zs]))
    out.append(ext('sleeves', count=14, t=0.0035, scatter=0, lean=3, stack='x', seed=55, plain={'0': os.environ.get('HAZE_END', '#6E5C46')},   # (W1 critic, fix 1; check b: 40 % read as a pale slab, 25 % L* 70) the jacket facing the ball: dark kraft, ~15 %: L* 63
                   spines=['#3A2E2A', '#9A8F7A', '#1C1C1E', '#5A4636', '#2B2A28', '#36404A', '#7A4E3A', '#C9BFA9', '#1F2A33', '#232323', '#6E5A44', '#4B5A55', '#8A7A62', '#2E2B30'], rotate=0.0,
                   start=[x0 + CELL - t / 2 - 0.0003 - r3, yf + 0.02, zs]))
    # the top row: books. (round 7, W1-09: lived in, not staged) two bays of books laid flat with a thing on top (a small
    # stoneware bottle, a turned bowl), two LPs face out against the back, one bay half empty
    zt = z0 + (NCZ - 1) * CELL + 0.0005
    if os.environ.get('W1_TOP', 'records') == 'records':
        # (W1 final critic 17 Dec, fix 1: the top row read sparse, books and a bowl, two bays empty at 1x) records in every
        # top bay: an upright row from the left stile to about 88 % of the bay, the last four leaning onto the right
        # stile; its own seeds and spines (worn pale ones mixed in, so the row lit from below is no black band)
        pal = ['#2B2A28', '#D8CFBC', '#6E5A44', '#C4B79E', '#1F2A33', '#9A8F7A', '#E2DAC8', '#3A2E2A', '#8A7A62', '#B9AD95',
               '#4B5A55', '#CFC3AA', '#7A4E3A', '#A89C84', '#36404A', '#DDD3BF', '#5A4636', '#232323', '#BFB29A', '#6A6458']
        inner = CELL - t - 0.0006
        # (the coordinator 03:08: one arrangement repeated bay to bay) each bay its own: (mode, leaners, fill)
        PLAN = {0: ('right', 3, 0.88), 1: ('packed', 0, 0.97), 2: ('left', 4, 0.87), 3: ('right', 6, 0.84), 4: ('right', 2, 0.92)}
        for i in range(NCX):
            xl = x0 + i * CELL + t / 2 + 0.0003; xr = x0 + (i + 1) * CELL - t / 2 - 0.0003
            rnd_ = random.Random(700 + i); sp = pal[:]; rnd_.shuffle(sp)
            mode, nl, fill = PLAN[i]
            lk = math.radians(12)
            rL = (nl * (0.0035 / math.cos(lk) + 0.0008) + 0.0035 * math.cos(lk) + 0.315 * math.sin(lk)) if nl else 0.0
            l2 = math.radians(0.5 if mode == 'packed' else 1.5); per = 0.0035 / math.cos(l2) + 0.0008
            n = int((inner * fill - rL - 0.0035 * math.cos(l2) - 0.315 * math.sin(l2)) / per)
            r2 = n * per + 0.0035 * math.cos(l2) + 0.315 * math.sin(l2)
            if mode == 'left':                              # the row against the right stile, its last few leaning onto the left one
                out.append(ext('sleeves', count=n, t=0.0035, scatter=0, lean=1.5, stack='x', seed=710 + i, spines=sp, rotate=0.0,
                               start=[xr - r2, yf + 0.02, zt + 0.0035 * math.sin(l2)]))
                out.append(ext('sleeves', count=nl, t=0.0035, scatter=0, lean=12, stack='x', seed=720 + i, spines=sp[::-1][:nl], rotate=180.0,
                               start=[xl + rL, yf + 0.02 + 0.315, zt + 0.0035 * math.sin(lk)]))
                continue
            out.append(ext('sleeves', count=n, t=0.0035, scatter=0, lean=math.degrees(l2), stack='x', seed=710 + i, spines=sp, rotate=180.0,
                           start=[xl + r2, yf + 0.02 + 0.315, zt + 0.0035 * math.sin(l2)]))
            if nl:
                out.append(ext('sleeves', count=nl, t=0.0035, scatter=0, lean=12, stack='x', seed=720 + i, spines=sp[::-1][:nl], rotate=0.0,
                               start=[xr - rL, yf + 0.02, zt + 0.0035 * math.sin(lk)]))
        return out
    for i in range(NCX):
        if i in (1, 3):
            bx = x0 + (i + 0.5) * CELL
            out.append(ext('books', mode='stack', start=[bx - 0.02, yf + 0.20, zt], count=4 if i == 1 else 3, seed=140 + i))
            hz = zt + TOPSTACK_H[i] + 0.0005
            out.append(asset('ceramic_vase_03', bx - 0.04, yf + 0.20, 0.0, hz, 0.45) if i == 1 else
                       asset('wooden_bowl_01', bx - 0.02, yf + 0.19, 30.0, hz, 0.5))
        elif i == 2:                                        # two jackets face out, leaning on the back
            lean = math.radians(9); rch = 2 * (0.003 / math.cos(lean) + 0.0008) + 0.003 * math.cos(lean) + 0.315 * math.sin(lean)
            # (7b, W1-09: the two dark face-out jackets read as a small monitor) a matted print and a pale jacket
            out.append(ext('sleeves', count=2, t=0.003, scatter=0, lean=9, stack='x', seed=61, rotate=90.0, covers=['cover-w1a', 'cover-w1b'],   # (W1 re-preview critic, fix 3) two jackets used nowhere else; was cream-b, mat-print
                          
                           start=[x0 + (i + 0.5) * CELL + 0.1575, yb - 0.0005 - 0.0003 - rch, zt + 0.003 * math.sin(lean)]))
        else:
            out.append(ext('books', mode='row', start=[x0 + i * CELL + 0.012, yf + 0.03, zt],
                           length=(CELL - 0.026) * (0.5 if i == 4 else 1.0), max_h=CELL - ts - 0.03, depth=0.26, seed=100 + i))
    return out


def picture_rail(window, back_gap=None):
    """The picture rail round the room, its top at RAIL_Z, 45 x 22 mm, painted like the cornice; broken round the window
    (its frame 5 cm) and, on the back wall, round `back_gap` (x0, x1): the built-in's cornice, which it meets."""
    m = dict(material='plain', color='#D3C4AE', roughness=0.6, hung=True); hz, dp = 0.045, 0.022; zc = RAIL_Z - hz / 2
    def run(a, b, wall):
        L = b - a
        if L <= 0.01:
            return None
        if wall in ('left', 'right'):
            x = X0 + dp / 2 + 0.0005 if wall == 'left' else X1 - dp / 2 - 0.0005
            return box([dp, L, hz], [x, (a + b) / 2, zc], **m)
        y = Y1 - dp / 2 - 0.0005 if wall == 'back' else Y0 + dp / 2 + 0.0005
        return box([L, dp, hz], [(a + b) / 2, y, zc], **m)
    segs = {'left': [(Y0 + 0.001, Y1 - 0.001)], 'right': [(Y0 + 0.001, Y1 - 0.001)],
            'back': [(X0 + dp + 0.001, X1 - dp - 0.001)], 'front': [(X0 + dp + 0.001, X1 - dp - 0.001)]}
    if window['sill'] + window['size'][1] > RAIL_Z - hz:
        a, b = window['along'] - window['size'][0] / 2 - window['frame_w'] - 0.01, window['along'] + window['size'][0] / 2 + window['frame_w'] + 0.01
        (l0, l1), = segs[window['wall']]; segs[window['wall']] = [(l0, a), (b, l1)]
    if back_gap:
        (l0, l1), = segs['back']; segs['back'] = [(l0, back_gap[0]), (back_gap[1], l1)]
    return [q for w_, ss in segs.items() for a, b in ss for q in [run(a, b, w_)] if q]


def rod(wall, x, ya, yb, top):
    """A slim curtain rod (16 mm, dark bronze-black) along y from `ya` to `yb` at x, 7 mm over the sheers' top, on two
    brackets from the wall; the cornice's cove starts 0.11 down, so the brackets stop under it."""
    m = dict(material='plain', color='#2A2622', roughness=0.4, metal=0.6, hung=True); z = top + 0.007 + 0.008
    xw = X0 if wall == 'left' else X1; sg = 1 if wall == 'left' else -1; L = abs(x - xw) - 0.0005   # wall to the rod's axis
    return [box([0.016, yb - ya, 0.016], [x, (ya + yb) / 2, z], **m)] + \
           [box([L, 0.012, 0.02], [xw + sg * (0.0005 + L / 2), y_, z], **m) for y_ in (ya + 0.04, yb - 0.04)]


def gallery():
    """S1/S3's walls: framed sleeves, posters, prints and the big photograph, mixed frames at mixed heights."""
    R = dict(rotate=-90); L = dict(rotate=90); blk = '#141210'
    def f(img, size, wall, y, z, col=blk, mount=0.0, moulding=0.016):
        x = X1 if wall == 'R' else X0
        return ext('framed', image=img, size=size, moulding=moulding, color=col, mount=mount, position=[x, y, z], **(R if wall == 'R' else L))
    return [f('photo.jpg', [1.05, 0.78], 'R', 0.62, 1.58, '#1A1715', 0.08, 0.03),
            # (round 4: the two sleeves at y 1.42 sat inside the big print's span: removed, nothing passes through anything)
            f('poster-0.jpg', [0.52, 0.70], 'R', -0.30, 1.72, '#2A2420'),        # (editorial: under the picture rail)
            f('cover-03.png', [0.34, 0.34], 'R', -0.30, 1.16),
            f('cover-04.png', [0.32, 0.32], 'R', -0.80, 1.90, '#6B4A2C', 0.0, 0.02),
            f('cover-11.png', [0.34, 0.34], 'R', -0.80, 1.40),
            f('print-ink.jpg', [0.50, 0.62], 'R', -1.38, 1.60, '#E9E4DA', 0.05, 0.022),
            f('cover-05.png', [0.30, 0.30], 'R', -1.38, 1.04),
            f('poster-1.jpg', [0.50, 0.70], 'L', -1.45, 1.55),
            f('cover-02.png', [0.30, 0.30], 'L', -0.78, 1.78), f('cover-09.png', [0.30, 0.30], 'L', -0.78, 1.38),
            # round 4 (S1): one big print hung low on the right wall by the pair
            f('print-ink.jpg', [0.70, 0.88], 'R', 1.52, 1.22, '#E9E4DA', 0.06, 0.03),   # round 5: fully out of W1's turned frame
            # the front wall, seen from W2: a cluster above where the sofa looks back
            ext('framed', image='poster-0.jpg', size=[0.60, 0.80], moulding=0.025, color='#2A2420', position=[0.10, Y0, 1.62], rotate=180),
            ext('framed', image='cover-06.png', size=[0.34, 0.34], moulding=0.016, color=blk, position=[0.62, Y0, 1.85], rotate=180),
            ext('framed', image='cover-12.png', size=[0.34, 0.34], moulding=0.016, color=blk, position=[0.62, Y0, 1.42], rotate=180),
            ext('framed', image='cover-10.png', size=[0.32, 0.32], moulding=0.02, color='#6B4A2C', mount=0.0, position=[-0.42, Y0, 1.78], rotate=180),
            ext('framed', image='print-ink.jpg', size=[0.40, 0.50], moulding=0.02, color='#E9E4DA', mount=0.04, position=[-0.42, Y0, 1.25], rotate=180)]


def lean_cushion(x, w, h, t, tilt, rz, back_y, seat_z, back_top, front=1, pe=1.0, gap=0.002):
    """Where a cushion (the cushion builder's puffy box, `w` x `h` x `t`, turned [tilt, 0, 180 + rz]) stands on a seat
    at `seat_z` leaning on a back whose face is the plane y = `back_y` up to `back_top` (the room's sofa faces +y, so the
    seat is at y > back_y): its lowest point 2 mm over the seat, its nearest point below the back's top 2 mm off it."""
    a, c = math.radians(tilt), math.radians(180 + rz)
    pts = []
    for i in range(9):
        for j in range(9):
            for kz in (-1, 1):
                X, Y = i / 4 - 1, j / 4 - 1
                v = (X * w / 2 * (1 - 0.08 * (1 - Y * Y)), Y * h / 2 * (1 - 0.08 * (1 - X * X)), kz * t / 2 * (0.25 + 0.75 * ((1 - X * X) * (1 - Y * Y)) ** pe))
                y1, z1 = v[1] * math.cos(a) - v[2] * math.sin(a), v[1] * math.sin(a) + v[2] * math.cos(a)   # about x
                pts.append((v[0] * math.cos(c) - y1 * math.sin(c), v[0] * math.sin(c) + y1 * math.cos(c), z1))  # about z
    zc = seat_z + gap - min(q[2] for q in pts)
    yc = back_y + gap - min(q[1] for q in pts if q[2] + zc <= back_top)
    return [round(x, 4), round(yc, 4), round(zc, 4)]


def speakers_room():
    s = shell()
    s['set']['wall_t'] = 0.28                          # (round 7, W2-02) a 28 cm plastered reveal
    # (the clash audit, 15 Dec: the back skirting ran on through the built-in's boards) scribed out behind it, its ends
    # 1 mm off the cheeks (outer faces at x -+1.029)
    s['set']['skirting']['gaps'] = [{'wall': 'back', 'along': 0.0, 'size': [2.06]}]
    pair(s, xs=(-PAIR_X, PAIR_X), toe=TOE_W)
    cy = CON_Y; top = CON['h']                            # (round 7) the credenza stands on the boards, the rug ending in front
    s['products'].append(shots._mantle(MANTLE_O[0], MANTLE_O[1], top + 0.001, MANTLE_RZ, tint=TINT))
    P = s['set']['props']
    P += _cube_wall()
    P += picture_rail(WINDOW, back_gap=(SHELF_X0 - 0.0285 - 0.02 - 0.001, SHELF_X0 + NCX * CELL + 0.0285 + 0.02 + 0.001))
    cx0, cx1 = CON['x0'], CON['x1']; cw = cx1 - cx0
    yfr = cy - CON['d'] / 2; d_ = CON['d']; zin = CON['h'] - 0.03; hin = zin - 0.10   # its front; inside 0.10-0.47 over the rug
    CRED = [                                                 # editorial: the credenza, walnut on a recessed plinth, two sliding
        box([cw, d_, 0.03], [(cx0 + cx1) / 2, cy, CON['h'] - 0.015], **WALNUT),                         # doors and an open bay
        # (the clash audit, 15 Dec: this board was given `top` (already over the rug) and then raised again below: 8.5 mm
        # high, so the Core, the amp and Mantle stood sunk in it)
        # (the rests-on audit) the sides housed 0.5 mm into the top, the floor board 0.5 mm into the sides (joints)
        box([0.025, d_, zin - 0.08 + 0.0005], [cx0 + 0.0125, cy, 0.08 + (zin - 0.08 + 0.0005) / 2], **WALNUT_UP),
        box([0.025, d_, zin - 0.08 + 0.0005], [cx1 - 0.0125, cy, 0.08 + (zin - 0.08 + 0.0005) / 2], **WALNUT_UP),
        box([cw - 0.049, d_ - 0.01, 0.02], [(cx0 + cx1) / 2, cy + 0.005, 0.09], **WALNUT),                 # its floor, 0.08-0.10
        box([cw - 0.051, 0.012, hin], [(cx0 + cx1) / 2, cy + d_ / 2 - 0.0065, 0.10 + hin / 2], **WALNUT),   # back
        box([0.02, d_ - 0.02 - 0.013, hin - 0.001], [0.20, cy - 0.0025, 0.10 + hin / 2], **WALNUT_UP),      # the open bay's divider
        box([cw - 0.08, d_ - 0.08, 0.0795], [(cx0 + cx1) / 2, cy, 0.0795 / 2], **PLINTH),                  # plinth, 4 cm in
        # two sliding doors, 18 mm, the front one flush with the carcass, the other 2 mm behind it, overlapping 25 mm
        # (the rests-on audit) each on its runner: its foot 0.5 mm over the floor board, its head 0.5 mm under the top
        box([0.455, 0.018, hin - 0.001], [cx0 + 0.025 + 0.2275, yfr + 0.009, 0.10 + hin / 2], **WALNUT),
        box([0.455, 0.018, hin - 0.001], [0.19 - 0.2275, yfr + 0.020 + 0.009, 0.10 + hin / 2], **WALNUT),
        ext('sleeves', count=36, start=[0.215, cy - 0.16, 0.10 + 0.0005], rotate=-90, lean=2, seed=31),   # the open bay's LPs
        # the amp beside Mantle: a plain brushed front, two knobs, no marks
        ext('amp', position=[-0.52, cy + 0.02, top + 0.0005], meters=True, vu_card=os.environ.get('VU_CARD', '') or None),   # (W1 check, test a: an amber card reached only b* +17 of the +25 asked) off   # (round 7, W1-09) brushed face, lit meters, vents
        # the playing record's jacket: (round 7b, W1-08) off W1's centre axis, against the front sliding door, on the boards; (W2 preview) 7 cm right, its edge out of W2's frame
        # (W1 final critic 17 Dec, fix 3: its left edge sat on the console's left edge, both x 309.5) 9 cm right, turned 5 deg; (W2 critic 17 Dec, fix 3: its end showed at W2's right edge) 15 cm more: 5 cm outside W2 (proj.py)
        ext('sleeves', count=1, t=0.003, scatter=0, start=[-0.16, yfr - 0.0005 - (0.003 * math.cos(math.radians(14)) + 0.315 * math.sin(math.radians(14))) - 0.012, 0.0005],
            rotate=95, lean=14, seed=57),
    ]
    P += CRED
    # on the cube wall's top: the mushroom lamp, ceramics, plants
    # editorial, the built-in's top: restraint. Dry branches in a stoneware vase, one small plant (and the Haze Core)
    # (the clash audit, 15 Dec: twigs went 12 mm through the bottle vase's neck and 10 mm into the cornice): up the
    # neck's bore, and ended short of the wall. (round 7, W1-08) the vase 3/4 size (30 cm) and the twigs trimmed to end
    # 30 cm below the cornice (z 2.59)
    P += [asset('ceramic_vase_01', 0.55, MUSH[1], 20.0, SHELF_TOP + 0.0005, 0.75),
          ext('twigs', position=[0.55, MUSH[1], SHELF_TOP + 0.0005 + 0.015], stems=6, height=0.40, depth=4, seed=17,
              lean=0.05, jitter=0.006, neck=[SHELF_TOP + 0.0005 + 0.30, 0.009], clip=[0.0, 2.0, 0.0, 1.2, Y1 - 0.02, 2.89 - 0.30])]
    # (round 7, W1-08) a lower, wider plant: a fern in a clay pot, its fronds spilling over the built-in's front
    P += potted('fern_02', [0], -0.80, MUSH[1], SHELF_TOP + 0.0005, 0.9, 0.7, rot=(-0.80 * 97) % 360 + 45.0)   # (fix 7) 45 deg: its tall frond's shadow off the clean wall
    # editorial: one large painting (the small frames gone), on the window wall between the front corner and the tree, where
    # W2 sees it over the side table and its Ice Core; its centre at eye height
    # (16:22, the owner: one piece per wall, all different) a black-and-white photograph, matted and glazed in a thin black frame
    P += [ext('framed', image='photo-bw.jpg', size=[0.70, 0.95], moulding=0.018, depth=0.028, color='#151413', rough=0.35, mount=0.085,
              glazed=True, print_rough=0.55, position=[X0 + 0.0005, -2.12, 1.45], rotate=90, hung=True)]   # (07:09) the smaller one   # portrait: clear of the tree's leaves (y > -1.5)
    # the window's leaded upper lights and the radiator under it
    # (round 7, W2-02/12/15) a real window in the opening: a transom rail, the leaded light at the frame's mid-depth, a pair
    # of double-hung sashes (meeting rails, the upper sash 4 cm outside), a fastener and lifts
    P += [ext('sash_window', x=X0, along=WINDOW['along'], sill=WINDOW['sill'], size=WINDOW['size'], frame_w=WINDOW['frame_w'],
              frame_d=WINDOW['frame_d'], inset=WINDOW['inset'], cols=4, rows=3, upper=0.32,
              tints={'0,1': '#7C9A6A', '3,1': '#7C9A6A', '1,2': '#C9A24A', '2,2': '#C9A24A', '0,0': '#5E7FA0', '3,0': '#5E7FA0'}),
          # (the clash audit: it stood 10 mm into the skirting and 6.5 mm into the sill) on its brackets, 1.5 mm clear of
          # the 22 mm skirting, and 8 mm lower
          ext('radiator', x=X0 + 0.0235, along=WINDOW['along'], cols=14, h=0.572, plumbed=True, stay_back=0.0235)]   # (round 7, W2 O) plumbed
    # editorial: one large cream wool rug (generated, the Beni register), flat (8 mm), the fringe at its two ends
    # (10:08, the coordinator: stretched to 3.9 m its lattice read as tape or cables; now drawn at this rug's own size,
    # make_textures.beni_w: lozenges ~42 cm, lines 2-3 cm, wobbling and broken, ragged in a tufted pile, bump raised)
    P += [ext('rug', image='rug-beni-w', size=[RUG_X[1] - RUG_X[0], RUG_Y[1] - RUG_Y[0]], position=[sum(RUG_X) / 2, sum(RUG_Y) / 2],
              rotate=0, t=RUG_T, ripple=0.0, seed=5, fringe=0.04, bump=0.8,
              pile={'cell': 0.006, 'sink': 0.004, 'undul': 0.0015, 'edge': 0.035, 'low': 0.40, 'wobble': 0.005})]
    # editorial: the low cream boucle sofa (A), three soft modules; three linen cushions leaning on its low back, one
    # crushed; a wool throw over the left back
    sx, sy = SOFA; E_ = SOFA_E
    # (the clash audit, 15 Dec: the cushions press 6-9 mm into the seat and back modules' crowns: upholstery compressing,
    # the coordinator's rule, so sofa, cushions and book are `soft` and listed as soft contacts up to 10 mm)
    seat_z = RUG_TOP + E_['seat'] - 0.012; back_y = sy - (E_['d'] / 2 - E_['back_d']); back_top = RUG_TOP + E_['back'] - 0.08
    P += [ext('boucle_sofa', position=[sx, sy], rotate=180, z=RUG_TOP, seed=5, sat=1, color=os.environ.get('SOFA_COL', '#DDD2BF'), soft=True, v2=SOFA_V2, fabric=SOFA_FABRIC,   # (W2 critic 17 Dec, fix 1) oatmeal linen
                   nub=json.loads(os.environ.get('SOFA_NUB', '[0.025, 0.006, 0.010, 0.0025]')), loops=json.loads(os.environ.get('SOFA_LOOPS', '[0.012, 0.80]')), **E_)]   # (W2 final 19:03, blocker 2) v2: displaced nubs, sheen, crowns, a dent
    # (W2 final critic, fix 8) the crushed third cushion (sx + 0.18) was cut by W2's left edge (u -166..22): removed; the
    # sofa is behind W1's camera, so only W2 changes
    for (cx_, w_, t_, tilt, rz, col, dy) in ((sx + 0.78, 0.50, 0.16, 74, 7, '#B9AE98', 0.0), (sx - 0.70, 0.46, 0.15, 71, -10, '#8E8A7C', 0.0)):
        P.append(ext('cushion', color=col, size=[w_, w_, t_], rotate=[tilt, 0, 180 + rz], soft=True, feather=(float(os.environ.get('CUSH_FE', '0.6')) if SOFA_V2 else 0.0), weave=(float(os.environ.get('CUSH_WEAVE', '0.8')) if SOFA_V2 else 0.35), loops=(SOFA_FABRIC != 'linen'), seed=int(abs(rz)),
                     position=lean_cushion(cx_, w_, w_, t_, tilt, rz, back_y + dy, seat_z, back_top, pe=(0.6 if SOFA_V2 else 1.0), gap=(0.012 if SOFA_V2 else 0.002))))   # (v2) the fuller belly; 12 mm over the nominal seat (crowns up to 10 mm, nubs 3 mm)
    # a book left open on the seat's front, where it barely dips
    P += [ext('open_book', position=[sx + 0.767, sy + E_['d'] / 2 - 0.16, RUG_TOP + E_['seat'] - 0.004], rotate=172, color='#5A4636', size=[0.16, 0.23, 0.014], soft=True)]
    # editorial: the travertine block, styled and used: two art books, a stoneware bowl, a cup, a record out of its sleeve
    tx, ty, th = TABLE_E; T = RUG_TOP + th
    P += [ext('slab_table', position=[tx, ty], rotate=1.5, z=RUG_TOP, size=[1.10, 0.62, th], r=0.02),
          # (round 7, W2-06/17/10) re-laid: the Acid Core on the far half (about (0.15, 0.10), 20 deg off W2's axis, so the
          # ball draws round and its reflection drops behind the rail); three books of different formats at the near
          # right; the bowl and the cup, its handle to the camera, at the near left; nothing in front of or under the Core
          ext('art_books', position=[tx - 0.30, ty + 0.10, T + 0.0005], count=3, rotate=12, seed=31,   # (Acid move) to the far half   # (W2 final critic, fix 6) three different books
              books=[{'w': 0.31, 'd': 0.24, 't': 0.030, 'pages': '#F4F1EA'}, {'w': 0.27, 'd': 0.21, 't': 0.020, 'pages': '#E6D9BE', 'rz': 180.0, 'band': '#B8A06A'},
                     {'w': 0.22, 'd': 0.15, 't': 0.040, 'pages': '#BFB8AC'}],   # (W2 check: the near edge was cut by the frame)
              colors=['#2B2F38', '#C9B48A', '#6E4B3A']),
          # (Acid move) the bowl behind the Core's right in W2, overlapping the books there (no tangents)
          ext('bowl', position=[tx + 0.01, ty + 0.13, T + 0.0005], r=0.11, h=0.07),
          # (W1 re-preview: on the books its rim rose into W1's bottom edge) on the table, behind the books' far corner in W2
          ext('mug', position=[tx - 0.48 + 0.026, ty - 0.20 + 0.043, T + 0.0005], fill=0.06, rotate=120, color='#D6CCBA')]   # (W2 critic 17 Dec, fix 4) 5 cm toward the books, off the cushion's end
    # the side table by the window (its Core below; round 5, the owner: every lamp a Core)
    lx, ly = LAMP_TABLE
    P += [asset('side_table_01', lx, ly, 10.0, RUG_TOP + 0.0024),     # (the clash audit) its feet are 2.4 mm below its origin
          ext('art_books', position=[lx - 0.07, ly - 0.05, SIDE_TOP + RUG_TOP + 0.0005], count=2, rotate=10, seed=12,
              books=[{'w': 0.29, 'd': 0.23, 't': 0.030, 'pages': '#EDE6D6'}, {'w': 0.21, 'd': 0.17, 't': 0.022, 'pages': '#C9A85A', 'gilt': True, 'rz': 25.0}])]   # (rests-on) off the top's rounded edge
    # editorial: the oak lounge chair with its cognac sling in the corner under the Hemisphere, on the rug
    # (round 7, K1-01 a blocker, W1-12) the chair rebuilt (oak_lounge2: steam-bent members, oak grain, grained leather)
    P += [ext('oak_lounge2', position=list(CHAIR_W), rotate=CHAIR_RZ, z=RUG_TOP),
          # the throw half off its arm (the round member, its top 0.56), hanging outside: (round 7) a heavier herringbone
          # wool with a rolled hem, over the arm away from the left Tropos (clear of its woofer and port)
          *([ext('arm_throw', position=[CHAIR_W[0], CHAIR_W[1], RUG_TOP], rotate=CHAIR_RZ, x_in=0.25, x_out=0.33, top=0.56 + 0.0035, r=0.03,
              drop=0.36, length=0.34, y0=-0.03, color='#CDBFA4', seed=9, gather=0.006, t=0.009, hem=0.006, side=THROW_SIDE,
              weave='poly_wool_herringbone', uv=(1.2, 1.2))] if THROW == 'arm' else
            # (W2 critic 17 Dec, fix 2: a dark tea towel on the arm's outer face) an oatmeal wool throw folded into a band over
            # the back's top rail, down the pad onto the seat, in the pendant's light
            [ext('folded_throw', position=[CHAIR_W[0], CHAIR_W[1], RUG_TOP], rotate=CHAIR_RZ, w=0.38, t=0.024, xc=0.05, color='#D8CBB0', seed=12)] if THROW == 'folded' else [])]
    # editorial: one tall tree in a matte stone planter by the window (the other pots gone)
    # (W2 final 19:03 F3 and the left wall's clouds, tests T1-T4 16-17 Dec: the canopy broke the dome's and Ice's light into
    # patches on the left wall and under the cornice; no spot clear of both lines stays out of the photograph and W1) dropped
    if os.environ.get('W2_PACHIRA', '0') == '1':
      P += [ext('stone_planter', position=[-1.67, -1.00, RUG_TOP], r_top=0.24, r_bot=0.20, h=0.46),
            ext('asset_part', model='pachira_aquatica_01', keep=[6, 7], position=[-1.67, -1.00, RUG_TOP + 0.43], scale=1.0, rotate=PACH_RZ, subsurf=2,
                **({'cull': json.loads(os.environ['PACH_CULL'])} if os.environ.get('PACH_CULL') else {}))]
    # signs of use: the low LP stack on the rug by the credenza, art books on the floor by the built-in
    # (round 7b: the floor stack was cut by W1's bottom edge) out
    # round 5, the owner: the lamps as the family's own. The Hemisphere (Fog, the live build: top A without the lock, the
    # inside black, hung by its cord alone, straight, from its canopy and driver on the ceiling) over the chair's shoulder;
    # a Core (Fog, 200 lm, 2700 K) wherever a lamp stood: on the console beside Mantle (it lights the deck's end), on the
    # record wall's top, on the side table, on the low table. The lane's code at LAMPS_ROOT (654afbd7a3).
    P += [ext('lamp_env', env=HEMI_ENV),
          *family(hemis=[('fog', HEMI[0], HEMI[1], HEMI_RIM)],
                        # the owner (06:03, "use different color cores"): each Core its own colour, its own pour and LED
                        # as the lamps code has them; the Hemisphere stays Fog, the reading light
                        cores=[('ember', CORE_CON[0], CORE_CON[1], top + 0.0005, 0.0),     # beside Mantle, with the Tropos
                               # (06:25, the coordinator's rule: the editorial check still showed Haze's violet over the
                               # left wall and ceiling, so Haze and Ice swap)
                               # (07:38) in bay (0, 3), its glow held by the walnut. (08:57, the coordinator, for the
                               # 1600 final: at 1024 spp the bay read as a coloured LED niche, so the Core stands at the
                               # shelf lip, its ball 5 mm behind the shelf's front and its base 1 cm in, so the light
                               # spills onto the shelf edge and the neighbouring records. It already stands on the bay's
                               # shelf, so lower than this would mean a lower bay.)
                               ('haze', SHELF_X0 + 0.5 * CELL, SHELF_Y + 0.085, SHELF_Z0 + 3 * CELL + 0.0005, 0.0),
                               # cool, by the blue-hour window. (10:08, the coordinator: W2's 960 showed it dark; its base
                               # stood on the table top inside the two books (their top at z 0.6347), which buried the LED
                               # well. It now stands on the books, centred on the top one's measured extent, 0.5 mm up)
                               ('ice', lx - 0.045, ly - 0.057, SIDE_TOP + RUG_TOP + 0.0005 + BOOKS2_H + 0.0005, 0.0),
                               ('acid', *ACID_XY, T + 0.0005, 0.0)])]          # (06:25) a golden accent; (W1 final critic, fix 1) at the table's right end: from its old place its light, through the turned right cabinet's acrylic, made the white disc inside it (Acid-only tests); nearer W1's camera, its top under W1's bottom edge
    P += cables(cy, top)
    s['set']['props'] = P
    W_ = LM_W
    s['lights'] = {}                                      # round 5: the lamps are the family's (their own LEDs)
    # round 3: an uplight can on the floor behind each cabinet, so the wall glows behind the red glass (a real lamp)
    for sx_ in (-1, 1):
        # (round 7, W1-11) behind the turned cabinet's centre as W1 sees it (on the line from W1's eye through the
        # cabinet's centre), so the wall's hot spot falls behind the opaque woofer, not the port
        cx_ = round(sx_ * PAIR_X * (Y1 - 0.09 + 1.60) / (Y1 - 0.22 - 0.214 + 1.60), 4)
        P.append(ext('uplight', position=[cx_, Y1 - 0.09, 0.0]))
        # (W1 final critic, fix 1: the right can's bare bulb lit the turned cabinet's inside, a white disc through the red
        # acrylic) a real uplight's snoot: a spot, its cone up the wall and tilted toward it, nothing thrown into the cabinet
        UPL = os.environ.get('UPLIGHT', 'point')   # (fix 1 tests: the hot spot came from the Acid Core, not the can; the snoot darkened the room 17 L*)
        if UPL == 'point':
            s['lights'][f'uplight-{"l" if sx_ < 0 else "r"}'] = {'type': 'point', 'position': [cx_, Y1 - 0.09, 0.10],
                                                                 'power_w': round(300 * W_, 4), 'color': 2700, 'radius_m': 0.03}
        else:
            s['lights'][f'uplight-{"l" if sx_ < 0 else "r"}'] = {'type': 'spot', 'position': [cx_, Y1 - 0.09, 0.10],
                                                                 'target': [cx_, Y1 + float(os.environ.get('UPL_LEAN', 0.15)), 1.10],
                                                                 'cone_deg': float(os.environ.get('UPL_CONE', 50.0)), 'blend': 0.4,
                                                                 'power_w': round(300 * W_, 4), 'color': 2700, 'radius_m': 0.03}
    # (round 7, W2-01) the one lit room across the street: a real lamp, dimmed, in facade2's shallow room behind window (3, 1)
    # (its lamp off to the side behind the pier, so the bulb itself is not seen through the glass, only the room it lights)
    s['lights']['neighbour'] = {'type': 'point', 'position': [X0 - 7.0 - 0.22 - 0.06 - 0.55, 1.0 + 0.62, 4.75 - 0.15],
                                'power_w': round(NEIGHBOUR_LM * W_, 4), 'color': 2500, 'radius_m': 0.05}
    # (round 7, W1-09) a tall plant in a big pot in the bare strip right of the right cabinet, by the wall: the pack's
    # smaller money tree (not the big one by the window) in a tall matte stone planter, its crown over the cabinet's top
    # (7b, W1-01: jammed against the right Tropos, its pot's shadow from the can a figure on the wall) forward and right, a
    # smaller pot and tree: 30 px clear of the box, its shadow off the visible wall
    # (W1 final critic, fix 6: the can's spill threw its leaves and pot big on the side wall) 10 cm toward the camera and 8 cm in
    # from the wall (the coordinator, 01:42: the whole pot, 20 px off the frame's edge, 40 px clear of the Tropos, no wall shadows)
    TREE_W = tuple(json.loads(os.environ.get('TREE_W', '[1.96, 2.12]')))
    P += [ext('stone_planter', position=[TREE_W[0], TREE_W[1], 0.0], r_top=0.16, r_bot=0.13, h=0.42),   # (7b clash) 1 cm wider: the trunk's flare met its rim
          ext('asset_part', model='pachira_aquatica_01', keep=['bark_a', 'leaves_a'], position=[TREE_W[0], TREE_W[1], 0.42 - 0.03 + 0.0105], scale=0.70,
              rotate=90, subsurf=2)]
    # W2's view: the house across the street, a few windows lit; sheer curtains drawn back at the window's sides
    wz0, wz1 = WINDOW['sill'], WINDOW['sill'] + WINDOW['size'][1] * 0.68
    # (round 7, W2-01, the blocker) the house opposite in stucco with deep reveals, sills, lintels and 2-over-2 sashes of
    # real glass; the neighbours' rooms dark but one, a shallow room lit by a real dimmed lamp (below)
    P += [ext('facade2', x=X0 - 7.0, y0=-6.0, w=14.0, h=12.0, cols=7, rows=4, lit=[[3, 1]], color='#5E574F', reveal=0.22),
          # editorial: linen sheers to the floor, fuller (12 folds), on a slim rod just above them
          # (round 7b, W2-02: 12 regular 3 cm folds read as a vertical blind) real sheers: irregular 8-15 cm folds, 6-10 cm
          # deep, pinched at the heading, 2.2x fullness, a 1.5 cm break on the boards, sheer
          ext('sheer', x=X0 + 0.09, y0=WINDOW['along'] - 0.78 - 0.275 + SHEER_L_DY, y1=min(WINDOW['along'] - 0.78 + 0.275 + SHEER_L_DY, 0.02),   # (clash audit 17 Dec) its window-side edge (its pleats swing 6 cm) short of the radiator's valve and heads
                  top=2.8585, seed=21, fullness=2.2,     # its top 1.5 mm lower: the rings' feet
                  v2=True, fan=0.20, fan_anchor=1.0, heading=0.07, slub=True, rings=2.86 + 0.015, stop_x=RUG_X[0] - 0.009, **{'break': [0.02, 0.04]}),
          ext('sheer', x=X0 + 0.09, y0=WINDOW['along'] + 0.78 - 0.275, y1=WINDOW['along'] + 0.78 + 0.275, top=2.8585, seed=22, fullness=2.2,     # its top 1.5 mm lower: the rings' feet
                  v2=True, fan=0.20, fan_anchor=0.0, heading=0.07, slub=True, rings=2.86 + 0.015, stop_x=RUG_X[0] - 0.009, **{'break': [0.02, 0.04]})]
    P += rod('left', X0 + 0.09, WINDOW['along'] - 0.78 - 0.33 + SHEER_L_DY, WINDOW['along'] + 0.78 + 0.33, 2.86)
    P.append(ext('floor_finish', match='oak_wood_planks', floor_lin=0.09, coat=0.25, coat_rough=0.4))   # a soft satin
    s['sky'] = dict(SKY_BLUE)
    # the house's light model for the finals (clamp 0, both caustics, filter_glossy 0, 32 bounces), path guiding, adaptive
    # off (round 4: an inherited setting had left these frames at clamp 8)
    P.append(ext('path_guiding', training=128))
    s['render'].update(exposure=4.4, samples=1024, adaptive=0, clamp=0, caustics_reflective=True, caustics_refractive=True, filter_glossy=0.0,
                       bounces=32, diffuse_bounces=32, glossy_bounces=32, transmission_bounces=32, transparent_bounces=32)
    return s


def potted(model, keep, x, y, z, pot_s, plant_s, rot=None, **kw):
    """A clump from a pack, in a clay pot on its soil: planter_pot_clay is 0.22 tall, 0.27 across. `rot` 0 for a plant
    placed by a wall by its measured extents (round 4: some clumps had passed through the walls)."""
    soil = z + 0.20 * pot_s
    return [asset('planter_pot_clay', x, y, 0.0, z, pot_s),
            {'kind': 'kit', 'shape': 'cylinder', 'radius': 0.100 * pot_s, 'height': 0.004, 'position': [x, y, soil - 0.004],
             'material': 'plain', 'color': '#2A2018', 'roughness': 0.95,        # (clash audit: r 0.117, 0.113 and 0.108 went into the pot's wall)
             'hung': True},                                                  # the soil's top; the fill under it is not modelled (rests-on audit)
            ext('asset_part', model=model, keep=keep, position=[x, y, soil], scale=plant_s, rotate=(x * 97) % 360 if rot is None else rot, **kw)]


def crate(x, y, rz, seed):
    """A slatted wooden crate (0.38 x 0.36, 0.30 tall) of LPs standing in it."""
    out = []; wood = dict(material='plain', color='#8A6A48', roughness=0.8)
    for sx in (-1, 1):
        for zz in (0.02, 0.13, 0.24):
            out.append(box([0.012, 0.36, 0.07], [x + sx * 0.184, y, zz + 0.035], rz, **wood))
            out.append(box([0.38, 0.012, 0.07], [x, y + sx * 0.174, zz + 0.035], rz, **wood))
    out.append(box([0.36, 0.34, 0.012], [x, y, 0.006], rz, **wood))
    # round 5 (the critic: the crates read empty): the LPs face to back, covers to the room, leaning back on each other
    out.append(ext('sleeves', count=34, start=list(_rot_off(x, y, rz, 0.157, -0.155)) + [0.0125 + 0.0006], rotate=rz + 90, lean=6,
                   stack='x', seed=seed))
    return out


def cables(cy, top):
    """Speaker leads from behind the console along the floor to each speaker's foot; the lamps' leads along the floor."""
    k = {'kind': 'kit', 'shape': 'tube', 'radius': 0.0035, 'sides': 10, 'material': 'plain', 'color': '#151413', 'roughness': 0.5}
    yb = SHELF_Y - 0.004
    wht = dict(k, radius=0.003, color='#E7E2D8')
    # (the clash audit, 15 Dec: the leads dipped 1.6 mm into the floor and ended 3-5.5 mm inside the Tropos) 1 mm over the
    # boards, each ending flat on the floor under its cabinet's overhang (its underside at 12 mm)
    z = 0.0035 + 0.0003 + 0.001
    return [dict(k, points=[[-0.66, yb, z], [-0.95, yb - 0.01, z], [-1.10, SHELF_Y - 0.02, z], [-1.13, Y1 - 0.33, z]]),
            dict(k, points=[[0.66, yb, z], [0.95, yb - 0.01, z], [1.10, SHELF_Y - 0.02, z], [1.13, Y1 - 0.33, z]]),
            ]                                      # round 5: the amp's white lead gone (it ran to the radiator's foot)                                      # round 5: the lamps' leads gone with them (the Core is cordless)


def w1():
    s = speakers_room()
    s['title'] = 'Speakers\' room by evening: the hero wall (W1; S1 layout)'
    # round 3: from beside the sofa's left end, its back out of frame
    # editorial (07:09): frontal and square to the hi-fi wall, eye height 1.2, verticals true, just behind the sofa's back
    s['camera'] = {'position': [0.0, -1.60, 1.20], 'target': [0.0, Y1, 1.20], 'lens_mm': 30.0, 'level': True, 'fstop': 5.6, 'shift_y': -0.01,   # (7b, W1-06) 1.5 % of the height down
                   'focus': [CORE_CON[0], CORE_CON[1], CON['h'] + 0.11]}       # (round 7, F) on the Ember Core's plane
    s['render'].update(exposure=4.7)
    return s


def w2():
    """From beside the hero wall toward the sofa's front and the window."""
    s = speakers_room()
    s['title'] = 'Speakers\' room by evening: the sofa and the window (W2; S2 evening)'
    # round 3: wider, from beside the right speaker: the left Tropos at the right edge catching the window, the sofa's front
    # round 4: turned so the left Tropos stands whole at the right edge; lens 19 -> 19.6 so the console lamp's shade is out (turning cut the Tropos)
    # (round 7, W2-07) yawed about 6-7 deg toward the record wall; (7b, W2-03) instead 4.35 deg AWAY from it (from e10's -162.5 to -158.15 deg; 0.6 more at the 7b sheet, the leaning cover's sliver out):
    # the Tropos, credenza and bays leave the frame, the window near the right third
    s['camera'] = {'position': [1.95, 1.00, 1.10], 'target': [-1.763, -0.489, 0.86], 'lens_mm': 24.0, 'level': True, 'fstop': 5.6,   # editorial: 24 mm
                   'focus': [-0.207, 0.588, 0.968]}  # (round 7, F) 2.2 m out: the Acid Core (1.6 m) and Ice (4.5 m) both in its depth
    s['render'].update(exposure=4.8)
    return s


# ---- the Core's corner ------------------------------------------------------------------------------------------
NEIGHBOUR_LM = float(os.environ.get('NEIGHBOUR_LM', 80))   # (round 7) the lit room's lamp, tuned so its window reads L* 55-70
K_WALL = os.environ.get('K_WALL', '#C2A890')           # (round 7, K1-03: the clay muted; of #C69C84, #C0A592 and #C2A890 at 64 spp, the lowest rug C*)
CWIN = {'wall': 'right', 'along': -0.15, 'sill': 0.70, 'size': [1.15, 1.85], 'mullions': [1, 1], 'frame_w': 0.05, 'frame_d': 0.07}
CHAIR = (0.78, 1.55)
# (round 7, K1-04: the owner, 10 Dec, "the light is behind the chair... looks bad", and K1 repeated it) the chair turned
# 25 deg toward the lamp; the drum table 25 cm off its arm (the arm's outer face 0.33 from the chair's centre, the drum
# r 0.22), the Core on the drum's near side, so its light rakes across the seat and the backrest
# (round 7, K2-03: the Core 20-30 cm from a wall, so its light pools on the clay) the group 15 cm toward the right wall
ARM, ARM_RZ = (1.10, 1.62), -10.0
_S = (math.cos(math.radians(ARM_RZ)), math.sin(math.radians(ARM_RZ)))      # the chair's side axis, toward the table
_F = (math.sin(math.radians(ARM_RZ)), -math.cos(math.radians(ARM_RZ)))     # the way it faces
STAND = (ARM[0] + 0.80 * _S[0], ARM[1] + 0.80 * _S[1])
# (7b, K1-03: the wall beside it was a hot slab) the Core nearly centred on the drum, 9 cm further from the right wall (35 cm)
CORE_K = (STAND[0] + 0.035 * _S[0] - 0.05 * _F[0] + 0.0197, STAND[1] + 0.035 * _S[1] - 0.05 * _F[1] - 0.0037)   # (20:48, F3) 2.5 cm right, 5 cm back; (K1 final, fix 2) 2 cm more to K1's right
# (K1 final, fix 3, measured by pick scans of K1: the post hid the pot's left edge, which is at u 486; the rear-left foot
# at u 20 already) the chair 7 cm left in all, turned 14 deg back from the drum, the pot 3 cm right: 24-26 px of wall
# between the post and the pot, the foot 22 px inside the left edge
_KDX = float(os.environ.get('K_CHAIR_DX', '-0.015'))
CHAIR_K = (1.01 - 0.055 + _KDX, 1.55)   # (K1 final, fix 3) 5.5 cm camera-left with the rug, off the planter
# (the owner, 16 Dec 05:44: "Why is that chair facing the corner creepy") the chair faces OUT of the corner, its front
# three-quarters to K1's camera (35 deg off its axis), the drum and the Core 23 cm off its left arm's front; 20 cm left of
# the first try so its rear post clears the pot by 25 px and its front leg the drum by 70 (pick scans)
CHAIR_K = tuple(json.loads(os.environ.get('K_CHAIR_XY', '[0.80, 1.78]')))
# was      # (20:48) the K chair (Poly Haven's CC0 modern_arm_chair_01): back feet 9 cm short of the rug's back edge
CHAIR_K_RZ = float(os.environ.get('K_CHAIR_RZ', '-146.0'))   # the model's front is its -y: facing -56 deg in the room; was ARM_RZ - 30 + 14
_unused_ = 0.0                               # (7b, K1-01) the chair turned 30 deg more, its seat toward the drum
# K1-06: the planter changed, not the drum: slimmer and taller, glazed, 15 cm of air behind the drum, off the rug
DT_K = 0.52                                              # the drum table's height
K2_CAM_Z, K2_TILT, K2_PAN = 1.15, 17.0, 4.2 + 1.1 - 0.45   # (K2 final, fix 4) 1.1 deg right: the drum's left edge leaves the frame; (21:06) 0.45 deg back left: the case 45 px off the left edge
# was               # K2's camera height, frame-centre drop and pan (deg)
BOOKK_H = 0.028                                          # (7b, K2-02) a thinner hardback, 28 mm (art_books' t)
# (7b, K1-02) off the ball's background; (16:43) 30 cm further left, 50+ px clear of the ball in K1, standing wholly on the
# rug, 1 cm inside its edge (trimming the rug would leave a chair foot off it)
PLANT_S = float(os.environ.get('K_PLANT_S', '0.85'))   # (21:08, the coordinator) the planter and plant at 0.85, 8 cm along the back wall, back still 8 cm off it: 12 px clear of the case, 22 px to the chair in K1
PLANTER_K, PLANT_RZ = (1.85 + float(os.environ.get('K_POT_DX', '-0.08')), 2.458 + 0.21 * (1 - PLANT_S)), 180.0   # (20:48) the plant off the rug's corner; (20:54) its leaves inside both walls, ~80 px clear of the ball in K1
PLANTER_R, PLANTER_H = 0.17, 0.62   # its bore takes the tree's braided trunks
# the rug under the chair, squared to it, its table-side edge 3 cm short of the drum, its far end clear of the bookcase
RUG_K = (ARM[0] - 0.20 * _S[0] + 0.39 * _F[0], ARM[1] - 0.20 * _S[1] + 0.39 * _F[1])   # (round 7) the Beni's centre, kept for the K2 camera
# (20:48, the critic's K round: not a Beni) a flatweave squared to the room, its back edge 21 cm in front of the bookcase,
# its right edge 4 cm short of the drum, the chair's four feet 6 cm or more inside it
RUGK_X, RUGK_Y = (0.18, 1.48), (0.88, 2.42)   # (K1 critic D) 15 cm longer toward the camera; was (1.03, 2.42)
_r_ = 0   # (the owner's 05:44 note) under the turned chair, its four feet 4 cm or more inside
BOOKCASE = {'x0': -0.40, 'x1': 1.06, 'd': 0.30, 'h': 0.78}


def corner():
    s = shell(window=CWIN, wall=K_WALL)                 # (07:38) a warmer clay limewash, so Dust's orange reads amber, not olive
    s['set']['skirting']['color'] = K_WALL              # (round 7, K1-17) the skirting painted the wall's colour
    for q in s['set']['props']:
        if q.get('fn') == 'plaster_relief':
            q['hills'] = 0.0                            # round 3: under the Core's grazing light any relief read as crumpled foil
    s['products'] = []                                  # no speakers in the Core's corner
    # (the clash audit, 15 Dec: the back skirting ran on through the bookcase) scribed out behind it, 1 mm clear each end
    s['set']['skirting']['gaps'] = [{'wall': 'back', 'along': (BOOKCASE['x0'] + BOOKCASE['x1']) / 2, 'size': [BOOKCASE['x1'] - BOOKCASE['x0'] + 0.002]}]
    P = s['set']['props']
    yb = Y1
    # the low bookcase along the back wall, packed with paperbacks; on it a framed print and a branch in a jar
    bx0, bx1, bd, bh = BOOKCASE['x0'], BOOKCASE['x1'], BOOKCASE['d'], BOOKCASE['h']
    by = yb - 0.012 - bd / 2; wood = dict(WALNUT)            # editorial: walnut, as the living room's joinery
    P += [box([bx1 - bx0, bd, 0.022], [(bx0 + bx1) / 2, by, bh - 0.011], **wood),
          box([bx1 - bx0, bd, 0.05], [(bx0 + bx1) / 2, by, 0.025], material='plain', color='#2A221C', roughness=0.7),
          box([bx1 - bx0 - 0.04, bd - 0.01, 0.018], [(bx0 + bx1) / 2, by, 0.38], **wood),
          box([bx1 - bx0, 0.01, bh], [(bx0 + bx1) / 2, yb - 0.012 + 0.005 - 0.0005, bh / 2], **wood)]
    for xs in (bx0 + 0.011, (bx0 + bx1) / 2, bx1 - 0.011):
        P.append(box([0.022, bd, bh - 0.022], [xs, by, (bh - 0.022) / 2], **WALNUT_UP))
    for k, (zs, xa, xb) in enumerate(((0.05, bx0 + 0.025, (bx0 + bx1) / 2 - 0.013), (0.05, (bx0 + bx1) / 2 + 0.013, bx1 - 0.025),
                                      (0.389, bx0 + 0.025, (bx0 + bx1) / 2 - 0.013), (0.389, (bx0 + bx1) / 2 + 0.013, bx1 - 0.025))):
        P.append(ext('books', mode='row', start=[xa, by - bd / 2 + 0.02, zs + 0.0005], length=xb - xa, max_h=0.30 if zs < 0.3 else 0.36,
                     depth=0.20, seed=300 + k))
    top = bh + 0.0005
    # editorial: a framed abstract (its own, an open ink circle) hung over the bookcase
    # (round 7, K1-07) the enso 8 cm lower; (K1-14) the branches in a heavier glazed stoneware jug (24 cm, its bore 26 mm),
    # their tips clear of the frame (x 0.55)
    jug = (0.99, yb - 0.012 - 0.075); JH = 0.24   # (K1 restage) 6 cm right, off the turned backrest's shoulder; was 0.93
    _j_ = 0            # (14:19) 11 cm right, clear of the frame
    # (16:22, the owner) a woven panel on an oak rod, indigo and teal on an undyed ground, fringed: K's cool counterpoint
    P += [ext('textile_panel', image='textile-k.jpg', bump='textile-k_h.png', size=[0.50, 0.33], position=[0.45, yb - 0.0005, 1.51],   # (K1 final, fix 4) a 50 x 33 cm piece and a 4.5 cm fringe: 37.5 cm below the rod
                # (F6) 50 cm, its 5 cm fringe 15 cm above the bookcase
              rotate=0, fringe=0.045, hung=True),   # (14:19) wholly in K1's frame
          ext('stone_planter', position=[jug[0], jug[1], top], r_top=0.051, r_bot=0.058, h=JH, wall=0.025, glaze='#5B5046'),
          ext('twigs', position=[jug[0], jug[1], top + JH - 0.03 + 0.0005], stems=6, height=0.62, depth=4, seed=12,
              neck=[top + JH, 0.019], clip=[0.79, 1.5, 0.0, 1.3, Y1 - 0.02, 1.52],   # (K1 final, fix 6) 9 cm clear of the panel's edge and the rod's knob
              stands_in='stone_planter'),   # tips 20 px under K1's top edge
          ext('candle', position=[-0.0, by, top], r=0.03, h=0.11, lm=0) if False else None,
          ext('books', mode='stack', start=[0.62, by, top], count=3, seed=331)]     # (F6) right of the fringe
    P = [q for q in P if q]
    # the rug, the hoop chair with its cushion and a kilim cushion, the side table with the Core, books and a mug
    cx, cy = CHAIR
    # editorial (the corner's references, 07:09): a small cream wool rug under the chair; the oak sling chair (the living
    # room's piece) with a wool throw slung over its back rail; a small oxblood drum table at its arm with the Dust Core and
    # one book lying flat; the clutter gone, so one warm pool stands in real darkness
    rt = RUG_TOP
    # (the clash audit: its far fringe lay under the bookcase's plinth) 9 cm nearer the room
    # (20:48, the critic's K round: K reused W2's chair, throw, rug and tree) a Scandinavian lounge chair in wood and
    # leather (CC0), three-quarter toward the drum; no throw: its arms are curved wooden loops a throw would cut through
    rt = 0.0005 + 0.007                                 # (K1 final, fix 5) a 7 mm flatweave
    # (K1 final, fix 5) a heathered flatweave at true scale (4 mm ribs), a warmer flax ground, a woven taupe band, square corners
    P += [ext('rug', image='rug-k-flat2', size=[RUGK_X[1] - RUGK_X[0], RUGK_Y[1] - RUGK_Y[0]], position=[sum(RUGK_X) / 2, sum(RUGK_Y) / 2],
              rotate=0.0, t=0.007, ripple=0.0, seed=8, fringe=0.0, smooth=False, bump=0.6),
          asset('modern_arm_chair_01', CHAIR_K[0], CHAIR_K[1], CHAIR_K_RZ + 180.0, rt, 1.0)]   # the model faces +y
    sx, sy = STAND; DT = DT_K
    # (round 7, K2-07: a vignette on the drum) the Core stands on a cloth-bound hardback, its page block showing; a
    # small cup on the drum's near side, toward the chair
    bk = (sx + 0.055 * _S[0] - 0.05 * _F[0], sy + 0.055 * _S[1] - 0.05 * _F[1])   # (F3) 2.5 cm right and 5 cm back, the glasses in front
    # (K1 final critic, fix 2: a Core on books by a young tree repeated W2's back-left) the Core stands straight on the drum;
    # the teal book lies open, face down, on the chair's seat in its light, the reading cue; (fix 1: the open CC0 pair read
    # as a cord) chunky black acetate readers, folded, lens-up on the drum's front-left lacquer, 3 cm inside its edge
    rzc = math.radians(CHAIR_K_RZ + 180.0); bl = (0.12, -0.06)            # on the seat's left (drum-side) half, in the Core's light, facing K1
    bkw = (CHAIR_K[0] + math.cos(rzc) * bl[0] - math.sin(rzc) * bl[1], CHAIR_K[1] + math.sin(rzc) * bl[0] + math.cos(rzc) * bl[1])
    P += [ext('drum_table', position=[round(sx, 4), round(sy, 4), 0.0], r=0.22, h=DT),
          ext('book_open_down', position=[round(bkw[0], 4), round(bkw[1], 4), rt + 0.5482], rotate=CHAIR_K_RZ + 180.0, tilt=[-4.58, -0.75],
              rz_local=10.0, angle=11.0, size=[0.15, 0.22, 0.024], color='#3E5F5A', soft=True,
              readers=(json.loads(os.environ['K_READERS']) if os.environ.get('K_READERS') else
                       {'slim': True, 'tilt': 40.0, 'lens': [0.048, 0.032], 'side': -1, 'u': 0.08, 'y': 0.0, 'rz': -25.0})),
              # (the owner 15:32: the case's readers were bulky and hovering) slim gold-wire readers, folded and standing on the book's near half, fronts to K1: both rims' bottoms and both temple tips bear (tilt 40; the coordinator accepted 15:39); lying flat they read as a pen at K1's grazing angle   # its two edges on the seat: a pose searched on a 1 cm raycast of the model's seat (rests and clash both clear)
          # (K2 final critic, fix 5) turned 25 deg off K2's axis, their nearest point 5 cm inside the bullnose
          # (the owner 15:32) the readers are off the case: the case lies closed on the drum alone   # (K1 critic's set-down) folded, lying lens-up on the case, square with it (front-right they crowded the base in K2)   # (K2 critic, fix 3) folded, standing, leaning back on their temples, 12 deg further turned
          # (K2 final critic, fix 3: with the book gone the frame was all peach and rust) the readers' teal hard case on the
          # drum's back-right in the Core's light, tangent to the rim, 3 cm in from the edge, 9 cm clear of the ball's foot
          ext('glasses_case', position=[*json.loads(os.environ.get('CASE_XY', '[1.760, 1.505]')), DT + 0.0005], rotate=float(os.environ.get('CASE_RZ', '30')), size=[0.14, 0.06, 0.032], rough=float(os.environ.get('CASE_ROUGH', '0.65')), spec=float(os.environ.get('CASE_SPEC', '0.2')), seam=[0.0015, 0.001], seam_at=0.43,   # (the coordinator 16:16) a 1.5 mm opening line at 43 %; drier leather (spec 0.35, rough 0.65: at 0.8 the lid spread the ball's reflection, L* 44)
                # (K1+K2 critics) front-left, long side to K1, 10 cm off the base
              color=os.environ.get('CASE_COL', '#0F1A30')),   # (the coordinator 16:11: at the camera-left spot the ball lights the lid, so any blue came back mint) a very dark navy leather, ~12 % reflectance; (the coordinator 11:23, option a) a deep bottle green under Dust's light (rendered hue ~125); no albedo comes back blue-green
                # (K2 critic, fix 2) 2 cm+ clear of the base, front-right; a bluer albedo (LCh hue 258) that renders blue-green
          ext('lamp_env', env={'CORE_DOCK': '0'}),                    # round 5: off its dock, as in W1 and W2 (no cord)
          *family(cores=[('dust', round(CORE_K[0], 4), round(CORE_K[1], 4), DT + 0.0005, 0.0)])]   # Dust, on its felt foot
    # the big-leaved tree behind the Core, in a slim tall glazed pot (K1-06), 15 cm of air behind the drum
    # (20:48, the critic: a different species from W's pachira) Poly Haven's CC0 potted_plant_01 in its terracotta pot, on the
    # boards off the rug; its pebbles mesh dipped 14 mm under the floor, so the soil is a disc at their level
    # (20:54, the coordinator: no pot repeats across rooms; W1's fern is in terracotta, W1's money tree in matte stone) the
    # plant's own pot dropped for a glazed ceramic in ink blue-black; its trunk's base (the model's origin, 4.9 cm from
    # the stems' bounding-box centre) set on the pot's centre, on its soil
    ra_ = math.radians(PLANT_RZ); dx_, dy_ = 0.049 * PLANT_S, -0.021 * PLANT_S
    tb_ = (PLANTER_K[0] - (math.cos(ra_) * dx_ - math.sin(ra_) * dy_), PLANTER_K[1] - (math.sin(ra_) * dx_ + math.cos(ra_) * dy_))
    P += [ext('stone_planter', position=[PLANTER_K[0], PLANTER_K[1], 0.0], r_top=round(0.21 * PLANT_S, 4), r_bot=round(0.17 * PLANT_S, 4), h=0.50, glaze='#2C2E33'),
          ext('asset_part', model='potted_plant_01', keep=['leaves', 'stem'], anchor='stem', position=[round(tb_[0], 4), round(tb_[1], 4), 0.50 - 0.03 + 0.0005],
              scale=PLANT_S, rotate=PLANT_RZ, stands_in='stone_planter')]
    # a low leafy plant right by the Core, its leaves at the ball's height, so the shadows are big on the wall behind
    # (round 4: the low leafy plant, set clear of the wall, stood in K1's foreground over the table: out; the big plant's
    # leaves now come within 2 cm of the right wall, which gives the walls their honest leaf shadows)
    # the window's curtains, half drawn; the radiator under it; the low cabinet with a small hi-fi and records, in shadow
    # editorial: linen sheers (were heavy brown drapes), fuller, on a slim rod
    P += [{'kind': 'curtain', 'position': [X1 - 0.09, CWIN['along'] - 0.72], 'rotate_z': 90, 'size': [0.62, 2.78], 'folds': 12,
           'depth': 0.03, 'color': '#ECE4D4', 'translucent': 0.75},
          {'kind': 'curtain', 'position': [X1 - 0.09, CWIN['along'] + 0.70], 'rotate_z': 90, 'size': [0.55, 2.78], 'folds': 11,
           'depth': 0.03, 'color': '#ECE4D4', 'translucent': 0.75}]
    P += rod('right', X1 - 0.09, CWIN['along'] - 0.72 - 0.36, CWIN['along'] + 0.70 + 0.33, 2.78)
    P += picture_rail(CWIN)
    cab = (X1 - 0.325, -1.45)                         # (the clash audit) clear of the curtain's folds (x 2.13) by 5 mm
    P += [box([0.40, 0.95, 0.52], [cab[0], cab[1], 0.26], **OAKB),
          box([0.30, 0.22, 0.07], [cab[0] - 0.02, cab[1] - 0.2, 0.52 + 0.035], material='plain', color='#B8B4AA', roughness=0.35, metal=0.9),
          box([0.30, 0.22, 0.06], [cab[0] - 0.02, cab[1] - 0.2, 0.59 + 0.03], material='plain', color='#2A2928', roughness=0.4),
          ext('sleeves', count=40, start=[cab[0] - 0.10, cab[1] + 0.03, 0.52 + 0.0005], rotate=90, lean=6, seed=351)]
    s['set']['props'] = P
    s['sky'] = dict(SKY_BLUE)                           # editorial: blue hour (was a dim night)
    s['lights'] = {}                                    # the Core is the only lamp
    # round 4: the house's light model (both caustics, clamp 0, filter_glossy 0, 32 bounces) with path guiding against the
    # Core's caustic speckle
    P.append(ext('path_guiding', training=128))
    # (adaptive sampling off: it judged the Core's sparse caustic samples converged and left a mottle at 1024 spp)
    s['render'].update(exposure=7.2, samples=1024, adaptive=0, clamp=0, caustics_reflective=True, caustics_refractive=True, filter_glossy=0.0,
                       bounces=32, diffuse_bounces=32, glossy_bounces=32, transmission_bounces=32, transparent_bounces=32)
    return s


def k1():
    s = corner()
    s['title'] = 'The Core\'s corner by night: the oak sling chair, the Core (Dust) on the drum table (K1; C4/C5)'
    # round 4: from the room, the chair's front at three-quarters with the Core at its arm (C4, C5); (round 7) 20 cm
    # nearer, so the ball is 70 px or more across at 960 (K1-16)
    # (7b, K1-04) 0.5 m further back, so the chair's feet, the drum's base and the rug edge stand on the floor
    s['camera'] = {'position': [1.057, -0.541, 1.05], 'target': [1.50, 1.80, 0.50], 'lens_mm': 28.0, 'level': True, 'fstop': 4.0,
                   'focus': [round(CORE_K[0], 4), round(CORE_K[1], 4), 0.63]}          # (round 7, F) focused on the Core
    return s


def k2():
    s = corner()
    # (round 7, K2-01, the critic's blocker) K2 is K1's set with only the camera moved: over the chair's oak arm toward the
    # Core on its drum and the lit right wall, about 1.15 m from the ball, 80 mm, looking some 15 degrees down onto the
    # drum's top (level, the tilt as lens shift), the ball near the left third, the wall the open space; focused on the
    # ball's front at f/5.6 so the book and the drum's front edge hold
    cz = (CORE_K[0], CORE_K[1], DT_K + 0.0005 + 0.11)                      # (K1 final, fix 2) on the drum, no book
    arm = (ARM[0] + 0.295 * _S[0] + 0.0, ARM[1] + 0.295 * _S[1])
    d = (arm[0] - cz[0], arm[1] - cz[1]); L = math.hypot(*d); d = (d[0] / L, d[1] / L)
    # (7b sheet) the chair turned 30 deg brought its back upright into the old line: the camera swung round the Core
    ra = math.radians(float(os.environ.get('K2_ROT', 28.0)))     # 28 deg: the upright out of frame
    d = (d[0] * math.cos(ra) - d[1] * math.sin(ra), d[0] * math.sin(ra) + d[1] * math.cos(ra))
    arm = (cz[0] + L * d[0], cz[1] + L * d[1])
    cam = (arm[0] + 1.10 * d[0], arm[1] + 1.10 * d[1], K2_CAM_Z)   # (13:23) 1.7 m out; (7b, K2-02) 1.15 m high, about 20 deg down
    rt_ = (-d[1], d[0])                                          # (7b, K2-01) 9 cm to the camera's right, so the arm leaves the left edge
    if (cz[0] - cam[0]) * rt_[1] - (cz[1] - cam[1]) * rt_[0] > 0:
        rt_ = (d[1], -d[0])
    sh = float(os.environ.get('K2_SHIFT', 0.09))
    cam = (cam[0] + sh * rt_[0], cam[1] + sh * rt_[1], cam[2])
    # (20:48, the K round: the new lounge chair's high back filled the old line over the arm) the camera 1.7 m out from the
    # ball on a bearing from the room's front-right, its line clear of the chair, at the same height and lens
    bd = math.radians(float(os.environ.get('K2_BEARING', -130.0)))
    cam = (cz[0] + 1.7 * math.cos(bd), cz[1] + 1.7 * math.sin(bd), K2_CAM_Z)
    v = (cz[0] - cam[0], cz[1] - cam[1]); a = math.atan2(v[1], v[0]) - math.radians(K2_PAN)
    D = 1.2; tz = cam[2] - math.tan(math.radians(K2_TILT)) * D
    s['camera'] = {'position': [round(c, 4) for c in cam], 'target': [round(cam[0] + D * math.cos(a), 4), round(cam[1] + D * math.sin(a), 4), round(tz, 4)],
                   'lens_mm': 80.0, 'level': True, 'fstop': 5.6,
                   'focus': [round(cz[0] - 0.08 * v[0] / math.hypot(*v), 4), round(cz[1] - 0.08 * v[1] / math.hypot(*v), 4), round(cz[2], 4)]}
    s['title'] = 'The Core\'s corner by night: close on the Core on its drum, the pool on the clay wall (K2; C1/C2)'
    return s


def k2_off():
    """The critic's emitter test for K2: the Core's LEDs removed and its emitters dark; the frame should go nearly black."""
    s = k2()
    for q in s['set']['props']:
        if (q or {}).get('fn') == 'place' and q.get('cores'):
            q['path'] = LIV; q['fn'] = 'cores_off'
    s['title'] += ' (emitter test: the Core off)'
    s['render'].update(samples=64)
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


SHOTS = {'test': test, 'w1': w1, 'w2': w2, 'k1': k1, 'k2': k2, 'k2_off': k2_off}

if __name__ == '__main__':
    od = sys.argv[1]; os.makedirs(od, exist_ok=True)
    for n in (sys.argv[2:] or SHOTS):
        sh_ = SHOTS[n]()
        # (round 7, K2-02) leaves let a little light through: after every plant is in the scene
        sh_['set']['props'].append(ext('leaf_glow', amount=0.06))
        json.dump(sh_, open(os.path.join(od, f'{n}.json'), 'w'), indent=1)
        print(n)
