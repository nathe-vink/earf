"""Run render.py --support on a shot and, in the same built scene, measure (round 2, BF-2 / BF-4):
- each pulled sleeve (a face-out board leaning 6 degrees in the record wall): its smallest distance to every mesh in
  its cell, where its bottom edge rests, where its back touches;
- each ice cube: its lowest corner against its glass's floor and its top against the liquid's surface.
    python3.11 measure.py SHOT.json OUT.png   ->  OUT.support.json and OUT.measure.json"""
import sys, os, json, math
ROOT = '/home/user/earf'
sys.path.insert(0, os.path.join(ROOT, 'studio/engine')); sys.path.insert(0, os.path.join(ROOT, 'spinoffs/barkhorn/campaign'))
shot, outp = sys.argv[1], sys.argv[2]
sys.argv = ['render.py', shot, '--out', outp, '--support']
import support as Su
WALL = dict(x0=3.40, cell=0.36, y=5.72, back=6.08, z0=1.20)
_orig = Su.check


def measure(bpy):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    import bar_fix as B
    s = json.load(open(shot)); dg = bpy.context.evaluated_depsgraph_get()
    meshes = {}
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and not ob.hide_render:
            oe = ob.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
            vs = [mw @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]
            meshes[ob.name] = (vs, fs); oe.to_mesh_clear()
    res = {'sleeves': [], 'ice': []}

    def real_floor(gidx, vs):
        from mathutils import Vector as V
        pre = f'prop{gidx}-kit'
        ms = [n for n in meshes if (n == pre or n.startswith(pre + '-') or n == f'prop{gidx + 1}-kit') and '-ice' not in n]
        lo = min(vs, key=lambda v: v.z); best = None
        for n in ms:
            t = BVHTree.FromPolygons(*meshes[n])
            hit = t.ray_cast(V((lo.x, lo.y, lo.z + 1e-4)), V((0, 0, -1)), 0.2)
            if hit[0] is not None and (best is None or hit[0].z > best[0]):
                best = (hit[0].z, n)
        return best
    # the pulled sleeves
    for pi, p in enumerate(s['set']['props']):
        for bk, bd in enumerate((p or {}).get('boards', []) or []):
            r = bd.get('rot', [0, 0, 0])
            if not (abs(r[0] + B.LEAN) < 1e-6 and 5.70 < bd['y'] < 5.86):
                continue
            nm = f'prop{pi}-kit-{bk}'
            sv, sf = meshes[nm]; sb = BVHTree.FromPolygons(sv, sf)
            i = math.floor((bd['x'] - WALL['x0']) / WALL['cell']); k = round((bd['z'] - WALL['z0']) / WALL['cell'])
            x0 = WALL['x0'] + i * WALL['cell']; z0 = WALL['z0'] + k * WALL['cell']
            box = (x0 - 0.03, WALL['y'] - 0.02, z0 - 0.03, x0 + WALL['cell'] + 0.03, WALL['back'] + 0.01, z0 + WALL['cell'] + 0.03)
            ins = lambda q: box[0] <= q.x <= box[3] and box[1] <= q.y <= box[4] and box[2] <= q.z <= box[5]
            rows = []
            for n, (vs, fs) in meshes.items():
                if n == nm or not fs:
                    continue
                vin = [v for v in vs if ins(v)]
                ob = BVHTree.FromPolygons(vs, fs)
                if not vin and not ob.overlap(sb) and min((ob.find_nearest(v)[3] or 9) for v in sv) > 0.03:
                    continue
                d1 = min((sb.find_nearest(v)[3], v) for v in vin) if vin else (9.0, None)
                d2 = min(((ob.find_nearest(v)[3] or 9.0), v) for v in sv)
                d, at = min(d1, d2, key=lambda t: t[0])
                over = bool(ob.overlap(sb))
                rows.append({'mesh': n, 'min_mm': round(d * 1000, 2), 'overlap': over, 'at': [round(c, 4) for c in at] if at is not None else None})
            rows.sort(key=lambda r: r['min_mm'])
            lo = min(v.z for v in sv)
            bottom = [v for v in sv if v.z < lo + 0.0015]
            shelf = min((r for r in rows if r['mesh'] == 'records-shelving'), key=lambda r: r['min_mm'], default=None)
            # where the back touches: the nearest mesh other than the shelving whose nearest point is above the bottom 3 cm
            back = next((r for r in rows if r['mesh'] != 'records-shelving' and r['at'] and r['at'][2] > z0 + 0.03), None)
            res['sleeves'].append({'image': bd['image'], 'obj': nm, 'cell': [i, k], 'foot_y': bd['y'], 'lean': -r[0], 'rz': r[2],
                                   'bottom_lowest_z': round(lo, 5), 'shelf_top_z': round(z0, 4),
                                   'bottom_gap_mm': round((lo - z0) * 1000, 2), 'bottom_edge_y': [round(min(v.y for v in bottom), 4), round(max(v.y for v in bottom), 4)],
                                   'back_touch': back, 'meshes': rows[:12]})
    # the ice
    for g in B._drink_groups(s):
        gname = None
        for n in meshes:
            if '-ice' in n and n.startswith(f"prop{next(j for j, t in enumerate(s['set']['props']) if t is g['glass'])}-kit"):
                vs = meshes[n][0]; cx = sum(v.x for v in vs) / len(vs); cy = sum(v.y for v in vs) / len(vs)
                if math.hypot(cx - g['c'][0], cy - g['c'][1]) < 0.045:
                    lo = min(v.z for v in vs); hi = max(v.z for v in vs)
                    gidx = next(j for j, t in enumerate(s['set']['props']) if t is g['glass']); rf = real_floor(gidx, vs)
                    res['ice'].append({'real_floor_z': round(rf[0], 4) if rf else None, 'real_floor_mesh': rf[1] if rf else None,
                                       'lowest_minus_real_floor_mm': round((lo - rf[0]) * 1000, 2) if rf else None,'glass': [round(g['c'][0], 3), round(g['c'][1], 3)], 'cube': n, 'lowest_z': round(lo, 4), 'top_z': round(hi, 4),
                                       'floor_z': round(g['floor'], 4), 'surface_z': round(g['liquid'], 4),
                                       'lowest_minus_floor_mm': round((lo - g['floor']) * 1000, 2), 'top_minus_surface_mm': round((hi - g['liquid']) * 1000, 2),
                                       'under_share': round(max(0.0, min(1.0, (g['liquid'] - lo) / max(hi - lo, 1e-6))), 3)})
        props = s['set']['props']
        for q in g['ice']:
            if 'shape' in q and q.get('shape') == 'box':      # a lathe glass's ice: kit boxes
                n = f'prop{next(j for j, t in enumerate(props) if t is q)}-kit'
                vs = meshes[n][0]; lo = min(v.z for v in vs); hi = max(v.z for v in vs)
                gidx = next(j for j, t in enumerate(props) if t is g['glass']); rf = real_floor(gidx, vs)
                res['ice'].append({'real_floor_z': round(rf[0], 4) if rf else None, 'real_floor_mesh': rf[1] if rf else None,
                                   'lowest_minus_real_floor_mm': round((lo - rf[0]) * 1000, 2) if rf else None,'glass': [round(g['c'][0], 3), round(g['c'][1], 3)], 'cube': n, 'lowest_z': round(lo, 4), 'top_z': round(hi, 4),
                                   'floor_z': round(g['floor'], 4), 'surface_z': round(g['liquid'], 4),
                                   'lowest_minus_floor_mm': round((lo - g['floor']) * 1000, 2), 'top_minus_surface_mm': round((hi - g['liquid']) * 1000, 2),
                                   'under_share': round(max(0.0, min(1.0, (g['liquid'] - lo) / max(hi - lo, 1e-6))), 3)})
    # the real surface: a water_glass's flat water top (its lowest vertex, under the meniscus); a lathe drink's liquid top
    import bar_fix as B2
    props = s['set']['props']
    for g in B2._drink_groups(s):
        gi = next(j for j, t in enumerate(props) if t is g['glass'])
        if g['glass'].get('fn') == 'water_glass':
            vs = meshes.get(f'prop{gi}-kit-water-top', ([], []))[0]; surf = min(v.z for v in vs) if vs else None
        else:
            vs = meshes.get(f'prop{gi + 1}-kit', ([], []))[0]; surf = max(v.z for v in vs) if vs else None
        cubes = [x for x in res['ice'] if x['glass'] == [round(g['c'][0], 3), round(g['c'][1], 3)]]
        floating = (g['liquid'] - g['floor']) > B2.ICE * 0.95
        for j, x in enumerate(cubes):
            x['real_surface_z'] = round(surf, 4) if surf is not None else None
            H = x['top_z'] - x['lowest_z']
            if floating and surf is not None:
                target = surf - 0.85 * H + (0.0015 if j else 0.0); x['rule'] = 'floats, 85 % under'
            else:
                target = (x['real_floor_z'] or g['floor']) + 0.0003; x['rule'] = 'rests on the floor, 0.3 mm'
            x['dz_mm'] = round((target - x['lowest_z']) * 1000, 2); x['j'] = j
            x['top_minus_real_surface_mm'] = round((x['top_z'] - surf) * 1000, 2) if surf is not None else None
    return res


