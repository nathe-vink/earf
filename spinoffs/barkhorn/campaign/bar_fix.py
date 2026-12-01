"""The bar set, everything back on its support (2026-11-25: the owner saw Mantle off the counter's back edge; the
coordinator's sweep, spinoffs/barkhorn/coordinator/support-sweep-live-pictures-2026-11-25.json on r46-owner-notes,
found the rest). One pass over each live frame's own rendered shot file, so the set is re-rendered once:

  1. Mantle: the asset's origin is the front-left corner of its 470 x 380 envelope (the plinth 10 mm inside it, local
     +y the back, the middle at local (0.235, 0.190)). planet_bar put that corner at (8.5, 4.32), so the plinth's
     middle stood on the back edge and two feet in the air. Now at (8.5, 3.98), rotate_z 25 kept: the plinth spans
     y 3.993-4.510, 5 cm inside the flat top's back edge (about 4.562). Its lights follow; in mantle-bar so do the
     camera, its Hemisphere and the Ember Core beside it.
  2. The three sleeves 'pulled half out' of the record wall stood 14 cm in front of the shelves, on nothing: each now
     stands on its shelf top, its front corner 5 cm past the lip (81 % of the bottom edge on the shelf), the rest among
     the records it was pulled from, within its cell, turned to the room as before.
  3. mantle-bar's now-playing sleeve and walnut stand stood over the aisle: on the counter behind Mantle's back-left;
     the room's round-36 glasses, which the camera now sees, out.
  4. The desktop hero's second drink stood inside the Ember Core: moved clear, its ice and twist with it. The pale
     'glass' on Mantle's corner in the phone hero is the room's votive (8.55, 3.97): that one votive out.
  5. bar-pendants: the cloth moved off the newspaper; the wooden bowl stands on the flat sleeve, not sunk in it.
  6. Every drink: the orange twist rests on the rim (over it, one end inside, one outside), and the ice floats in
     the drink (about 85 % under), or in a glass too shallow to float it, rests on the glass's floor.
  7. The fruit rests in its bowl. Round 36's 'record out of its sleeve' (life-record, life-sleeve) taken out; the folded napkin and the wool
     throw lie layer on layer (rolls of radius t/2); the napkin clear of the Dust Core; the sleeve stack stacked.

    python3 spinoffs/barkhorn/campaign/bar_fix.py OUTDIR [FRAME ...]
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BAR = os.path.join('renders', '2026-11-11', 'barkhorn', 'product', 'planet-bar')
SRC = {'bar-backbar-portrait': os.path.join(BAR, 'bar-backbar-portrait.shot.json'),
       'fixed9': os.path.join('renders', '2026-11-21', 'barkhorn', 'b1-test', 'fixed9.shot.json'),
       'mantle-bar': os.path.join(BAR, 'mantle-bar.shot.json'),
       'bar-pendants': os.path.join(BAR, 'bar-pendants.shot.json'),
       'bar-hero': os.path.join(BAR, 'bar-hero.shot.json')}

TOP = 1.07                       # the counter's top
OLD, NEW = (8.5, 4.32), (8.5, 3.98)
MANTLE_RZ = 25.0
MANTLE_MID = (0.235, 0.190)      # the plinth's middle from the asset's origin (the envelope's front-left corner)
WALL = dict(x0=3.40, cell=0.36, y=5.72, back=6.08, z0=1.20)   # the record wall (record_wall.build in these shots)
DIVIDER = 0.025                  # keep a pulled-out sleeve this far inside its cell's sides
CORE_SKIRT = 0.075
STAND_COVER = 'tex/cover-07.png'  # BF-6: the gray stripes, no red or orange field
# BF-6 (30 Nov): the stand's base was coplanar with the zinc top (z 1.07): the support check's rays restarted under the
# top and read a third of its footprint as unsupported, and coplanar faces render black in Cycles; 0.5 mm up, as the boards
LIFT_STAND = 0.0005
STAND_RZ = 70.0
SLEEVE_UP = 0.0006


def _rail_lean(t, foot=-0.012, rail_front=0.0073 - 0.005, rail_top=0.045):
    """The lean (deg) at which a sleeve `t` thick, its foot at `foot` (the stand's local y) SLEEVE_UP over the block,
    meets the rail's top-front edge with its back face."""
    Y, Z = rail_front - foot, rail_top - SLEEVE_UP
    d, phi = math.hypot(Y, Z), math.atan2(Z, Y)
    return round(math.degrees(math.acos(t / d) - phi), 2)                  # BF-6: turned so less of the sleeve's red disc faces mantle-bar's camera
STAND_AT = (8.36, 4.45)          # mantle-bar: the walnut stand behind Mantle's back-left (BF-6: 4 cm left, 2 cm back, clear of the plinth turned)
GLASS_MOVE = {'bar-hero': {(6.31, 4.18): (6.44, 4.15)}}              # the second drink, out of the Ember Core
# (the phone hero's 'pale glass' on Mantle's corner was the room's votive, now out; its drinks stay where they were)
PULL = 0.05                      # a pulled-out sleeve's front corner, this far past the shelf's lip
PENDANT_CLOTH = (6.40, 4.45)
PENDANT_CLOTH_RZ = 0.0          # square to the bar, so it clears the flat sleeve in front of it
THROW_W, THROW_DY = 0.38, -0.01  # the wool throw 4 cm narrower and 1 cm forward: clear of the sleeve stack behind it
FOLD_DZ = -0.0055                # its lowest point stood 5.8 mm over the counter (the ripples): down onto it
ICE = 0.024                      # an ice cube's height (kit box size z)


def _rot(dx, dy, deg):
    a = math.radians(deg)
    return dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)


