"""TEST ONLY (the coordinator, 16:12): change the Ice Core's outer ball after the lamps are placed; nothing on disk."""
def shell(bpy, name, p, kit):
    obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and 'ball' in o.name and 'blue' in o.name]
    print('ICETEST', p['mode'], [o.name for o in obs], 'all balls:', [o.name for o in bpy.context.scene.objects if 'ball' in o.name])
    for o in obs:
        if p['mode'] == 'subdiv':
            m = o.modifiers.new('sub', 'SUBSURF'); m.levels = 2; m.render_levels = 2
        elif p['mode'] == 'ior1':
            g = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_GLASS'); g.inputs['IOR'].default_value = 1.0
        elif p['mode'] == 'transparent':
            mat = o.data.materials[0]; nt = mat.node_tree
            g = next(n for n in nt.nodes if n.type == 'BSDF_GLASS')
            tb = nt.nodes.new('ShaderNodeBsdfTransparent')
            if g.inputs['Color'].links:
                nt.links.new(g.inputs['Color'].links[0].from_socket, tb.inputs['Color'])
            for l in list(g.outputs[0].links):
                nt.links.new(tb.outputs[0], l.to_socket)
    return []


def denoise_rgb(bpy, name, p, kit):
    """TEST ONLY: the denoiser without its albedo and normal guides."""
    sc = bpy.context.scene; sc.cycles.denoising_input_passes = 'RGB'
    sc.cycles.denoising_prefilter = 'NONE' if False else sc.cycles.denoising_prefilter
    print('DENOISE_RGB', sc.cycles.denoising_input_passes)
    return []