def check(bpy, scene, groups):
    r = _orig(bpy, scene, groups)
    m = measure(bpy)
    open(outp.rsplit('.', 1)[0] + '.measure.json', 'w').write(json.dumps(m, indent=1) + '\n')
    for x in m['sleeves']:
        b = x['back_touch'] or {}
        print(f"SLEEVE {x['image']} cell {x['cell']} bottom gap {x['bottom_gap_mm']} mm, back on {b.get('mesh')} {b.get('min_mm')} mm; nearest {[(q['mesh'], q['min_mm'], q['overlap']) for q in x['meshes'][:5]]}")
    for x in m['ice']:
        print(f"ICE {x['glass']} {x['cube']} lowest-realfloor {x['lowest_minus_real_floor_mm']} mm ({x['real_floor_mesh']}) lowest-floor {x['lowest_minus_floor_mm']} mm top-surface {x['top_minus_surface_mm']} mm under {x['under_share']} surf {x.get('real_surface_z')} top-realsurf {x.get('top_minus_real_surface_mm')} {x.get('rule')} dz {x.get('dz_mm')} mm")
    return r


Su.check = check
exec(open(os.path.join(ROOT, 'studio/engine/render.py')).read().replace("if __name__ == '__main__':", "if True:"), {'__name__': 'render_wrapped', '__file__': os.path.join(ROOT, 'studio/engine/render.py')})
