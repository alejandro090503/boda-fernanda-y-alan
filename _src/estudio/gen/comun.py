import bpy, bmesh, math, time, os
import numpy as np
from mathutils import Matrix, Vector
def lin(h):
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def mez(a, b, t): return tuple(a[i] * (1 - t) + b[i] * t for i in range(3)) + (1,)
def ss(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
class Nodos:
    def __init__(s, nombre):
        s.m = bpy.data.materials.new(nombre); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear()
        s.out = s.n('ShaderNodeOutputMaterial')
    def n(s, tipo, **k):
        x = s.t.nodes.new(tipo)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, nodo, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.l(v, nodo.inputs[i])
        else: nodo.inputs[i].default_value = v
    def mat(s, op, a, b=0.0, c=None, clamp=False):
        x = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); s.set(x, 0, a); s.set(x, 1, b)
        if c is not None: s.set(x, 2, c)
        return x.outputs[0]
    def rampa(s, v, a, b, c=0.0, d=1.0):
        x = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        for i, q in enumerate((v, a, b, c, d)): s.set(x, i, q)
        return x.outputs[0]
    def mix(s, f, a, b, modo='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=modo); s.set(x, 0, f); s.set(x, 6, a); s.set(x, 7, b); return x.outputs[2]
    def uv(s, mapa='UV', escala=(1, 1, 1)):
        u = s.n('ShaderNodeUVMap', uv_map=mapa); m = s.n('ShaderNodeMapping'); s.l(u.outputs[0], m.inputs[0]); m.inputs[3].default_value = escala; return m.outputs[0]
    def tex(s, ruta, vec, ext='REPEAT'):
        x = s.n('ShaderNodeTexImage', extension=ext); im = bpy.data.images.load(ruta, check_existing=True); im.colorspace_settings.name = 'Non-Color'; x.image = im; s.l(vec, x.inputs[0]); return x.outputs[0]
    def ruido(s, vec, esc, det=4, rug=.55):
        x = s.n('ShaderNodeTexNoise'); s.l(vec, x.inputs['Vector']); x.inputs['Scale'].default_value = esc; x.inputs['Detail'].default_value = det; x.inputs['Roughness'].default_value = rug; return x.outputs[0]
    def bump(s, h, dist, prev=None, fuerza=1.0):
        x = s.n('ShaderNodeBump'); s.set(x, 'Height', h); s.set(x, 'Distance', dist); s.set(x, 'Strength', fuerza)
        if prev is not None: s.l(prev, x.inputs['Normal'])
        return x.outputs[0]
    def bsdf(s, **k):
        x = s.n('ShaderNodeBsdfPrincipled')
        for a, b in k.items(): s.set(x, a.replace('_', ' '), b)
        return x
def malla(nombre, V, F, mats=(), uv=None, suave=True):
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in V], [], F); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    for m in mats: me.materials.append(m)
    if uv is not None: pon_uv(me, uv)
    if suave: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def pon_uv(me, uv, nombre='UV'):
    idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx)
    l = me.uv_layers.new(name=nombre); l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
def luz(nombre, pos, mira, tam, pot, col=(1, 1, 1), tam_y=None):
    d = bpy.data.lights.new(nombre, 'AREA'); d.energy = pot; d.color = col; d.size = tam
    if tam_y: d.shape = 'RECTANGLE'; d.size_y = tam_y
    o = bpy.data.objects.new(nombre, d); o.location = pos; o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def mundo(abajo, arriba, fuerza, reflejo=1.0):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background'] if 'Background' in t.nodes else t.nodes.new('ShaderNodeBackground')
    c = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB')
    t.links.new(c.outputs['Generated'], s.inputs[0]); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.7; mr.inputs[2].default_value = .9; t.links.new(s.outputs[1], mr.inputs[0]); t.links.new(mr.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0])
    r.color_ramp.elements[0].color = abajo; r.color_ramp.elements[1].color = arriba; lp = t.nodes.new('ShaderNodeLightPath'); mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'
    mu.inputs[1].default_value = fuerza * (reflejo - 1); mu.inputs[2].default_value = fuerza; t.links.new(lp.outputs['Is Glossy Ray'], mu.inputs[0]); t.links.new(mu.outputs[0], bg.inputs[1])   # los metales ven un cielo mas claro
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def motor(m, w, h, spp, hilos, transparente=False):
    s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.film_transparent = transparente; s.view_settings.view_transform = 'Standard'; r.threads_mode = "FIXED"; r.threads = hilos
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA' if transparente else 'RGB'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA' if not transparente else 'ZIP'
    if m == 'cycles':
        import addon_utils; addon_utils.enable('cycles')
        r.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
        c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; r.use_persistent_data = True
    else:
        r.engine = 'BLENDER_EEVEE'; e = s.eevee; e.taa_render_samples = spp; e.use_raytracing = True; e.use_shadows = True
