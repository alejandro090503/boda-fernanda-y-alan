"""render.py <slug> gen/flor.py -- config.json salida_dir W H spp   -> salida_dir/0000.exr con alfa"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
A = sys.argv[sys.argv.index('--') + 1:]; cfg = json.load(open(A[0], encoding='utf8')); SAL = os.path.abspath(A[1]); W, H, SPP = map(int, A[2:5]); os.makedirs(SAL, exist_ok=True)
limpia(); motor('cycles', W, H, SPP, 7, True); c = bpy.context.scene.cycles; c.max_bounces = 6; c.diffuse_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 6
rng = np.random.default_rng(cfg['semilla'] + 60); papel, champ, sello, oro = (lin(cfg[k]) for k in ('papel', 'champan', 'sello', 'oro'))
def S(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def m_petalo(nombre, borde, medio, fondo, trans=.32):
    n = Nodos(nombre); u = n.n('ShaderNodeUVMap', uv_map='UV'); s = n.n('ShaderNodeSeparateXYZ'); n.l(u.outputs[0], s.inputs[0]); U = s.outputs[1]
    m = n.n('ShaderNodeMapping'); n.l(u.outputs[0], m.inputs[0]); m.inputs[3].default_value = (34, 1.2, 1); vena = n.ruido(m.outputs[0], 1.0, 4, .6)
    ob = n.n('ShaderNodeTexCoord'); man = n.ruido(ob.outputs['Object'], 2.2, 3)
    U2 = n.mat('ADD', U, n.mat('MULTIPLY', n.mat('SUBTRACT', vena, .5), .13)); U2 = n.mat('ADD', U2, n.mat('MULTIPLY', n.mat('SUBTRACT', man, .5), .30))
    col = n.mix(n.rampa(U2, .12, .66), fondo, medio); col = n.mix(n.rampa(U2, .45, .95), col, borde); col = n.mix(n.rampa(vena, .42, .75, 0, .16), col, medio)
    b = n.bump(vena, .0028); x = n.bsdf(Base_Color=col, Roughness=.56, Normal=b); n.set(x, 'Specular IOR Level', .28); n.set(x, 'Specular Tint', mez(medio, (1, 1, 1), .4))
    t = n.n('ShaderNodeBsdfTranslucent'); n.set(t, 0, col); n.l(b, t.inputs['Normal']); mx = n.n('ShaderNodeMixShader'); mx.inputs[0].default_value = trans; n.l(x.outputs[0], mx.inputs[1]); n.l(t.outputs[0], mx.inputs[2]); n.l(mx.outputs[0], n.out.inputs[0]); return n.m
def m_hoja(nombre, c1, c2, rug=.48):
    n = Nodos(nombre); u = n.n('ShaderNodeUVMap', uv_map='UV'); s = n.n('ShaderNodeSeparateXYZ'); n.l(u.outputs[0], s.inputs[0]); X, U = s.outputs[0], s.outputs[1]
    ax = n.mat('ABSOLUTE', n.mat('SUBTRACT', X, .5)); f = n.mat('FRACT', n.mat('SUBTRACT', n.mat('MULTIPLY', U, 9), n.mat('MULTIPLY', ax, 7)))
    v = n.mat('SUBTRACT', 1.0, n.rampa(n.mat('ABSOLUTE', n.mat('SUBTRACT', f, .5)), .0, .16)); cen = n.mat('SUBTRACT', 1.0, n.rampa(ax, .0, .028)); ven = n.mat('MAXIMUM', n.mat('MULTIPLY', v, .45), cen)
    ob = n.n('ShaderNodeTexCoord'); r = n.ruido(ob.outputs['Object'], 3.5, 5); fi = n.ruido(ob.outputs['Object'], 42, 3)
    col = n.mix(n.rampa(r, .3, .7), c1, c2); col = n.mix(n.mat('MULTIPLY', ven, .42), col, mez(c2, (.75, .85, .8), .35)); b = n.bump(ven, -.012, n.bump(fi, .006))
    x = n.bsdf(Base_Color=col, Roughness=rug, Normal=b); n.set(x, 'Specular IOR Level', .4); t = n.n('ShaderNodeBsdfTranslucent'); n.set(t, 0, col); mx = n.n('ShaderNodeMixShader'); mx.inputs[0].default_value = .18; n.l(x.outputs[0], mx.inputs[1]); n.l(t.outputs[0], mx.inputs[2]); n.l(mx.outputs[0], n.out.inputs[0]); return n.m
calido = mez(champ, sello, .28)
Mch = m_petalo('champan', mez(champ, (1, 1, 1), .35), mez(champ, calido, .62), mez(calido, (.80, .30, .14), .50), .48); mp = max(papel[:3]); vivo = tuple(min(q / mp * max(mp, .26) + .012, 1) for q in papel[:3]) + (1,)      # el tono del papel, aclarado sin cambiar de color
Maz = m_petalo('azul', mez(vivo, tuple(.35 + .6 * q / max(vivo[:3]) for q in vivo[:3]), .15), vivo, mez(papel, (0, 0, 0), .35), .22)
verde = (.030, .062, .050, 1); Mho = m_hoja('hoja', mez(verde, papel, .30), mez(verde, (.10, .17, .15), .5)); Meu = m_hoja('eucalipto', (.12, .19, .20, 1), (.23, .31, .32, 1), .62)
n = Nodos('oro'); x = n.bsdf(Base_Color=oro, Metallic=1.0, Roughness=.3); n.l(x.outputs[0], n.out.inputs[0]); Mor = n.m
n = Nodos('tallo'); x = n.bsdf(Base_Color=mez(verde, (.2, .16, .10), .4), Roughness=.6); n.l(x.outputs[0], n.out.inputs[0]); Mta = n.m
def rejilla(P, NU, NV, m, nombre, M):
    uv = [(j / NV, i / NU) for i in range(NU + 1) for j in range(NV + 1)]; F = [(i * (NV + 1) + j, i * (NV + 1) + j + 1, (i + 1) * (NV + 1) + j + 1, (i + 1) * (NV + 1) + j) for i in range(NU) for j in range(NV)]
    o = malla(nombre, P.reshape(-1, 3), F, [m], uv); o.matrix_world = M; return o
def ondas(v, k): return sum(rng.normal() / (i + 1) ** .7 * np.sin((i + 1) * 2.1 * v + rng.uniform(0, 6.28)) for i in range(k))
def petalo(M, mat, fi, L, An, a0, a1, a2, cup, r0, z0, riz, NU=34, NV=40):
    """fi azimut; L largo; An semiancho; a0->a1->a2 inclinacion (0 = horizontal hacia afuera, 90 = vertical) base, cuerpo y borde; cup = radio de la copa"""
    u = np.linspace(0, 1, NU + 1)[:, None]; v = np.linspace(-1, 1, NV + 1)[None]; dv = 1 + .022 * ondas(v, 3) - .10 * np.abs(v) ** 4 - .05 * np.exp(-(v / .16) ** 2); s = u * dv
    th = np.radians(a0 + (a1 - a0) * S(0, .45, s) + (a2 - a1) * S(.62, 1.0, s) ** 1.3); ds = np.diff(s, axis=0, prepend=0) * L
    r = r0 + np.cumsum(ds * np.cos(th), 0); z = z0 + np.cumsum(ds * np.sin(th), 0); w = An * np.clip(s, 0, 1) ** .50 * np.sqrt(np.clip(1 - .80 * np.clip(s, 0, 1) ** 7, 0, 1)) + .02
    q = v * w; R = cup * (1 + .7 * S(.55, 1, s)); lat = R * np.sin(q / R); hun = R * (1 - np.cos(q / R)); nr, nz = -np.sin(th), np.cos(th)
    ru = riz * S(.35, 1, s) * (ondas(v * 1.0 + .25 * u, 5) * .5) * (.55 + .45 * np.abs(v)) ; en = .03 * L * S(.72, 1, np.abs(v)) ** 2 * S(.25, .8, s)      # borde lateral que se enrolla hacia afuera
    h = hun * .95 + ru - en; r, z = r + nr * h, z + nz * h; c, d = np.cos(fi), np.sin(fi)
    return rejilla(np.stack([r * c - lat * d, r * d + lat * c, z], -1), NU, NV, mat, 'petalo', M)
def rosa(M, mat, n=46, abre=1.0):
    ga = math.radians(137.5); f0 = rng.uniform(0, 6.28)
    for i in range(n):
        t = i / (n - 1); j = lambda a: rng.normal(0, a); T = t ** .85
        if i < 6:        # capullo cerrado: laminas verticales que se envuelven una a otra
            q = i / 5; petalo(M, mat, f0 + i * 2.2, .50 + .05 * q, .13 + .10 * q, 88, 92, 80 - 14 * q, .045 + .075 * q, .028 + .055 * q, .20 - .02 * q, .006); continue
        L = .54 + .58 * T; An = .24 + .38 * T + j(.02); a1 = 90 - 56 * T ** 1.35 * abre + j(3); a0 = 80 - 76 * T; a2 = a1 - (14 + 54 * T ** 1.1) * abre + j(6)
        petalo(M, mat, f0 + i * ga + j(.08), L, An, a0, a1, a2, .10 + .60 * T, .075 + .075 * T, .13 - .19 * T, .010 + .036 * T)
def hoja(M, mat, L, An, dobla=.25, cae=.6, sierra=.05, NU=44, NV=18):
    u = np.linspace(0, 1, NU + 1)[:, None]; v = np.linspace(-1, 1, NV + 1)[None]; w = An * np.sin(np.pi * u ** .80) ** .9 * (1 + sierra * np.abs((u * 15) % 1 - .3) * (np.abs(v) > .9)) + .003
    th = -cae * u ** 1.4; x = np.cumsum(np.cos(th) * L / NU, 0); z = np.cumsum(np.sin(th) * L / NU, 0); y = v * w * np.cos(dobla)
    h = np.abs(v) * w * np.sin(dobla) + .05 * An * np.sin(u * 13 + 2 * v) * np.abs(v) + .05 * An * np.sin(u * 28) * v ** 2
    return rejilla(np.stack([x * np.ones_like(v), y, z + h], -1), NU, NV, mat, 'hoja', M)
def tubo(P, g):
    cu = bpy.data.curves.new('tallo', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = g; cu.bevel_resolution = 3; sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1)
    for p, q in zip(sp.points, P): p.co = (*q, 1); p.radius = 1
    o = bpy.data.objects.new('tallo', cu); cu.materials.append(Mta); bpy.context.scene.collection.objects.link(o)
def T(x, y, z, rx=0, ry=0, rz=0, s=1): return Matrix.Translation((x, y, z)) @ (Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X')) @ Matrix.Scale(s, 4)
# ---------- composicion (camara mira hacia -z)
rosa(T(-.06, -.02, .12, -20, 9, 0, 1.0), Mch, 60); rosa(T(-.93, .74, -.32, -34, -30, 40, .62), Maz, 44, .95); rosa(T(.98, -.70, -.34, 26, 32, 10, .60), Maz, 44, .9); rosa(T(.86, .80, -.42, -34, 34, 0, .40), Mch, 26, .72)
for x, y, a, L in ((-.55, -.62, 222, .98), (-.80, -.22, 188, .92), (-.16, -.66, 258, .82), (.36, .74, 76, .90), (-.30, .92, 104, .78), (1.02, .16, 12, .82), (-1.02, .88, 138, .66), (1.02, -.92, -40, .66), (.42, -.72, -84, .80), (-1.08, .46, 172, .66)):
    hoja(T(x, y, -.42 + rng.uniform(-.06, .06), rng.normal(0, 14), rng.uniform(-14, 4), a), Mho, L, L * .30, rng.uniform(.18, .4), rng.uniform(.25, .7))
def rama_e(x, y, a, L, n=9, giro=.5):
    a = math.radians(a); t = np.linspace(0, 1, 40); P = np.c_[x + L * t * np.cos(a + giro * t), y + L * t * np.sin(a + giro * t), -.55 + .22 * np.sin(t * 2.4)]; tubo(P, .011)
    for i in range(n):
        k = int(9 + 30 * i / (n - 1)); d = P[k] - P[k - 1]; g = math.degrees(math.atan2(d[1], d[0])); l = (.27 - .13 * i / n) * L / 1.0
        for ld in ((-1, 1) if i < n - 1 else (0,)): hoja(T(*P[k], rng.normal(0, 22), rng.uniform(-28, 0), g + ld * rng.uniform(48, 72)), Meu, l, l * .36, .15, .3, 0, 22, 10)
rama_e(-.50, 1.0, 98, .82, 8, .45); rama_e(-1.0, -.42, 214, .78, 8, -.45); rama_e(.10, -.86, -96, .80, 8, .5); rama_e(1.05, .36, 24, .74, 8, .45)
def bayas(x, y, a, L):
    a = math.radians(a)
    for i in range(7):
        b = a + rng.normal(0, .30); l = L * rng.uniform(.6, 1); q = np.array([x + l * math.cos(b), y + l * math.sin(b), -.30 + rng.uniform(-.05, .1)]); t = np.linspace(0, 1, 14)[:, None]; tubo(np.array([x, y, -.45]) * (1 - t) + q * t + np.sin(t * 3.14) * np.array([0, 0, .06]), .0055)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=rng.uniform(.026, .042), location=q); o = bpy.context.object; o.data.materials.append(Mor); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
bayas(.72, .60, 46, .78); bayas(-.78, -.62, 214, .72); bayas(-1.0, .30, 160, .62)
luz('clave', (-3.0, 3.2, 4.2), (0, 0, 0), 1.7, 470, (1, .95, .88)); luz('contra', (3.2, 2.0, -1.2), (0, 0, 0), 2.0, 110, (1, .88, .78)); luz('relleno', (3.0, -3.0, 3.5), (0, 0, 0), 3.5, 60, (.78, .86, 1)); mundo((.20, .22, .30, 1), (1, .95, .90, 1), .55, 1.4)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc = bpy.context.scene; sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, -.25, 9); cam.rotation_euler = (math.radians(1.6), 0, 0); cam.data.lens = 85; cam.data.sensor_width = 36
bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wc
L = [wc(sc, cam, o.matrix_world @ Vector(v)) for o in sc.objects if o.type in ('MESH', 'CURVE') for v in o.bound_box]; x0, x1, y0, y1 = min(p.x for p in L), max(p.x for p in L), min(p.y for p in L), max(p.y for p in L)
e = max(x1 - x0, y1 - y0) * 1.03; cam.data.lens /= e; cam.data.shift_x = ((x0 + x1) / 2 - .5) / e; cam.data.shift_y = ((y0 + y1) / 2 - .5) / e
sc.render.filepath = SAL + '/0000.exr'; t0 = time.time(); bpy.ops.render.render(write_still=True); print(f'CUADRO flor {time.time() - t0:.1f}s', flush=True)
