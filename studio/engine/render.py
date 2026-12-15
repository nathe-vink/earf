#!/usr/bin/env python3
"""The engine's render command: a shot file in, an image out, every setting from the file.

    python3 studio/engine/render.py studio/shots/earmilk/02a.json --out renders/2026-10-08/02a-e1.png
        [--set camera.lens_mm=85 --set lights.key.power_w=450]     any knob, by its dotted path
        [--apply critic/rounds/2026-10-08/02a-e1-r1.json [--only c1 c3]]   a critic's prescribed changes
        [--save-shot studio/shots/earmilk/02a.json]   write the changed shot back (after --set/--apply)
        [--samples 64 --scale 0.5]                    a quick proof
        [--crop X0 Y0 X1 Y1]                          a region, fractions of the frame from the top left
        [--masks]                                     also write NAME.mask.png (part ids) and NAME.mask.json

Beside the image it writes NAME.shot.json (the resolved shot, the exact settings used) and NAME.report.json (time,
samples, the changes applied, where each part lands in the frame, per-part statistics when --masks is on). critic/card.py reads the shot file to list
the knobs and their values; critic/measure.py reads the masks to measure a part by name.

Runs on the system Python with `bpy` (Blender 5). Lengths in metres, z up, the product at the origin facing -y.
"""
import argparse, json, math, os, sys, time
from pathlib import Path

if __name__ == '__main__':
    import importlib.util, shutil
    if importlib.util.find_spec('bpy') is None:
        # bpy 5.0.1 is built for CPython 3.11 only; under a newer python3 (a fresh container's 3.13) the renderer runs
        # itself again on python3.11, where studio/setup.sh puts it
        _py = shutil.which('python3.11')
        if _py and os.path.realpath(_py) != os.path.realpath(sys.executable):
            os.execv(_py, [_py] + sys.argv)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import shot as S  # noqa: E402


_PART_OF = {}


