"""Join a final rendered in passes of samples and denoise it once (the 2-hour task limit; the coordinator, 14 Dec:
no seams, one denoise). Each pass is a multilayer EXR written by rooms3_ext.split_passes, with the raw beauty and the
denoising albedo and normal, rendered with its own seed and the same sample count. The passes are averaged (equal
weights: equal samples), then OpenImageDenoise runs on the average with the averaged albedo and normal, in the
compositor. Out: a scene-linear EXR like the engine's, for tone_exr.py.

    python3.11 merge_denoise.py OUT.exr PASS1.ml.exr PASS2.ml.exr [...]   (--raw also writes OUT.raw.exr, undenoised)

A pass given as a plain EXR (the engine's own file, no '.ml.' in its name) adds its beauty only; the albedo and normal
are then averaged over the multilayer passes alone (15 Dec: a mask render had overwritten pass 1's multilayer).
"""
import os, sys
import bpy


def exr_size(path):
    """An EXR's data window, from its header (attribute name, type, size, value; box2i is four ints)."""
    import struct
    b = open(path, 'rb').read(1 << 16)
    i = b.index(b'dataWindow\0box2i\0') + len(b'dataWindow\0box2i\0') + 4
    x0, y0, x1, y1 = struct.unpack('<4i', b[i:i + 16])
    return x1 - x0 + 1, y1 - y0 + 1


def main(argv):
    raw = '--raw' in argv; argv = [a for a in argv if a != '--raw']
    out, ins = argv[0], argv[1:]
    sc = bpy.context.scene
    imgs = [bpy.data.images.load(p) for p in ins]
    w, h = exr_size(next(p for p in ins if '.ml.' in p))                   # a multilayer image reports 0 x 0 to the API: read its header
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.device = 'CPU'
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.0
    nt = bpy.data.node_groups.new('merge', 'CompositorNodeTree'); sc.compositing_node_group = nt
    nodes = []
    for im in imgs:
        n = nt.nodes.new('CompositorNodeImage'); n.image = im; nodes.append(n)
    print('PASSES', [s.name for s in nodes[0].outputs])

    def avg(sock, ns):
        acc = ns[0].outputs[sock]
        for k, n in enumerate(ns[1:], start=2):
            m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MIX'
            m.inputs['Factor'].default_value = 1.0 / k                  # running mean: acc + (x - acc) / k
            nt.links.new(acc, m.inputs['A']); nt.links.new(n.outputs[sock], m.inputs['B']); acc = m.outputs['Result']
        return acc
    sockets = [(n, 'Image' if 'Image' in n.outputs else 'Combined') for n in nodes]
    acc = sockets[0][0].outputs[sockets[0][1]]
    for k, (n, so) in enumerate(sockets[1:], start=2):
        m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MIX'
        m.inputs['Factor'].default_value = 1.0 / k
        nt.links.new(acc, m.inputs['A']); nt.links.new(n.outputs[so], m.inputs['B']); acc = m.outputs['Result']
    beauty = acc
    ml = [n for n, p in zip(nodes, ins) if '.ml.' in p]
    print('BEAUTY', ins, 'ALBEDO/NORMAL', [p for p in ins if '.ml.' in p])
    alb, nrm = avg('Denoising Albedo', ml), avg('Denoising Normal', ml)
    dn = nt.nodes.new('CompositorNodeDenoise')
    for k, v in (('prefilter', 'ACCURATE'), ('quality', 'HIGH')):
        if hasattr(dn, k):
            setattr(dn, k, v)
    # (round 7, N: the denoise erased the soft goods' fine texture) Blender 5 takes these as the node's inputs, not its
    # properties, so the old setattr never set them: 'Accurate' was the default anyway, 'High' quality was not
    for k, v in (('Prefilter', 'Accurate'), ('Quality', 'High')):
        if k in dn.inputs:
            dn.inputs[k].default_value = v
    print('DENOISE', {k: dn.inputs[k].default_value for k in ('Prefilter', 'Quality', 'HDR') if k in dn.inputs})
    if 'HDR' in dn.inputs:
        dn.inputs['HDR'].default_value = True
    elif hasattr(dn, 'use_hdr'):
        dn.use_hdr = True
    nt.links.new(beauty, dn.inputs['Image'])
    if os.environ.get('DENOISE_GUIDES', 'albedo,normal') != 'none':
        nt.links.new(alb, dn.inputs['Albedo'])
    if 'normal' in os.environ.get('DENOISE_GUIDES', 'albedo,normal'):
        nt.links.new(nrm, dn.inputs['Normal'])
    print('DENOISE guides', os.environ.get('DENOISE_GUIDES', 'albedo,normal'))
    go = nt.nodes.new('NodeGroupOutput')
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    extra = [(out[:-4] + '.albedo.exr', alb)] if os.environ.get('WRITE_ALBEDO') else []   # (16 Dec) the averaged albedo, for texture checks
    for path, src in ([(out[:-4] + '.raw.exr', beauty)] if raw else []) + extra + [(out, dn.outputs['Image'])]:
        nt.links.new(src, go.inputs[0])
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print('MERGED', path, 'from', len(ins), 'passes')


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