def _near(a, b, tol=1e-3):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


# BF-5 (30 Nov): in fixed9, Mantle at (8.5, 3.98) was cut by the frame's bottom; at (7.95, 3.98) it is whole, on the
# flat top. Its lights move with it by its whole offset, so each keeps its old angle to it, but for mantle-side, whose
# camera-seen disc would then land in the frame: it stays where it is and is re-aimed at Mantle.
MANTLE_AT = {'fixed9': (7.95, 3.98)}
LIGHTS_FOLLOW = {'fixed9': ('track-mantle', 'mantle-front')}
# BF-5 (b), 30 Nov: re-aimed at the new Mantle, mantle-side left the pool, the far-left and the amber ball dimmer than the
# live frame; it keeps its live aim (its target at NEW, as in round 1)
LIVE_AIM = {'fixed9': ('mantle-side',)}
VOTIVE = (8.55, 3.97)
# round 2 (1 Dec): fixed9's bottom edge cut the votive's lit rim (rows 876-903); the site frame has none: out there too
VOTIVE_OUT = {'fixed9'}
# round 2 (1 Dec): fixed9's mantle-front, aimed at the counter 12 cm in front of Mantle, blew the throw to near-white;
# both lamps now aim at Mantle's body: mantle-front at its centre, track-mantle (whose 9-degree pool is wider than
# Mantle) at its right half, which keeps all of Mantle in the pool and the throw 2 degrees outside it
AIM = {'fixed9': {'mantle-front': [8.083, 4.252, 1.12], 'track-mantle': [8.243, 4.227, 1.12]}}
# round 4 (1 Dec, the critic): the two spilled over the bottom band, the stack and the counter, and greyed the vinyl at
# its grazing angle and blew the label: track-mantle narrowed to Mantle's footprint (12 degrees), at 5.0 and aimed at the
# deck just behind the platter (8.14, 4.30), so the label sits off its axis and the counter in front stays out of it; mantle-front off (crops: even lowered to the plinth's
# height it lit the vinyl, median L* 33, where track-mantle alone gives 24 with the plinth top at 29)
LIGHT_SET = {'fixed9': {'track-mantle': {'target': [8.14, 4.30, 1.10], 'spread_deg': 12, 'irradiance': 5.0},
                        'mantle-front': {'irradiance': 0.0}}}
# round 6 (1 Dec): one part taken out of a lamp's light and given a dimmer copy of the same lamp, so nothing else in the
# frame changes (light linking; the engine's receivers). Round 5 had re-aimed and dimmed track-mantle for a darker
# record and spilled onto the zinc; and with the 45 mm glass out, mantle-side (aimed along the counter's front) lit the
# throw the glass had shaded. lamp -> (part left out, copy's irradiance); 'THROW' is the throw's object, by its index
SPLIT = {'fixed9': {'track-mantle': ('record', 1.8), 'mantle-side': ('THROW', 0.15)}}
# and the 45 mm glass's shadow kept without the glass: a see-through flag of its size where it stood, facing
# mantle-side and cutting that lamp alone, so the throw and the counter's front strip stay as in round 4
GLASS_SHADOW = {}  # tried in crop E: a flag of the glass's size barely shaded the throw (its shadow from a 20 cm lamp 1.3 m off is all penumbra)
_GLASS_SHADOW_E = {'fixed9': {'at': [8.12, 3.99, 1.118], 'size_m': [0.088, 0.090], 'lamp': 'mantle-side', 'density': 0.8}}


def _not(prefix, exact=False):
    """fnmatch patterns for every name except those starting with `prefix` (or equal to it, with exact)."""
    esc = lambda c: '[' + c + ']' if c in '[]*?' else c
    pats = [''.join(map(esc, prefix[:i])) + '[!' + prefix[i] + ']*' for i in range(len(prefix))]
    pats += [''.join(map(esc, prefix[:i])) for i in range(1, len(prefix))]
    if exact:
        pats.append(''.join(map(esc, prefix)) + '?*')
    return '|'.join(pats)