def _receives(o, pattern, part_of=None):
    """Whether object `o` answers to a receiver `pattern`: a part's name (`front-baffle`, `*.plinth`), or with `#N` one
    copy of it (`front-baffle#3`: the fourth copy's front alone, so a reflection card can be set for a white front and
    held off a chocolate one in the same row; 05's relit proof, where one card blew the coloured fronts out)."""
    import product as Pr  # noqa: E402  (bpy's modules load in main)
    part_of = part_of if part_of is not None else _PART_OF
    if o.name not in part_of:
        # a piece of the set, by its own name (`sweep`, `floor*`, `wall-back`): a lamp that lights the set alone, a
        # photographer's background light, or one over floating parts that puts their shadows on the floor without
        # lighting them (07's round 11: the drivers hung over a floor with no shadow under them)
        return '#' not in pattern and Pr._match(o.name, pattern)
    if '#' in pattern:
        name, _, copy = pattern.partition('#')
        return Pr._match(part_of[o.name], name) and str(o.get('instance', '')) == copy.strip()
    return Pr._match(part_of[o.name], pattern)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('shot')
    ap.add_argument('--out')
    ap.add_argument('--set', action='append', default=[], dest='sets')
    ap.add_argument('--apply'); ap.add_argument('--only', nargs='*')
    ap.add_argument('--save-shot')
    ap.add_argument('--samples', type=int); ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--crop', type=float, nargs=4)
    ap.add_argument('--masks', action='store_true')
    ap.add_argument('--masks-only', action='store_true', help='the report and the part masks for an image already rendered (a mask pass that died)')
    ap.add_argument('--threads', type=int, default=0)
    ap.add_argument('--no-render', action='store_true', help='apply and save the shot (--save-shot) without rendering')
    ap.add_argument('--probe', action='append', default=[], help='what a part mirrors into the camera (probe.py); no render')
    ap.add_argument('--inbox', action='append', default=[], help='x0,y0,z0,x1,y1,z1: every mesh with vertices in that box, and their extent there; no render')
    ap.add_argument('--pick', action='append', default=[], help='U,V (0-1 from the top left): what the camera sees there; no render')
    ap.add_argument('--support', action='store_true', help='what each product and prop stands on (support.py); no render')
    ap.add_argument('--clash', action='store_true', help='every pair of meshes that interpenetrates by more than 1 mm (clash.py); no render')
    ap.add_argument('--mirrors', action='store_true', help='with the masks, the mirror map (probe.py); --masks-only writes it anyway')
    a = ap.parse_args()
    if not a.out and not a.no_render:
        ap.error('--out is required unless --no-render')

    sh = S.load(a.shot)
    applied, pending = [], []
    if a.apply:
        applied, pending = S.apply_changes(sh, json.loads(Path(a.apply).read_text()), a.only)
    S.apply_overrides(sh, a.sets)
    if a.save_shot:
        S.save(sh, a.save_shot)
    if a.no_render:
        print(json.dumps({'applied': applied, 'pending': pending}, indent=1, default=str))
        return

    import bpy  # noqa: E402
    from mathutils import Vector  # noqa: E402
    import lights as Lt, sets as St, product as Pr  # noqa: E402

    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module='cycles')
    scene = bpy.context.scene

    # --- product -----------------------------------------------------------------------------------------------
    # one product ("product") or several side by side ("products": a list of product blocks, e.g. a family shot)
    blocks = sh.get('products') or ([sh['product']] if sh.get('product') else [])
    if sh.get('products') and (sh.get('product') or {}).get('zone_parts'):
        # `product.zone_parts` is the card's setting: in a frame of several products it holds for each block that does
        # not say otherwise (10 round 8 set it and nothing split, so its plinth lamp lit nothing)
        blocks = [{**b, 'zone_parts': b.get('zone_parts', True)} for b in blocks]
    objs, part_of = [], {}
    globals()['_PART_OF'] = part_of           # the receivers' matcher reads the parts as they are built
    centre = Vector((0, 0, 0.5))
    # each built model file the scene loads, hashed (2026-11-10, the coordinator: the model files are gitignored and built
    # in each container, so two renders of one shot file can differ by their builds; the report names the build)
    model_hash = {}
    def _hash_file(fp):
        import hashlib
        fp = Path(ROOT, fp)
        if fp.is_file() and str(fp) not in model_hash:
            model_hash[str(fp.relative_to(ROOT)) if str(fp).startswith(str(ROOT)) else str(fp)] = hashlib.sha256(fp.read_bytes()).hexdigest()[:16]
    block_objs = []                               # each product block's objects (the support check, support.py)
    for blk in blocks:
        if blk.get('asset_blend'):                # a product taken whole from an approved .blend, checked (blendasset.py)
            import blendasset
            _hash_file(blk['asset_blend'])
            o_, p_ = blendasset.place(bpy, blk, ROOT)
            objs += o_; part_of.update(p_); block_objs.append((blk.get('collection') or blk['asset_blend'], o_))
            continue
        if 'mantle-strata-v3' in blk['def']:     # (2026-11-11 15:40: the CAD-finish Mantle, steel posts, brass, lid on)
            raise SystemExit('render: the old Mantle embed is not the approved build; Mantle comes from its asset (shots._mantle)')
        pdef = Pr.load_def(blk['def'], ROOT)
        _hash_file(pdef['model'])
        for r_ in pdef.get('normals_from') or []:
            for v_ in (r_.values() if isinstance(r_, dict) else []):
                if isinstance(v_, str) and '.' in v_.rsplit('/', 1)[-1]:
                    _hash_file(v_)
        templates = Pr.import_model(bpy, Path(ROOT, pdef['model']), pdef['origin_mm'], pdef.get('axes', 'gltf'))
        if pdef.get('smooth'):
            Pr.smooth_parts(bpy, templates, pdef['smooth'])
        if pdef.get('normals_from') and not a.masks_only:
            # shading normals, and the waveguide's facets refined onto its true surface (a few tenths of a millimetre):
            # nothing a flat id mask can show, and in a frame of six copies the refined mesh took the mask pass to
            # 9.7 GB (05-e7). A shot whose waveguides are a few dozen pixels across keeps the normals and skips the
            # refinement ("normals_refine": false in its product block)
            rules = pdef['normals_from'] if blk.get('normals_refine', True) else [dict(r, refine=0) for r in pdef['normals_from']]
            Pr.normals_from(bpy, templates, rules, pdef['origin_mm'], ROOT)
        o_, p_ = Pr.place(bpy, pdef, templates, {**sh, 'product': blk}, ROOT)
        objs += o_; part_of.update(p_); block_objs.append((blk['def'].rsplit('/', 1)[-1], o_))
    if objs:
        lo, hi = Pr.bounds(objs)
        centre = (lo + hi) / 2
    mats = sh.get('materials', {})

    # --- set -----------------------------------------------------------------------------------------------------
    st = sh.get('set', {'kind': 'none'})
    if st.get('kind') == 'sweep':
        St.sweep(bpy, st, mats)
    elif st.get('kind') == 'room':
        St.room(bpy, st, mats)
    elif st.get('kind') == 'stage':
        St.stage(bpy, st, mats)                          # round 31: a diorama's own ground and sky, from kit pieces
    if (sh.get('haze') or {}).get('density', 0) > 0:
        St.haze(bpy, sh['haze'])                         # round 31: a box of haze, so a spot's beam shows

    # --- camera --------------------------------------------------------------------------------------------------
    cam_spec = sh['camera']
    cd = bpy.data.cameras.new('camera'); cam = bpy.data.objects.new('camera', cd); scene.collection.objects.link(cam)
    scene.camera = cam
    cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = cam_spec.get('sensor_mm', 36.0); cd.lens = cam_spec.get('lens_mm', 50.0)
    cd.clip_start = 0.01; cd.clip_end = cam_spec.get('clip_end', cam_spec.get('clip_end_m', 300))     # round 31b: hills kilometres off (Acid B's shots name it clip_end_m)
    C = Vector(cam_spec['position']); T = Vector(cam_spec.get('target', centre))
    W, H = sh.get('size', [1600, 1000])
    if cam_spec.get('level', True):
        # look level; shift the lens so the target lands where a tilted camera would put it (verticals stay vertical)
        d = T - C; flat = Vector((d.x, d.y, 0))
        cam.rotation_euler = flat.to_track_quat('-Z', 'Y').to_euler()
        tilt = math.atan2(d.z, flat.length)
        # (with sensor_fit HORIZONTAL, Blender's shift is in units of the frame's width, not its larger side, so on a
        # portrait frame this lands the target a little off where a tilted camera would put it; every approved picture
        # was framed with it, so it stays: the coordinator, 2026-11-09 23:24. shots._frame_rays follows it exactly)
        cd.shift_y = math.tan(tilt) * cd.lens / cd.sensor_width * (1.0 if W >= H else W / H)
    else:
        cam.rotation_euler = (T - C).to_track_quat('-Z', 'Y').to_euler()
    cam.location = C
    if cam_spec.get('roll_deg'):
        cam.rotation_euler.rotate_axis('Z', math.radians(cam_spec['roll_deg']))
    cd.shift_x += cam_spec.get('shift_x', 0.0); cd.shift_y += cam_spec.get('shift_y', 0.0)
    if cam_spec.get('fstop', 0) > 0:
        # `miniature` k: the depth of field a camera has on a model at 1:k, the tilt-shift look (the aperture k times
        # wider, so the same f-number on a k-times-smaller world: round 31's dioramas)
        cd.dof.use_dof = True; cd.dof.aperture_fstop = cam_spec['fstop'] / cam_spec.get('miniature', 1.0)
        cd.dof.aperture_blades = cam_spec.get('blades', 0)
        cd.dof.aperture_ratio = cam_spec.get('anamorphic', 1.0)
        F = cam_spec.get('focus', 'target')
        F = T if F == 'target' else Vector(F)
        cd.dof.focus_distance = (F - C).dot((T - C).normalized())
    pol = cam_spec.get('polariser') or {}
    if pol.get('strength', 0) > 0:
        import materials as M
        M.polarise(bpy, cam.rotation_euler, pol['strength'], pol.get('angle_deg', 90.0))

    # --- light -----------------------------------------------------------------------------------------------------
    sun_aim = None
    if (sh.get('sun') or {}).get('aim') and (sh.get('set') or {}).get('kind') == 'room':
        # the sun placed by where its light should land: through a window's point onto a point in the room
        az, el = St.sun_through_window(sh['set'], sh['sun']['aim'])
        sh['sun']['azimuth_deg'], sh['sun']['elevation_deg'] = round(az, 2), round(el, 2)
        sun_aim = {'azimuth_deg': round(az, 2), 'elevation_deg': round(el, 2)}
    if 'sun' in sh and sh['sun'].get('irradiance', 0) > 0:
        Lt.sun(bpy, sh['sun'])
    Lt.world(bpy, sh.get('sky', {'kind': 'gradient'}), sh.get('sun'))
    for name, spec in (sh.get('lights') or {}).items():
        if not spec or spec.get('off'):
            continue
        kind = spec.get('type', 'area')
        ob = {'area': Lt.area, 'spot': Lt.spot, 'point': Lt.point, 'panel': Lt.panel, 'flag': Lt.flag}[kind](bpy, name, spec, centre)
        if spec.get('receivers') and kind != 'flag':
            set_objs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name not in part_of and not o.get('engine_light')]
            recv = [o for o in objs + set_objs if any(_receives(o, r) for r in spec['receivers'])]
            if not recv:
                # receivers matching no part: Cycles lights everything from a lamp whose receiver collection is empty
                # (07 e12: '*.plinth' in an exploded view lit the whole product, the white side 200 to 234); left out,
                # and the card says so
                for o in [ob] + Lt.twins(bpy, ob):
                    o.hide_render = True
                pending.append({'id': f'lights.{name}', 'why': f'its receivers {spec["receivers"]} match no part in this frame, so the engine left it out'})
                continue
            for o in [ob] + Lt.twins(bpy, ob):
                Lt.link_receivers(bpy, o, recv)
        elif kind in ('area', 'spot', 'point') and spec.get('shadow_on_set', 1.0) < 1.0:
            # the lamp's shadow on the set lightened, the product's light and shadows as they were
            set_objs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name not in part_of and not o.get('engine_light')]
            Lt.split_set_shadow(bpy, ob, objs, set_objs, max(0.0, spec['shadow_on_set']))
    # a flag scoped to some lamps (`lights`: [names]) shades only those; every other lamp sees through it
    for fname, fspec in (sh.get('lights') or {}).items():
        if fspec and not fspec.get('off') and fspec.get('type') == 'flag' and fspec.get('lights'):
            Lt.scope_flag(bpy, bpy.data.objects[fname], set(fspec['lights']))
    # a flag that runs into a surface of the set draws a dark line where it meets it, whatever lamps it shades (08's
    # round 10: a net 2.7 m deep at 10 cm over the left floor ran into the sweep's curve 1.1 m back, a black rod across
    # the copy space that the critic took for a stray object); the report and the card name it
    flag_cross = _flags_crossing_set(bpy, sh, part_of)
    for c in flag_cross:
        print(f"flag {c['flag']} crosses " + (f"the set ({c['set']})" if 'set' in c else f"the lamp {c['lamp']}"))
    gl = sh.get('glints') or []
    names = list(gl.keys()) if isinstance(gl, dict) else [str(i) for i in range(len(gl))]
    gl = list(gl.values()) if isinstance(gl, dict) else list(gl)
    glint_log = []
    for i, (gname, g) in enumerate(zip(names, gl)):
        if not g:
            continue                                                       # a gap in a list of glints
        recv = [o for o in objs if any(_receives(o, r) for r in g['receivers'])] if g.get('receivers') else objs
        if not recv:
            glint_log.append({'glint': gname, 'skipped': f'its receivers {g.get("receivers")} match no part in this frame'})
            continue
        g, note = Lt.true_glint(bpy, g, recv, C)
        glint_log.append({'glint': gname, **note})
        if note.get('skipped'):
            continue
        ob = Lt.glint(bpy, f'glint{i}', g, C)
        if g.get('receivers'):
            for o in [ob] + Lt.twins(bpy, ob):
                Lt.link_receivers(bpy, o, recv)

    # --- render settings ---------------------------------------------------------------------------------------------
    R = sh.get('render', {})
    scene.render.engine = 'CYCLES'
    cy = scene.cycles
    cy.device = 'CPU'
    cy.samples = a.samples or R.get('samples', 256)
    cy.use_adaptive_sampling = R.get('adaptive', 0.02) > 0
    if cy.use_adaptive_sampling:
        cy.adaptive_threshold = R.get('adaptive', 0.02)
    cy.use_denoising = R.get('denoise', True)
    if cy.use_denoising:
        cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.max_bounces = R.get('bounces', 12); cy.diffuse_bounces = min(cy.max_bounces, R.get('diffuse_bounces', 6))
    # light trapped in a thick sheet (20 mm acrylic, seen through its edge) bounces many times before it gets out; cut
    # short, the edge renders black (round 31's critics), so a shot may raise these
    cy.glossy_bounces = min(cy.max_bounces, R.get('glossy_bounces', 8))
    cy.transmission_bounces = min(cy.max_bounces, R.get('transmission_bounces', 8))
    cy.transparent_max_bounces = max(cy.transparent_max_bounces, R.get('transparent_bounces', 0))
    cy.volume_bounces = R.get('volume_bounces', 2)      # a material with a volume (frosted) scatters inside it
    if 'volume_biased' in R:                            # big heterogeneous volumes (fog, cloud) march faster biased
        cy.volume_biased = R['volume_biased']
    if 'volume_step_rate' in R:
        cy.volume_step_rate = R['volume_step_rate']
    if 'volume_max_steps' in R:
        cy.volume_max_steps = R['volume_max_steps']
    cy.sample_clamp_indirect = R.get('clamp', 10.0)
    cy.blur_glossy = R.get('filter_glossy', 0.5)
    # caustics off by default (noise); a shot may turn them on so light reaches what stands behind clear parts (round
    # 31b: the lining inside a tinted acrylic cabinet, lit by the sky through the acrylic)
    cy.caustics_reflective = bool(R.get('caustics_reflective', False))
    cy.caustics_refractive = bool(R.get('caustics_refractive', False))
    if a.threads:
        scene.render.threads_mode = 'FIXED'; scene.render.threads = a.threads
    scene.render.resolution_x = int(W * a.scale); scene.render.resolution_y = int(H * a.scale)
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    if a.crop or R.get('crop'):
        x0, y0, x1, y1 = a.crop or R['crop']
        scene.render.use_border = True; scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = x0, x1
        scene.render.border_min_y, scene.render.border_max_y = 1 - y1, 1 - y0
    vs = scene.view_settings
    vs.view_transform = R.get('view', 'Khronos PBR Neutral')
    if R.get('look'):
        vs.look = R['look']
    vs.exposure = R.get('exposure', 0.0)
    if R.get('white_balance_k'):
        vs.use_white_balance = True; vs.white_balance_temperature = R['white_balance_k']; vs.white_balance_tint = R.get('white_balance_tint', 10.0)
    if R.get('format') == 'EXR':
        # scene-linear radiance, no view transform: what the meter reads
        scene.render.image_settings.file_format = 'OPEN_EXR'; scene.render.image_settings.color_depth = '32'
    else:
        scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_depth = '8'

    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    if a.inbox:
        dg = bpy.context.evaluated_depsgraph_get()
        for bx in a.inbox:
            x0, y0, z0, x1, y1, z1 = (float(t) for t in bx.split(','))
            for ob in bpy.data.objects:
                if ob.type != 'MESH' or ob.hide_render:
                    continue
                oe = ob.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
                pts = [mw @ v.co for v in me.vertices]
                ins = [q for q in pts if x0 <= q.x <= x1 and y0 <= q.y <= y1 and z0 <= q.z <= z1]
                oe.to_mesh_clear()
                if ins:
                    lo = [min(q[i] for q in ins) for i in range(3)]; hi = [max(q[i] for q in ins) for i in range(3)]
                    print(f'INBOX {bx}: {ob.name} {len(ins)} verts, x {lo[0]:.4f}-{hi[0]:.4f} y {lo[1]:.4f}-{hi[1]:.4f} z {lo[2]:.4f}-{hi[2]:.4f}')
            # and whatever crosses the box without a vertex in it: rays along +x through it on a 5 mm grid
            import support as Su
            bvh, owner = Su._tree(bpy); hits = {}
            yy = y0
            while yy <= y1:
                zz = z0
                while zz <= z1:
                    o = Vector((x0, yy, zz))
                    for _ in range(12):
                        loc, _n, idx, dist = bvh.ray_cast(o, Vector((1, 0, 0)), x1 - o.x)
                        if loc is None:
                            break
                        h = hits.setdefault(owner[idx], [9e9, -9e9, 9e9, -9e9, 9e9, -9e9])
                        h[0] = min(h[0], loc.x); h[1] = max(h[1], loc.x); h[2] = min(h[2], loc.y); h[3] = max(h[3], loc.y); h[4] = min(h[4], loc.z); h[5] = max(h[5], loc.z)
                        o = loc + Vector((1e-4, 0, 0))
                    zz += 0.005
                yy += 0.005
            for nm, h in sorted(hits.items()):
                print(f'INBOX {bx}: rays hit {nm}: x {h[0]:.4f}-{h[1]:.4f} y {h[2]:.4f}-{h[3]:.4f} z {h[4]:.4f}-{h[5]:.4f}')
        return
    if a.pick:
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=scene)]     # top-right, bottom-right, bottom-left, top-left
        for uv in a.pick:
            u, v = (float(t) for t in uv.split(','))
            top = fr[3].lerp(fr[0], u); bot = fr[2].lerp(fr[1], u); pt = top.lerp(bot, v)
            o = cam.matrix_world.translation; d = (pt - o).normalized(); hits = []
            for _ in range(6):
                hit, loc, _n, _i, ob, _m = scene.ray_cast(dg, o, d)
                if not hit:
                    break
                hits.append(f'{ob.name} at ({loc.x:.3f}, {loc.y:.3f}, {loc.z:.3f})'); o = loc + d * 1e-4
            print(f'PICK {uv}: ' + ' | '.join(hits))
        return
    if a.clash:
        import support as Su, clash as Cl
        pg = [g for lbl, ob in block_objs for g in Su.split(lbl, ob)]
        props_ = sh.get('set', {}).get('props', []) or []
        import re as re_
        def _pi(o):
            if 'engine_prop' in o:
                return int(o['engine_prop'])
            mt = re_.match(r'prop(\d+)-', o.name); return int(mt.group(1)) if mt else -1
        boxes = {o.name for o in bpy.data.objects if 0 <= _pi(o) < len(props_) and (props_[_pi(o)] or {}).get('shape') == 'box'}
        lamps = []
        for p_ in props_:
            for h in (p_ or {}).get('hemispheres', []):
                lamps.append((f"hemisphere at ({h['x']:.2f}, {h['y']:.2f})", h['x'], h['y'], h['rim_z'] - 0.4, 9.0, 0.35))
            for c_ in (p_ or {}).get('cores', []):
                lamps.append((f"core at ({c_['x']:.2f}, {c_['y']:.2f})", c_['x'], c_['y'], c_['floor_z'] - 0.02, c_['floor_z'] + 0.3, 0.12))
        inside = []                                   # a prop that says it stands in another (`stands_in`: that prop's fn)
        for i_, p_ in enumerate(props_):
            if (p_ or {}).get('stands_in'):
                xy = (p_.get('position') or p_.get('start'))[:2]
                c_ = [(abs(q.get('position', [9, 9])[0] - xy[0]) + abs(q.get('position', [9, 9])[1] - xy[1]), j)
                      for j, q in enumerate(props_) if (q or {}).get('fn') == p_['stands_in']]
                if c_ and min(c_)[0] < 0.05:
                    inside.append((i_, min(c_)[1]))
        soft = [i_ for i_, p_ in enumerate(props_) if (p_ or {}).get('soft')]   # upholstery and soft things (`soft`: true)
        HUNG = ('stretched_canvas', 'curtain', 'rod', 'cornice', 'pane', 'twigs', 'asset_part', 'uplight_glow', 'hanging_plant', 'facade', 'facade2',
                'throw', 'arm_throw', 'drape')       # hung on a wall, held in a pot or vase, or draped over something
        hung = [i_ for i_, p_ in enumerate(props_) if (p_ or {}).get('fn') in HUNG or (p_ or {}).get('kind') == 'curtain' or (p_ or {}).get('hung')]
        st_ = sh.get('set', {}); walls = None
        if st_.get('kind') == 'room':
            (cx_, cy_), (W_, D_) = st_.get('center', [0, 0])[:2], st_['size'][:2]; walls = [cx_ - W_ / 2, cy_ - D_ / 2, cx_ + W_ / 2, cy_ + D_ / 2]
        res = Cl.check(bpy, pg, boxes=boxes, lamps=lamps, inside=inside, soft=soft, hung=hung, walls=walls,
                       hung_lamps=[i_ for i_, l_ in enumerate(lamps) if l_[0].startswith('hemisphere')])
        res['shot'] = a.shot
        out.with_suffix('.clash.json').write_text(json.dumps(res, indent=1) + '\n')
        print(f"CLASH {res['clashes']} pairs over {res['tol_mm']:.0f} mm (of {res['pairs_tested']} tested); board joints apart: {len(res['joints'])}; in a container: {len(res['contained'])}; soft contacts: {len(res['soft'])}")
        for r in res['soft']:
            print(f"SOFT  {r['depth_mm']:6.1f} mm  {r['a']}  x  {r['b']}")
        print(f"RESTS {res['floats']} things floating or hovering")
        for r in res['floating']:
            print(f"FLOAT {r['state']:9s} bears {r['bears']:.2f} hovering {r['hovering']:.2f} min gap {r['min_gap_mm']} mm  {r['group']}  {r['objects']}  z {r['z']}")
        for r in res['worst'][:40]:
            print(f"CLASH {r['depth_mm']:6.1f} mm  {r['a']} [{r['a_group']}]  x  {r['b']} [{r['b_group']}]  at {tuple(r['at'])}")
        return
    if a.support:
        import support as Su
        skip = [i for i, p in enumerate(sh.get('set', {}).get('props', []) or []) if p and p.get('fn') in ('room', 'build')]
        pg = [g for lbl, ob in block_objs for g in Su.split(lbl, ob)]
        res = Su.check(bpy, scene, Su.groups_from_scene(bpy, pg, skip, sh.get('set', {}).get('props', [])))
        out.with_suffix('.support.json').write_text(json.dumps({'shot': a.shot, 'groups': res}, indent=1) + '\n')
        for r in res:
            print(f"SUPPORT {r['group'][:40]:40s} z {r['z_min']:.3f} standing {r['standing']!s:5s} contact {r['contact_supported']:.2f} "
                  f"footprint {r['footprint_supported']:.2f} gap {r['gap_below_m']} below {r['below']} overhang {r['overhang_m']} margin {r['edge_margin_m']} on {r['on'][:2]}")
        return
    if a.probe:
        import probe as Pb
        res = {}
        for pat in a.probe:
            if '#' in pat:          # 'part#x0,y0,x1,y1': a per-pixel map of what shades that box of the part, per lamp
                pp, bx = pat.split('#')
                res[pat] = Pb.shadow_map(bpy, scene, cam, objs, part_of, pp, Pr._match, [int(v) for v in bx.split(',')],
                                         str(out.with_suffix('.shadows.png')))
            elif '@' in pat:        # 'part@x0,y0,x1,y1': a per-pixel map of what that box of the part reflects
                pp, bx = pat.split('@')
                res[pat] = Pb.reflection_map(bpy, scene, cam, objs, part_of, pp, Pr._match, [int(v) for v in bx.split(',')],
                                             str(out.with_suffix('.map.png')))
            else:
                res[pat] = Pb.reflections(bpy, scene, cam, objs, part_of, pat, Pr._match)
        out.with_suffix('.probe.json').write_text(json.dumps({'shot': a.shot, 'scale': a.scale, 'glints': glint_log, 'probes': res}, indent=1) + '\n')
        for pat, r in res.items():
            print(f'{pat}: {r.get("pixels_sampled", 0)} pixels sampled' + (f' ({r["error"]})' if 'error' in r else ''))
            for what, v in r.get('seen', {}).items():
                print(f'  {v["share"] * 100:5.1f}%  {what:34s} box {v["box_px"]}  az {v["az_deg"]}  el {v["el_deg"]}')
        return
    scene.render.filepath = str(out.resolve())
    t1 = time.time()
    if a.masks_only:
        if not out.exists():
            ap.error(f'--masks-only: {out} is not rendered yet')
        a.masks = True
    else:
        # a new frame: the raw kept by the last retouch at this path is stale
        out.with_suffix('.raw.png').unlink(missing_ok=True)
        bpy.ops.render.render(write_still=True)
    t2 = time.time()

    report = {'shot': a.shot, 'image': str(out), 'seconds': {'build': round(t1 - t0, 1), 'render': round(t2 - t1, 1)},
              'samples': int(cy.samples), 'size': [scene.render.resolution_x, scene.render.resolution_y],
              'applied': applied, 'pending': pending, 'sets': a.sets, 'glints': glint_log, 'sun_aim': sun_aim,
              'flags_crossing_set': flag_cross, 'model_hash': model_hash,
              'centre': [round(c, 4) for c in centre]}
    if scene.get('engine_notes'):                          # what a set's kit_ext recorded about the frame (a proof)
        report['notes'] = json.loads(scene['engine_notes'])
    tside = Path(a.shot).with_suffix('.tune.json')
    if tside.exists():
        report['tuning'] = json.loads(tside.read_text())

    report['parts_2d'] = _parts_2d(scene, cam, objs, part_of)
    # the retouch (retouch.py) matches the paints to their swatches in the finished frame; it needs the swatch mask
    ret = sh.get('retouch') or {}
    ret_on = bool(ret.get('enabled')) and R.get('format') != 'EXR'
    # the finish (finish.py): the white point, contrast and sharpening set in post, around the retouch
    fin = sh.get('finish') or {}
    fin_on = bool(fin.get('enabled')) and R.get('format') != 'EXR'
    if a.masks_only or (a.masks and a.mirrors):
        # what each product pixel mirrors (probe.py), before the mask pass overrides the materials and hides the lamps:
        # the critic reads which lamp, panel or surface draws a reflection instead of guessing (03's round 8 graded
        # rim_left for the waveguide's wall, which mirrors the glint5 panel)
        import probe as Pb
        mm = Pb.mirror_map(bpy, scene, cam, objs, part_of, str(out.with_suffix('.mirror.png')))
        report['mirrors'] = {'image': str(out.with_suffix('.mirror.png')), 'step': mm['step'], 'parts': mm['parts']}
    if a.masks or ret_on:
        report['masks'] = _masks(bpy, scene, objs, part_of, out)
    if ret_on or fin_on:
        # the post chain: raw -> the finish's tone -> the retouch -> the finish's sharpening -> the frame
        import shutil, finish as Fn
        raw = out.with_suffix('.raw.png')
        if not raw.exists():
            shutil.copy(out, raw)
        leg = json.loads(out.with_suffix('.swatch.json').read_text()) if ret_on else None
        mlp = out.with_suffix('.mask.json')
        pr = Fn.post(str(raw), str(out), fin if fin_on else None, ret if ret_on else None,
                     str(out.with_suffix('.swatch.png')) if ret_on else None, leg,
                     str(out.with_suffix('.mask.png')), json.loads(mlp.read_text()) if mlp.exists() else None)
        if pr['retouch']:
            report['retouch'] = pr['retouch']
            for p_ in report['retouch']['paints']:
                print(f"retouch {p_['paint']}#{p_['copy']} ({p_['mode']}): dE {p_['de_before']} -> {p_['de_after']}")
        if pr['finish']:
            report['finish'] = f_ = pr['finish']
            print(f"finish: white {f_['white_in']:g} -> {f_['white_out']:g} (gain {f_['gain']}), contrast {f_['contrast']:g}, "
                  f"clarity {f_['clarity']:g}, sharpen {f_['sharpen']:g} at {f_['sharpen_px']:g} px")
    S.save(sh, out.with_suffix('.shot.json'))
    out.with_suffix('.report.json').write_text(json.dumps(report, indent=1, default=str) + '\n')
    for gl_ in glint_log:
        if gl_.get('skipped') or gl_.get('normal_off_deg', 0) > 10:
            print('glint', gl_)
    print(f'{out}  {report["seconds"]}  samples {report["samples"]}')


