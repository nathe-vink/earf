"""The top's meshes for the render (2026-11-24, the even-tier PROPOSALS A and B and today's top, with check 3's fixings and
review 2's shade release): builds each with crystal.py (V3) and writes the parts the render loads into
lamp-site-meshes/out-dome-pendant (today) and out-dome-pendant-top{A,B} (stl), with their sizes; the outer silicone ring
also on its own (gasket-out), since the render shows only that one. Run with the CAD venv:
    .venv-fab/bin/python spinoffs/barkhorn/companions/top_tiers.py
(2026-12-08) HEMI_LOCK_ON=0 HEMI_CORD_ONLY=1 for the cord-only top A (lamp-site-meshes/out-dome-pendant-topA-cord).
lamp_site.py takes A or B with HEMI_TOP; the heat check is hemisphere_thermal.py's last table."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'studio', 'fabkit'))
import crystal as C
from build123d import export_stl, Sphere, Box, Pos

NAMES = ('clamp', 'crown', 'gland', 'collar', 'white-disc', 'grip', 'gaskets', 'hub', 'ring', 'suspension', 'crown-screws', 'cord', 'lock')
for top in (None, 'A', 'B'):
    p = dict(C.V3, top=top) if top else dict(C.V3)
    parts = C.north_parts(p)
    # v9: with HEMI_LOCK_ON=0, top A's meshes go to their own folder (out-dome-pendant-topA-nolock); the others are the same
    if not C.LOCK_ON and top != 'A':
        continue
    # 2026-12-08 (the owner: cord alone): with HEMI_CORD_ONLY=1 too, top A's meshes go to out-dome-pendant-topA-cord (no cables,
    # no cable holes; the render draws the straight cord itself, CORD_STRAIGHT=1), so the -nolock meshes stay as final-black's record
    sfx_ = ('-cord' if C.CORD_ONLY else '-nolock') if (top == 'A' and not C.LOCK_ON) else ''
    d = os.path.join(HERE, 'lamp-site-meshes', (f'out-dome-pendant-top{top}' if top else 'out-dome-pendant') + sfx_, 'stl')
    os.makedirs(d, exist_ok=True)
    for q in parts:
        if q.name in NAMES and q.solid is not None and not (C.CORD_ONLY and q.name == 'cord'):
            bb = q.solid.bounding_box()
            print(top or 'today', q.name, 'z', round(bb.min.Z, 2), 'to', round(bb.max.Z, 2), 'Ø', round(bb.max.X - bb.min.X, 2),
                  'volume', round(q.solid.volume / 1000, 1), 'cm3')
            # v6: the bowed cord under its own name (the shared cord.stl, which other renders load, stays)
            sh_ = q.solid
            if q.name == 'cord':
                # V11-18: the render's cord ends at its jacket's end in the canopy (24 above its underside): its two conductors
                # are left out, so a cord run on past the frame shows no stubs
                zc_ = next(r.solid for r in parts if r.name == 'canopy').bounding_box().min.Z
                sh_ = sh_ & (Pos(0, 0, (zc_ + 24.0 - 500.0) / 2) * Box(400, 400, zc_ + 24.0 + 500.0))
            if C.CORD_ONLY and q.name not in ('hub', 'crown', 'gland'):
                continue                  # the cord-only top: only the parts the cord changed (lamp_site.py falls back to -nolock)
            export_stl(sh_, os.path.join(d, ('cord-v6' if q.name == 'cord' else q.name) + '.stl'), tolerance=0.02, angular_tolerance=0.1)
            if q.name == 'gaskets' and not C.CORD_ONLY:
                R = p['R']
                export_stl(q.solid & (Sphere(R + 3.0) - Sphere(R - 0.5)), os.path.join(d, 'gasket-out.stl'), tolerance=0.02, angular_tolerance=0.1)
    # V12-13: the CAD canopy (its floor holes, grommet and set screws) for CANOPY=1, its underside at z 0, on the lamp's axis
    cps_ = [r.solid for r in parts if r.name in ('canopy', 'canopy-bushing', 'canopy-screws') and r.solid is not None]
    zc_ = next(r.solid for r in parts if r.name == 'canopy').bounding_box().min.Z
    cn_ = cps_[0]
    for x_ in cps_[1:]:
        cn_ = cn_ + x_
    export_stl(Pos(0, 0, -zc_) * cn_, os.path.join(d, 'canopy-cad.stl'), tolerance=0.02, angular_tolerance=0.1)
    print(top or 'today', 'canopy-cad.stl, underside at z 0 (was', round(zc_, 2), ')')