def split_lights(s, name, log):
    for k, (part, irr) in SPLIT.get(name, {}).items():
        L = s['lights'].get(k)
        if not L:
            continue
        exact = part != 'THROW'
        if part == 'THROW':
            part = 'prop%d-kit' % next(i for i, p in enumerate(s['set']['props']) if (p or {}).get('fn') == 'fold')
        L['receivers'] = [_not(part, exact)]
        twin = dict(L); twin['receivers'] = [part if exact else part + '*']; twin['irradiance'] = irr
        s['lights'][k + '-' + ('record' if exact else 'throw')] = twin
        log.append(f'light {k}: {part} left out, lit by a copy at {irr}')
    g = GLASS_SHADOW.get(name)
    if g and g['lamp'] in s['lights']:
        s['lights']['glass-shadow'] = {'type': 'flag', 'position': g['at'], 'target': s['lights'][g['lamp']]['position'],
                                       'size_m': g['size_m'], 'density': g['density'], 'see_through': True, 'lights': [g['lamp']]}
        log.append(f'flag glass-shadow at {g["at"]}, {g["lamp"]} only, density {g["density"]}')


def mantle(s, name, log):
    new = MANTLE_AT.get(name, NEW)
    dx, dy = new[0] - OLD[0], new[1] - OLD[1]
    hit = False
    for b in s.get('products', []):
        if 'Mantle' in (b.get('collection') or ''):
            for inst in b['instances']:
                if _near(inst['position'], OLD):
                    inst['position'] = [new[0], new[1]] + inst['position'][2:]; hit = True
    if not hit:
        return
    log.append(f'Mantle {OLD} -> {new}')
    if math.hypot(VOTIVE[0] - new[0], VOTIVE[1] - new[1]) < 0.1 or name in VOTIVE_OUT:
        # the room's votive at (8.55, 3.97) stands 6 mm off Mantle's front-left corner at (8.5, 3.98) and reads, from
        # the phone hero, as a pale candle on the plinth: that one votive out (the room merges its votives into one mesh)
        s['set']['props'].append({'kind': 'kit', 'shape': 'ext', 'path': 'spinoffs/barkhorn/campaign/bar_life/bar_life.py',
                                  'fn': 'remove_near', 'names': ['votives', 'tealights', 'flames'], 'at': [list(VOTIVE)], 'r': 0.05})
        log.append("the room's votive at (8.55, 3.97), 6 mm off Mantle's corner, out")
    follow = LIGHTS_FOLLOW.get(name, ())
    for k, L in s.get('lights', {}).items():
        if k in ('track-mantle', 'mantle-front', 'mantle-side') and 'target' in L:
            if k in LIVE_AIM.get(name, ()):
                L['target'] = [round(L['target'][0] + NEW[0] - OLD[0], 4), round(L['target'][1] + NEW[1] - OLD[1], 4)] + L['target'][2:]
                log.append(f'light {k} keeps its live aim')
                continue
            L['target'] = [round(L['target'][0] + dx, 4), round(L['target'][1] + dy, 4)] + L['target'][2:]
            if k in follow and 'position' in L:
                L['position'] = [round(L['position'][0] + dx, 4), round(L['position'][1] + dy, 4)] + L['position'][2:]
                log.append(f'light {k} moves with Mantle (position and target)')
            else:
                log.append(f'light {k} re-aimed at Mantle from where it is')
            if k in AIM.get(name, {}):
                L['target'] = list(AIM[name][k]); log.append(f'light {k} aimed at Mantle\'s body {L["target"]}')
            if k in LIGHT_SET.get(name, {}):
                L.update(LIGHT_SET[name][k]); log.append(f'light {k} set {LIGHT_SET[name][k]}')
    split_lights(s, name, log)
    if name != 'mantle-bar':
        return
    c0 = (OLD[0] + _rot(*MANTLE_MID, MANTLE_RZ)[0], OLD[1] + _rot(*MANTLE_MID, MANTLE_RZ)[1])
    cam = s['camera']
    for k in ('position', 'target', 'focus'):
        if k in cam:
            cam[k] = [round(cam[k][0] + dx, 4), round(cam[k][1] + dy, 4)] + cam[k][2:]
    log.append('camera follows')
    for p in s['set']['props']:
        for key in ('hemispheres', 'cores'):
            for h in (p or {}).get(key, []) or []:
                if math.hypot(h['x'] - c0[0], h['y'] - c0[1]) < 0.6:
                    h['x'] = round(h['x'] + dx, 4); h['y'] = round(h['y'] + dy, 4); log.append(f'{key[:-1]} {h["tint"]} follows')