def _flags_crossing_set(bpy, sh, part_of):
    """The flags whose face meets a surface of the set or a lamp's emitting face: [{flag, set}] or [{flag, lamp}]. Both
    kinds of flag: `lights.NAME` of type flag, and the set's cards (`set.flags[i]` as flagI, `set.bounces[i]` as
    bounceI; the S4b critics, 24 Nov: the old audit read only the first kind, and a card the horn lamp passed through
    went unreported). A lamp is its area light's rectangle or disc, or a mesh emitter's own faces."""
    import math
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    def world(o):
        M = o.matrix_world
        vs = [M @ v.co for v in o.data.vertices]
        return vs, BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons])
    def box(vs):
        return (Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))),
                Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs))))
    def apart(a, b):
        return any(a[1][k] < b[0][k] - 1e-4 or a[0][k] > b[1][k] + 1e-4 for k in range(3))
    def lamp_face(o):
        L = o.data; M = o.matrix_world
        if L.shape in ('DISK', 'ELLIPSE'):
            rx, ry = L.size / 2, (L.size_y if L.shape == 'ELLIPSE' else L.size) / 2
            loc = [(rx * math.cos(2 * math.pi * i / 24), ry * math.sin(2 * math.pi * i / 24)) for i in range(24)]
            vs = [M @ Vector((0, 0, 0))] + [M @ Vector((x, y, 0)) for x, y in loc]
            return vs, BVHTree.FromPolygons(vs, [(0, i + 1, (i + 1) % 24 + 1) for i in range(24)])
        hx, hy = L.size / 2, (L.size_y if L.shape == 'RECTANGLE' else L.size) / 2
        vs = [M @ Vector((x, y, 0)) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
        return vs, BVHTree.FromPolygons(vs, [(0, 1, 2, 3)])
    bpy.context.view_layer.update()                  # the lamps were just placed: their matrices are stale until then
    cards = {f'flag{i}' for i, f in enumerate((sh.get('set') or {}).get('flags', [])) if f and not f.get('off')}
    cards |= {f'bounce{i}' for i, f in enumerate((sh.get('set') or {}).get('bounces', [])) if f and not f.get('off')}
    flags = [n for n, f in (sh.get('lights') or {}).items() if f and not f.get('off') and f.get('type') == 'flag'] + sorted(cards)
    flag_names = set(flags)
    set_objs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.name not in part_of and not o.get('engine_light')
                and not o.hide_render and o.visible_camera and o.name not in flag_names]
    lamps = []
    for o in bpy.context.scene.objects:
        if o.hide_render or o.name in flag_names:
            continue
        if o.type == 'LIGHT' and o.data.type == 'AREA' and o.data.energy > 0:
            lamps.append((o.name, lamp_face(o)))
        elif o.type == 'MESH' and o.get('engine_light'):
            lamps.append((o.name, world(o)))
    out = []
    for fname in flags:
        fo = bpy.data.objects.get(fname)
        if fo is None or fo.type != 'MESH':
            continue
        fv, fb = world(fo)
        fbox = box(fv)
        for o in set_objs:
            if apart(fbox, box([o.matrix_world @ Vector(c) for c in o.bound_box])):
                continue
            if fb.overlap(world(o)[1]):
                out.append({'flag': fname, 'set': o.name})
        for ln, (lv, lb) in lamps:
            if not apart(fbox, box(lv)) and fb.overlap(lb):
                out.append({'flag': fname, 'lamp': ln})
    return out


