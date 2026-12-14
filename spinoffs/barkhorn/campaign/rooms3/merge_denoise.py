"""Join a final rendered in passes of samples and denoise it once (the 2-hour task limit; the coordinator, 14 Dec:
no seams, one denoise). Each pass is a multilayer EXR written by rooms3_ext.split_passes, with the raw beauty and the
denoising albedo and normal, rendered with its own seed and the same sample count. The passes are averaged (equal
weights: equal samples), then OpenImageDenoise runs on the average with the averaged albedo and normal, in the
compositor. Out: a scene-linear EXR like the engine's, for tone_exr.py.

    python3.11 merge_denoise.py OUT.exr PASS1.ml.exr PASS2.ml.exr [...]   (--raw also writes OUT.raw.exr, undenoised)
"""
import sys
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
    w, h = exr_size(ins[0])                   # a multilayer image reports 0 x 0 to the API: read its header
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

    def avg(sock):
        acc = nodes[0].outputs[sock]
        for k, n in enumerate(nodes[1:], start=2):
            m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MIX'
            m.inputs['Factor'].default_value = 1.0 / k                  # running mean: acc + (x - acc) / k
            nt.links.new(acc, m.inputs['A']); nt.links.new(n.outputs[sock], m.inputs['B']); acc = m.outputs['Result']
        return acc
    beauty = avg('Image' if 'Image' in nodes[0].outputs else 'Combined')
    alb, nrm = avg('Denoising Albedo'), avg('Denoising Normal')
    dn = nt.nodes.new('CompositorNodeDenoise')
    for k, v in (('prefilter', 'ACCURATE'), ('quality', 'HIGH')):
        if hasattr(dn, k):
            setattr(dn, k, v)
    if 'HDR' in dn.inputs:
        dn.inputs['HDR'].default_value = True
    elif hasattr(dn, 'use_hdr'):
        dn.use_hdr = True
    nt.links.new(beauty, dn.inputs['Image']); nt.links.new(alb, dn.inputs['Albedo']); nt.links.new(nrm, dn.inputs['Normal'])
    go = nt.nodes.new('NodeGroupOutput')
    nt.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    for path, src in ([(out[:-4] + '.raw.exr', beauty)] if raw else []) + [(out, dn.outputs['Image'])]:
        nt.links.new(src, go.inputs[0])
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print('MERGED', path, 'from', len(ins), 'passes')


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