# BF-2 (30 Nov): a pulled-out sleeve passes through nothing. Each stands face-out in front of its cell's contents, its
# bottom edge on the shelf, leaning back 6 degrees (as the wall's own face-out sleeves, record_wall.py) until its top
# rests on them. The contents' fronts: the 7-inch box in (8, 3) at y 5.76, the books in (2, 1) from 5.84; a record cell
# has its records set back to 5.81 (record_wall's `setback`), none proud.
CELL_FRONT = {(8, 3): 5.76, (2, 1): 5.84}
SETBACK_FRONT = WALL['y'] + 0.09
LEAN = 6.0
# round 2 (1 Dec): the sleeve's back rests on the contents' top-front edge, not their front plane at its own top: the
# 7-inch box (8, 3) is 16 cm tall and the books in (2, 1) 28 to 30 cm, so a sleeve set by its top stood 1.2 to 2.5 cm
# clear of them. Each cell's top-front edges, (front y, height over the shelf): the box and singles from
# record_wall.py, the books read off the built scene (render.py --inbox in 1 cm slabs, 1 Dec); a record cell's
# records (set back) stand as tall as the sleeve
CELL_EDGES = {(8, 3): [(5.76, 0.16), (5.77, 0.18)],
              (2, 1): [(5.8512, 0.2924), (5.8645, 0.2826), (5.8830, 0.2771), (5.9012, 0.2999)]}


def _rest_y(edges, h, t, lean, a, hw):
    """Where a sleeve's foot (its front-bottom edge) stands so that its back, leaning `lean` (rad), rests on the
    nearest of `edges` and passes through none: an edge under its top is met by its back face, one at or over its top
    by its top-back corner."""
    top = h * math.cos(lean) - t * math.sin(lean)
    ys = [(f - (hc * math.tan(lean) + t / math.cos(lean)) if hc < top else f - (h * math.sin(lean) + t * math.cos(lean)))
          for f, hc in edges]
    return min(ys) - hw * abs(math.sin(a))
SLEEVE_TURN = {('bar-hero', 'tex/cover-10.png'): -5.0}   # the ring sleeve's turn (BF-2's crops choose it)


# BF-2 (c), 30 Nov: face-out, cover-14 made a big pale panel between the hero's Acid and Ember shades; it leaves bar-hero
# and its cell (8, 1) keeps its records as live (no setback). It stays in the other frames.
SLEEVE_OUT = {('bar-hero', 'tex/cover-14.png')}


def pulled_sleeves(s, log, name=''):
    build = next((p for p in s['set']['props'] if (p or {}).get('fn') == 'build'), None)
    for p in s['set']['props']:
        if (p or {}).get('boards'):
            out = [b for b in p['boards'] if (name, b['image']) in SLEEVE_OUT]
            if out:
                p['boards'] = [b for b in p['boards'] if b not in out]
                log.append(f'sleeve {[b["image"] for b in out]} out of {name}; its cell keeps its records')
    for p in s['set']['props']:
        for bd in (p or {}).get('boards', []) or []:
            r = bd.get('rot', [0, 0, 0])
            if not (abs(r[0] + 4.0) < 1e-6 and abs(bd['y'] - (WALL['y'] - 0.14)) < 1e-3):
                continue
            k = round((bd['z'] - WALL['z0']) / WALL['cell'])
            i = math.floor((bd['x'] - WALL['x0']) / WALL['cell'])
            front = CELL_FRONT.get((i, k))
            if front is None:                                   # a record cell: its records set back
                front = SETBACK_FRONT
                if build is not None and [i, k] not in build.get('setback', []):
                    build['setback'] = build.get('setback', []) + [[i, k]]
            rz = SLEEVE_TURN.get((name, bd['image']), 0.0)
            a, lean = math.radians(rz), math.radians(LEAN)
            h, t, hw = bd['h'], bd.get('t', 0.003), bd['w'] / 2
            y = _rest_y(CELL_EDGES.get((i, k), [(front, h)]), h, t, lean, a, hw) - 0.0005
            x = WALL['x0'] + (i + 0.5) * WALL['cell']
            z = WALL['z0'] + k * WALL['cell'] + 0.0005
            foot = y - hw * abs(math.sin(a))
            assert foot >= WALL['y'] - 1e-6, (bd['image'], name, foot)          # its front corner on the shelf
            old = (bd['x'], bd['y'], bd['z'], r[2])
            bd['x'], bd['y'], bd['z'], bd['rot'] = round(x, 4), round(y, 4), round(z, 4), [-LEAN, 0, rz]
            log.append(f'sleeve {bd["image"]} {tuple(round(v, 3) for v in old)} -> face-out at ({bd["x"]}, {bd["y"]}, {bd["z"]}) rz {rz} '
                       f'in cell ({i}, {k}), leaning on its contents (front {front:.3f})' + (', records set back' if front == SETBACK_FRONT else ''))


def stack(s, log):
    """The four sleeves waiting on the bar: each on the one below (flat boards span z - t .. z), 1 cm further in."""
    for p in s['set']['props']:
        bds = [b for b in (p or {}).get('boards', []) or [] if b['image'] in ('tex/cover-09.png', 'tex/cover-02.png', 'tex/cover-12.png', 'tex/cover-07.png')
               and b.get('rot', [0])[0] == -90.0 and abs(b['y'] - 4.25) < 0.02]
        if len(bds) == 4:
            for j, b in enumerate(bds):
                b['z'] = round(TOP + 0.0005 + b.get('t', 0.003) * (j + 1), 4)
            log.append('sleeve stack stacked (each on the one below); its back corner stays 4 mm past the edge, its middle 15 cm inside')


