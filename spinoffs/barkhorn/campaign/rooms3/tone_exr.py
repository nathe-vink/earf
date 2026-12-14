"""Tone a linear EXR from render.py (render.format EXR) to PNGs at several exposure offsets, through the shot's own view
transform, look, exposure and white balance, so a choice of exposure needs one render (the coordinator, 14 Dec, K1).

    python3.11 spinoffs/barkhorn/campaign/rooms3/tone_exr.py SHOT.json IN.exr OUT_PREFIX -0.5 -1.0 -1.5
"""
import json, sys
import bpy

shot, exr, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
offsets = [float(a) for a in sys.argv[4:]] or [0.0]
R = json.load(open(shot))['render']
scene = bpy.context.scene
vs = scene.view_settings
vs.view_transform = R.get('view', 'Khronos PBR Neutral')
if R.get('look'):
    vs.look = R['look']
if R.get('white_balance_k'):
    vs.use_white_balance = True; vs.white_balance_temperature = R['white_balance_k']; vs.white_balance_tint = R.get('white_balance_tint', 10.0)
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_depth = '8'
img = bpy.data.images.load(exr)
for off in offsets:
    vs.exposure = R.get('exposure', 0.0) + off
    out = f'{prefix}{off:+.1f}.png'
    img.save_render(out, scene=scene)
    print('TONED', out, 'exposure', vs.exposure)