def _parts_2d(scene, cam, objs, part_of):
    """Where each part lands in the frame, in pixels from the top left: its box's centre and the box's extent, and its
    distance in front of the camera. For callouts and labels laid over the image (a deck, an exploded view)."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    # a render evaluates the scene; without one (--masks-only) the parts' and the camera's matrices are stale until
    # the view layer updates: 07-e6's exploded parts came out behind the camera, thousands of pixels off the frame
    bpy.context.view_layer.update()
    W, H = scene.render.resolution_x, scene.render.resolution_y
    out = {}
    for ob in objs:
        if ob.hide_render:
            continue
        cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        pts = [world_to_camera_view(scene, cam, c) for c in cs]
        ctr = world_to_camera_view(scene, cam, sum(cs, Vector()) / 8)
        xs = [p.x * W for p in pts]; ys = [(1 - p.y) * H for p in pts]
        out[ob.name] = {'part': part_of[ob.name], 'centre_px': [round(ctr.x * W, 1), round((1 - ctr.y) * H, 1)],
                        'box_px': [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))], 'depth_m': round(ctr.z, 3)}
    return out


def _masks(bpy, scene, objs, part_of, out):
    """A second, flat render where each part's pixels carry its id (red channel, 1 to 255), for measuring by part."""
    names = sorted(set(part_of.values()))
    ids = {n: i + 1 for i, n in enumerate(names)}
    for o in scene.objects:
        if o.type == 'MESH':
            o.pass_index = ids.get(part_of.get(o.name), 0)
    # the studio's equipment (the set's flags and bounce cards), id 255 and seen by the camera for this pass, so any of
    # it inside the frame and not behind the product shows in the mask: the equipment-in-frame audit (2026-11-09, the
    # coordinator's third audit after floor cards that a cast read at 0 % showed at the tall's edge). Must read 0 px
    kit = [o for o in scene.objects if o.type == 'MESH' and (o.name.startswith('flag') or o.name.startswith('bounce'))]
    kit_cam = [(o, o.visible_camera) for o in kit]
    for o in kit:
        o.pass_index = 255; o.visible_camera = True
    # and the hidden-object audit's ground truth (the coordinator, 23:10): every other mesh the camera cannot see, and
    # every area lamp drawn as its own rectangle, id 254 and visible for this pass. Must read 0 px but for a practical's
    # bulb in its fitting
    hid = [o for o in scene.objects if o.type == 'MESH' and o not in kit and not o.visible_camera and not o.hide_render]
    kit_cam += [(o, o.visible_camera) for o in hid]
    hid_ids = {}
    nxt = 254
    for o in hid:
        o.pass_index = max(nxt, len(names) + 1); hid_ids[o.pass_index] = o.name; nxt -= 1; o.visible_camera = True
    lamp_planes = []
    for L in [o for o in scene.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and not o.hide_render and o.data.energy > 0]:
        sx = L.data.size; sy = L.data.size_y if L.data.shape in ('RECTANGLE', 'ELLIPSE') else L.data.size
        me = bpy.data.meshes.new('audit-lamp-' + L.name)
        me.from_pydata([(-sx / 2, -sy / 2, 0), (sx / 2, -sy / 2, 0), (sx / 2, sy / 2, 0), (-sx / 2, sy / 2, 0)], [], [(0, 1, 2, 3)])
        ob = bpy.data.objects.new('audit-lamp-' + L.name, me); scene.collection.objects.link(ob)
        ob.matrix_world = L.matrix_world.copy(); ob.pass_index = max(nxt, len(names) + 1); hid_ids[ob.pass_index] = 'lamp ' + L.name; nxt -= 1
        lamp_planes.append(ob)
    m = bpy.data.materials.new('mask-id'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    oi = nt.nodes.new('ShaderNodeObjectInfo'); div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.inputs[1].default_value = 255.0
    nt.links.new(oi.outputs['Object Index'], div.inputs[0])
    comb = nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(div.outputs['Value'], comb.inputs['Red'])
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(comb.outputs['Color'], em.inputs['Color'])
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs['Emission'], o_.inputs['Surface'])
    vl = scene.view_layers[0]; vl.material_override = m
    W = scene.world; scene.world = None
    cy = scene.cycles; cy.samples = 1; cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.filter_width = 0.01
    scene.camera.data.dof.use_dof = False
    scene.render.dither_intensity = 0.0      # dither would add +-1 to the ids
    for ob in scene.objects:
        if ob.type == 'LIGHT':
            ob.hide_render = True
    vs = scene.view_settings; vs.view_transform = 'Standard'; vs.exposure = 0.0; vs.use_white_balance = False
    vs.look = 'None'
    scene.display_settings.display_device = 'sRGB'
    # an sRGB view would bend the ids; write linear values straight through
    try:
        vs.view_transform = 'Raw'
    except TypeError:
        pass
    scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_depth = '8'
    mp = out.with_suffix('.mask.png')
    scene.render.filepath = str(mp.resolve())
    bpy.ops.render.render(write_still=True)
    vl.material_override = None
    legend = {str(v): k for k, v in ids.items()}
    for o, v in kit_cam:
        o.visible_camera = v
    for ob in lamp_planes:
        bpy.data.objects.remove(ob, do_unlink=True)
    legend['255'] = 'studio equipment'
    for k, v in hid_ids.items():
        legend[str(k)] = 'hidden: ' + v
    out.with_suffix('.mask.json').write_text(json.dumps(legend, indent=1) + '\n')
    try:
        import numpy as _np
        im = bpy.data.images.load(str(mp.resolve())); px = _np.array(im.pixels[:]).reshape(im.size[1], im.size[0], im.channels)
        ids_ = _np.round(px[..., 0] * 255)
        n_kit = int((ids_ == 255).sum()); bpy.data.images.remove(im)
        per = {v: int((ids_ == k).sum()) for k, v in hid_ids.items()}
        n_hid = sum(per.values()); seen = ', '.join(f'{k} {v}' for k, v in sorted(per.items(), key=lambda kv: -kv[1]) if v)
        print(f'equipment in frame: {n_kit} px; hidden in frame: {n_hid} px' + (f' ({seen})' if seen else ''))
        (out.with_suffix('.equipment.txt')).write_text(f'equipment in frame: {n_kit} px\nhidden in frame: {n_hid} px' + (f' ({seen})' if seen else '') + '\n')
    except Exception as e:
        print('equipment audit failed:', e)
    # the swatch mask, for the retouch: each product pixel carries the id of its paint and copy (the materials a
    # flavour colours carry their swatch, product.build_materials), every other surface 0. Per slot, so a zoned part's
    # plinth is its accent; linked on the object for the pass, so copies sharing a mesh keep their own ids
    def flat(name, v):
        m_ = bpy.data.materials.new(name); m_.use_nodes = True; t_ = m_.node_tree; t_.nodes.clear()
        e_ = t_.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (v / 255.0, 0, 0, 1)
        o2 = t_.nodes.new('ShaderNodeOutputMaterial'); t_.links.new(e_.outputs['Emission'], o2.inputs['Surface'])
        return m_
    zero = flat('swatch-0', 0); sw_ids, sw_mats, sw_leg, saved = {}, {}, {}, []
    inst_of = {o.name: o.get('instance', 0) for o in objs}
    for ob in scene.objects:
        if ob.type != 'MESH':
            continue
        for sl in ob.material_slots:
            src = sl.material
            link = sl.link; sl.link = 'OBJECT'; saved.append((sl, link, sl.material))
            # per copy, paint and part: each face group takes its own hue (a plinth band under other light than its
            # roof), while the retouch sets one lightness for the paint (the faces' shading is the lighting's)
            key = (inst_of[ob.name], src.name, part_of.get(ob.name, '')) if (ob.name in inst_of and src is not None and src.get('swatch')) else None
            if key is None:
                sl.material = zero
                continue
            if key not in sw_ids:
                sw_ids[key] = len(sw_ids) + 1
                sw_mats[key] = flat(f'swatch-{sw_ids[key]}', sw_ids[key])
                sw_leg[str(sw_ids[key])] = {'material': src['swatch_name'], 'instance': key[0], 'hex': src['swatch'],
                                            'flavour': src.name.split('@', 1)[-1], 'part': key[2], 'paint_key': src.name}
            sl.material = sw_mats[key]
    sp = out.with_suffix('.swatch.png')
    scene.render.filepath = str(sp.resolve())
    bpy.ops.render.render(write_still=True)
    for sl, link, m_ in saved:
        sl.material = m_; sl.link = link
    scene.world = W
    out.with_suffix('.swatch.json').write_text(json.dumps(sw_leg, indent=1) + '\n')
    return {'image': str(mp), 'parts': len(ids), 'swatch': str(sp), 'paints': len(sw_leg)}


if __name__ == '__main__':
    main()