def mantle_bar_stand(s, log):
    props = s['set']['props']
    for p in props:
        if (p or {}).get('shape') == 'box' and p.get('size') == [0.2, 0.05, 0.022]:
            ox, oy = p['position'][0], p['position'][1]
            p['position'] = [STAND_AT[0], STAND_AT[1], TOP + LIFT_STAND]; p['rotate'] = [0, 0, STAND_RZ]
            # BF-6: the sleeve's foot on the block's front half and a back rail for it to lean on (a block alone held a
            # sleeve leaning 14 degrees with its weight behind the edge it stood on); turned so less of its red disc
            # faces the camera
            a = math.radians(STAND_RZ); ly = (-math.sin(a), math.cos(a))        # the stand's local +y (its back)
            at = lambda d: [round(STAND_AT[0] + d * ly[0], 4), round(STAND_AT[1] + d * ly[1], 4)]
            rail = {**{k: v for k, v in p.items() if k not in ('size', 'position', 'rotate')},
                    'size': [0.2, 0.01, 0.045], 'position': at(0.0073) + [TOP + LIFT_STAND + 0.022], 'rotate': [0, 0, STAND_RZ]}
            props.append(rail)
            for q in props:
                for bd in (q or {}).get('boards', []) or []:
                    if bd['image'] == 'tex/cover-00.png' and math.hypot(bd['x'] - ox, bd['y'] - oy) < 0.05:
                        # round 2 (1 Dec): leaning 14 degrees its back-bottom corner sank 0.6 mm into the block and its
                        # back stood short of the rail: 0.6 mm up, and leaned until its back meets the rail's top-front edge
                        bd['x'], bd['y'] = at(-0.012); bd['z'] = round(TOP + LIFT_STAND + 0.022 + SLEEVE_UP, 4)
                        bd['rot'] = [-_rail_lean(bd.get('t', 0.003)), 0, STAND_RZ]
                        bd['image'] = STAND_COVER     # BF-6 (30 Nov): no red disc beside the Ember Core's ball
            log.append(f'now-playing stand and sleeve ({ox:.3f}, {oy:.3f}) -> {STAND_AT}, rz {STAND_RZ}; a back rail '
                       f'(0.2 x 0.01 x 0.045) the sleeve leans on, its foot on the block\'s front half')
    for p in props:
        if (p or {}).get('fn') == 'remove':
            p['names'] += [n for n in ('glasses-r36', 'pours-r36') if n not in p['names']]
            log.append("the room's round-36 glasses removed (the camera, moved with Mantle, now sees them)")


def _drink_groups(s):
    """Each drink: its glass's centre, the liquid's top, the shell's floor, and the props that are its ice and twist."""
    out = []
    props = s['set']['props']
    for i, p in enumerate(props):
        if not p:
            continue
        if p.get('fn') == 'water_glass':
            x, y, z = p['position']
            out.append({'c': (x, y), 'foot': z, 'liquid': z + p['fill'], 'floor': z + p.get('base', 0.016), 'ice': p['ice'], 'glass': p})
        elif p.get('shape') == 'lathe' and p.get('material') == 'glass':
            x, y, z = p['position']
            nxt = props[i + 1] if i + 1 < len(props) else {}
            fill = max(q[1] for q in nxt.get('profile', [[0, 0]])) if nxt.get('shape') == 'lathe' else 0.0
            ice = [q for q in props[i + 2:i + 4] if (q or {}).get('shape') == 'box' and q.get('material') == 'frosted']
            out.append({'c': (x, y), 'foot': z, 'liquid': z + fill, 'floor': z + 0.016, 'ice': ice, 'glass': p, 'contents': nxt})
    # twists: tubes whose middle point is within 5 cm of a glass's axis
    for p in props:
        if (p or {}).get('shape') == 'tube' and p.get('material') == 'clay':
            m = p['points'][1]
            g = min(out, key=lambda g: math.hypot(m[0] - g['c'][0], m[1] - g['c'][1]), default=None)
            if g and math.hypot(m[0] - g['c'][0], m[1] - g['c'][1]) < 0.05:
                g['twist'] = p
    return out


def _half_height(size, rot):
    """Half the height of a box of `size` turned by Euler XYZ `rot` (degrees): from its centre to its lowest corner."""
    x, y, z = (math.radians(v) for v in rot)
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    r20, r21, r22 = -sy, cy * sx, cy * cx                   # the third row of Rz Ry Rx
    return 0.5 * (abs(r20) * size[0] + abs(r21) * size[1] + abs(r22) * size[2])


# round 2 (1 Dec): each cube trimmed against the built scene (measure.py, the ray-cast floor and the water's flat top):
# a cube on the floor with its lowest corner 0.3 mm over the glass's real floor, a floating one 85 % under the real
# surface (the second 1.5 mm higher); the eased cube's lowest vertex and a lathe glass's floor (0.6 mm over the
# assumed) had left cubes up to 3.7 mm in the air. (frame, glass x, glass y, cube) -> dz in mm
ICE_TRIM = {('fixed9', 8.59, 4.48, 0): -0.4, ('fixed9', 8.59, 4.48, 1): -1.0}
# the lathe drinks (the same two glasses in the other frames): floating -0.54 / -1.2, resting -2.7 / -3.4
for _n, _f, _r in (('bar-hero', (6.12, 4.04), (6.44, 4.15)), ('bar-backbar-portrait', (8.12, 3.99), (8.31, 4.13)),
                   ('bar-pendants', (6.9, 4.04), (7.09, 4.18))):
    ICE_TRIM.update({(_n, *_f, 0): -0.54, (_n, *_f, 1): -1.2, (_n, *_r, 0): -2.7, (_n, *_r, 1): -3.4})


def ice_trim(s, name, log):
    for g in _drink_groups(s):
        for j, q in enumerate(g['ice']):
            dz = ICE_TRIM.get((name, round(g['c'][0], 3), round(g['c'][1], 3), j))
            if dz:
                q['position'] = q['position'][:2] + [round(q['position'][2] + dz / 1000, 5)]
                log.append(f'ice {j} in ({g["c"][0]:.3f}, {g["c"][1]:.3f}) {dz:+.2f} mm (measured)')


def drinks(s, name, log):
    gs = _drink_groups(s)
    for g in gs:
        cx, cy = g['c']
        mv = GLASS_MOVE.get(name, {}).get((round(cx, 2), round(cy, 2)))
        if mv:
            dx, dy = mv[0] - cx, mv[1] - cy
            for q in [g['glass'], g.get('contents')] + list(g['ice']) + [g.get('twist')]:
                if q and 'position' in q:
                    q['position'] = [round(q['position'][0] + dx, 4), round(q['position'][1] + dy, 4)] + q['position'][2:]
            if g.get('twist'):
                g['twist']['points'] = [[round(v[0] + dx, 4), round(v[1] + dy, 4), v[2]] for v in g['twist']['points']]
            cx, cy = mv; g['c'] = mv
            log.append(f'drink ({g["c"][0] - dx:.2f}, {g["c"][1] - dy:.2f}) -> {mv}')
        depth = g['liquid'] - g['floor']
        centred = g['glass'].get('fn') == 'water_glass'      # BF-4: water_glass places each cube by its centre
        for j, q in enumerate(g['ice']):
            if centred:
                hz = _half_height(q.get('size', [ICE] * 3), q.get('rotate', [0, 0, 0]))
                if depth > ICE * 0.95:       # floating, 85 % of its height under the surface
                    zc = g['liquid'] - 0.85 * ICE + ICE / 2 + (0.0015 if j else 0.0)
                else:                        # on the floor: its lowest corner touches it
                    zc = g['floor'] + hz + 0.0003
                q['position'] = q['position'][:2] + [round(zc, 4)]
                continue
            if depth > ICE * 0.95:           # it floats: about 85 % under
                zb = g['liquid'] - 0.85 * ICE + (0.0015 if j else 0.0)
            else:                            # too shallow to float: on the glass's floor (its tilt lifts a corner)
                zb = g['floor'] + 0.0045 + 0.002 * j
            q['position'] = q['position'][:2] + [round(zb, 4)]
        log.append(f'ice in ({cx:.2f}, {cy:.2f}): {"floating" if depth > ICE * 0.95 else "on the floor"} (liquid top {g["liquid"]:.3f})')
        tw = g.get('twist')
        if tw:
            rim = g['foot'] + 0.092; rr = tw.get('radius', 0.0035)
            m = tw['points'][1]; a = math.atan2(m[1] - cy, m[0] - cx)
            ux, uy = math.cos(a), math.sin(a); tx, ty = -uy, ux        # out from the axis, and along the rim
            pts = [(0.033, -0.012, -0.006), (0.044, 0.0, 0.0), (0.053, 0.012, -0.009)]   # inside, on the rim, outside
            tw['points'] = [[round(cx + r * ux + t * tx, 4), round(cy + r * uy + t * ty, 4), round(rim + rr + 0.002 + dz, 4)] for r, t, dz in pts]
            log.append(f'twist on the rim of ({cx:.2f}, {cy:.2f})')


def leftovers(s, log, name=''):
    for p in s['set']['props']:
        if (p or {}).get('fn') == 'remove':
            # round 36's lit niche (planet_r36.backbar: x 8.90-9.90, z 1.02-2.08, its front at y 5.78) under the record
            # wall: the records stood through it and hid it; set back (BF-2) they show its top board across cell (16, 2)
            for n in ('life-record', 'life-sleeve', 'life-label', 'backbar-niche', 'backbar-niche-strip', 'niche-bottles'):
                if n not in p['names']:
                    p['names'].append(n)
            log.append("round 36's record, its label and sleeve, and its old lit niche under the record wall, removed")
        if (p or {}).get('fn') == 'fold':
            t = p.get('t', 0.01)
            if p.get('rr', 0.016) > t / 2 + 1e-9:
                p['rr'] = round(t / 2, 4); log.append(f'fold at ({p["x"]:.2f}, {p["y"]:.2f}): layers on each other (rr {p["rr"]})')
                if t >= 0.008:                               # the wool throw (the napkin, 4 mm, already lies on the top)
                    p['z'] = round(p['z'] + FOLD_DZ, 4); p['w'] = THROW_W; p['y'] = round(p['y'] + THROW_DY, 4)
                    log.append(f'throw down {-FOLD_DZ * 1000:.1f} mm onto the top, {THROW_W} wide, 1 cm forward: clear of the stack')


def pendants(s, log):
    props = s['set']['props']
    sleeve = None
    for p in props:
        for bd in (p or {}).get('boards', []) or []:
            if bd['image'] == 'tex/cover-09.png' and bd.get('rot') == [-90.0, 0, 0.0]:
                sleeve = bd
    if sleeve:
        sx, sy, sz = sleeve['x'], sleeve['y'] + sleeve['h'] / 2, sleeve['z']     # its middle (flat: h runs along +y)
        bowl = next(p for p in props if (p or {}).get('model') == 'wooden_bowl_01')
        bx, by, bz = bowl['position']
        dx, dy, dz = sx - bx, sy - by, sz - bz
        for p in props:
            if (p or {}).get('model') in ('wooden_bowl_01', 'food_lime_01', 'lemon') and math.hypot(p['position'][0] - bx, p['position'][1] - by) < 0.12:
                p['position'] = [round(p['position'][0] + dx, 4), round(p['position'][1] + dy, 4), round(p['position'][2] + dz, 4)]
        log.append(f'bowl and fruit ({bx:.2f}, {by:.2f}) -> on the sleeve ({sx:.3f}, {sy:.3f}, {sz:.4f})')
    for p in props:
        if (p or {}).get('shape') == 'box' and p.get('material') == 'cotton':
            p['position'] = [PENDANT_CLOTH[0], PENDANT_CLOTH[1], p['position'][2]]; p['rotate'] = [0, 0, PENDANT_CLOTH_RZ]
            log.append(f'cloth -> {PENDANT_CLOTH}, rz {PENDANT_CLOTH_RZ}, off the newspaper and the sleeve')
        for bd in (p or {}).get('boards', []) or []:
            if bd['image'] == 'tex/newspaper.png' and abs(bd['x'] - 6.97) < 1e-3:
                bd['x'] = round(bd['x'] + 0.02, 4); log.append('newspaper 2 cm right, off the sleeve\'s corner')
        if (p or {}).get('fn') == 'fold':
            p['y'] = round(p['y'] - 0.015, 4); log.append('napkin 1.5 cm further from the Dust Core')


# each fruit's lowest point onto the bowl's inner surface under it (the bowl's mesh, wooden_bowl_01_2k: its floor and wall
# height by radius), 0.5 mm clear: one lime stood 8 mm over it, the other 3 mm into it, the lemon 35 mm into the wood
FRUIT_DZ = {('food_lime_01', (0, 20, 0)): -0.0106, ('food_lime_01', (30, 0, 90)): -0.0004, ('lemon', (0, 70, 20)): 0.0395}   # then trimmed by the support check's own contact reading


def fruit(s, log):
    """The fruit in the bowl, on it (the support check: one lime 9.5 mm over the bowl, the other and the lemon about
    4 mm into it)."""
    for p in s['set']['props']:
        k = ((p or {}).get('model'), tuple((p or {}).get('rotate') or ()))
        if k in FRUIT_DZ:
            p['position'] = p['position'][:2] + [round(p['position'][2] + FRUIT_DZ[k], 4)]
            log.append(f'{k[0]} {FRUIT_DZ[k] * 1000:+.1f} mm, on the bowl')


def builds(s, log):
    """The desktop hero rendered Tropos from a scratch detail package (barkhorn-cloud.glb 3862f1973f34d0b7, gone); the
    coordinator (07:21, 09:01): the current builds, as fixed9 (cloud f80fab61440e5c87, variants c9409ba32d184d39)."""
    for b in s.get('products', []):
        if 'detail-pkg' in (b.get('def') or ''):
            b['def'] = 'studio/products/barkhorn-cloud.json'; log.append('Tropos from the current cloud build (the scratch detail package is gone)')


# round 4 (1 Dec): the 30 mm drink at (8.625, 4.48), 1.17 m out along the view (round 2: it stood 1.02 m out, cut by the bottom edge
# through its liquid; round 3: at (7.80, 3.95) under the red Core's ball in the image), right of Mantle where the
# sleeve stack stood (now out of fixed9), 31 cm from Mantle, 1.9 degrees outside track-mantle's beam, whole in frame. The throw 18 cm left in all (its right edge 2
# degrees outside mantle-front's and track-mantle's pools) and folded shorter (legs 24/20/14 cm) to stay 4 cm clear of
# the red Core
FIXED9_MOVES = {'stack_x': 8.55, 'drinks': [((8.31, 4.13), (8.59, 4.48))], 'drop': [(8.12, 3.99)], 'throw_dx': -0.18, 'throw_legs': [0.24, 0.2, 0.14],
                'stack_out': True}


def fixed9_props(s, log):
    """BF-5: clear Mantle's new place in fixed9: the sleeve stack to its right, the 30 mm drink to its front-right, the
    throw 4 cm left; each still on the flat top."""
    for p in s['set']['props']:
        bds = [b for b in (p or {}).get('boards', []) or [] if b.get('rot', [0])[0] == -90.0 and abs(b['y'] - 4.25) < 0.02]
        if len(bds) == 4 and FIXED9_MOVES.get('stack_out'):
            p['boards'] = [b for b in p['boards'] if b not in bds]
            log.append('sleeve stack out of fixed9 (round 4: cut by the bottom edge and lit, the brightest thing in frame)')
        elif len(bds) == 4:
            dx = FIXED9_MOVES['stack_x'] - bds[0]['x']
            for b in bds:
                b['x'] = round(b['x'] + dx, 4)
            log.append(f'sleeve stack {dx * 100:+.0f} cm in x, clear of Mantle')
        if (p or {}).get('fn') == 'fold' and p.get('t', 0) >= 0.008:
            p['x'] = round(p['x'] + FIXED9_MOVES['throw_dx'], 4); p['legs'] = list(FIXED9_MOVES['throw_legs'])
            log.append(f'throw {FIXED9_MOVES["throw_dx"] * 100:+.0f} cm in x, legs {p["legs"]}: outside both Mantle pools')
    # round 5: the 45 mm drink out. Under Mantle's plinth corner it read as holding the plinth up; the only spots 10 px
    # clear of the plinth (32 cm left) put it 7 px under the red Core in the frame, so there is no clean spot (F1)
    for ox, oy in FIXED9_MOVES.get('drop', []):
        g = [p for p in s['set']['props'] if (p or {}).get('fn') == 'water_glass' and _near(p['position'], (ox, oy))]
        tw = [q for q in s['set']['props'] if (q or {}).get('shape') == 'tube' and math.hypot(q['points'][1][0] - ox, q['points'][1][1] - oy) < 0.06]
        s['set']['props'] = [p for p in s['set']['props'] if p not in g + tw]
        log.append(f'drink ({ox}, {oy}) out of fixed9, {len(g)} glass, {len(tw)} twist')
    # the 30 mm drink 3.5 cm left so Tropos's corner falls across it (F2)
    for (ox, oy), (nx, ny) in FIXED9_MOVES['drinks']:
        for p in s['set']['props']:
            if (p or {}).get('fn') == 'water_glass' and _near(p['position'], (ox, oy)):
                ddx, ddy = nx - ox, ny - oy
                p['position'] = [nx, ny] + p['position'][2:]
                for q in p.get('ice', []):
                    q['position'] = [round(q['position'][0] + ddx, 4), round(q['position'][1] + ddy, 4)] + q['position'][2:]
                for q in s['set']['props']:
                    if (q or {}).get('shape') == 'tube' and math.hypot(q['points'][1][0] - ox, q['points'][1][1] - oy) < 0.06:
                        q['points'] = [[round(v[0] + ddx, 4), round(v[1] + ddy, 4), v[2]] for v in q['points']]
                log.append(f'drink ({ox}, {oy}) -> ({nx}, {ny}), its ice and twist with it')
                break


def fix(s, name):
    s = copy.deepcopy(s); log = []
    builds(s, log)
    if name == 'fixed9':
        fixed9_props(s, log)
    if name == 'bar-hero':
        # the 14 Nov patch made cell (18, 1), a 7-inch box cut by the right edge, plain records, but only in its blend:
        # the shot file never carried it, so every rebuild brought the box back (the coordinator, 14:46, BF-1)
        for p in s['set']['props']:
            if (p or {}).get('fn') == 'build' and [18, 1] not in p.get('plain', []):
                p['plain'] = p.get('plain', []) + [[18, 1]]; log.append('record wall: cell (18, 1) plain records')
    mantle(s, name, log)
    pulled_sleeves(s, log, name)
    stack(s, log)
    if name == 'mantle-bar':
        mantle_bar_stand(s, log)
    drinks(s, name, log)
    ice_trim(s, name, log)
    fruit(s, log)
    leftovers(s, log, name)
    if name == 'bar-pendants':
        pendants(s, log)
    return s, log


if __name__ == '__main__':
    od = sys.argv[1]
    os.makedirs(od, exist_ok=True)
    for n in (sys.argv[2:] or SRC):
        s, log = fix(json.load(open(os.path.join(ROOT, SRC[n]))), n)
        json.dump(s, open(os.path.join(od, n + '.json'), 'w'), indent=1)
        print(f'{n}:\n  ' + '\n  '.join(log))
