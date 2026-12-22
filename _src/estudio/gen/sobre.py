"""blender -b --python gen/sobre.py -- config tex salida motor W H spp cuadros(coma o a-b) [hilos]"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
A = sys.argv[sys.argv.index('--') + 1:]
cfg = json.load(open(A[0], encoding='utf8')); T = os.path.abspath(A[1]); SAL = os.path.abspath(A[2]); W, H, SPP = map(int, A[4:7])
if '-' in A[7]: a, b = map(int, A[7].split('-')); FR = list(range(a, b + 1))
else: FR = [int(x) for x in A[7].split(',')]
FPS = 24; os.makedirs(SAL, exist_ok=True)
limpia(); motor(A[3], W, H, SPP, int(A[8]) if len(A) > 8 else 7)
papel, champ, sello, oro = (lin(cfg[k]) for k in ('papel', 'champan', 'sello', 'oro')); REL = cfg.get('relieve', 1.0)
UW, UH = 1.6, 2.2
def uvs(V): return [(v[0] / UW + .5, v[1] / UH + .5) for v in V]

# ---------- materiales
def m_papel(nombre, mapa, color, orilla=False):
    color = mez(color, (.42, .30, .13), .20)      # la luz lo aclara: asi el promedio cae en el tono pedido
    n = Nodos(nombre); uv = n.uv(); g = n.tex(T + '/papel.png', n.uv(escala=(UW / 1.365, UH / 1.365, 1)))
    sp = n.n('ShaderNodeSeparateColor'); n.l(n.tex(f'{T}/{mapa}.png', uv, 'EXTEND'), sp.inputs[0]); e, cav, f = sp.outputs
    col = n.mix(n.rampa(g, .2, .9), mez(color, (.45, .30, .12), .07), mez(color, (1, 1, 1), .006))
    col = n.mix(n.rampa(cav, .5, .8), col, mez(color, (.42, .27, .10), .42)); col = n.mix(n.rampa(cav, .5, .12, 0, .55), col, mez(color, (.35, .5, 1) if papel[2] > papel[0] else (1, .95, .9), .13))
    if orilla:
        o = n.uv('ORILLA'); s = n.n('ShaderNodeSeparateXYZ'); n.l(o, s.inputs[0]); d = s.outputs[0]
        filo = n.mat('MULTIPLY', n.rampa(d, .0185, .0197), n.rampa(d, .0247, .0235)); f = n.mat('MAXIMUM', f, filo)
        e = n.mat('MAXIMUM', e, n.mat('MULTIPLY', filo, .45))
    b = n.bump(g, .0011); b = n.bump(e, .031 * REL, b); b = n.bump(f, .0007, b)
    x = n.bsdf(Base_Color=n.mix(f, col, mez(oro, sello, .35)), Metallic=f, Roughness=n.mix(f, (.50,) * 3 + (1,), (.27,) * 3 + (1,)), Normal=b)
    mx = max(color[:3]); n.set(x, 'Specular Tint', n.mix(f, mez([c / mx for c in color[:3]], (1, 1, 1), .22), (1, 1, 1, 1))); n.set(x, 'Specular IOR Level', .20)   # brillo del color del papel: no se ve lechoso
    n.l(x.outputs[0], n.out.inputs[0]); return n.m
def m_forro():
    n = Nodos('forro'); f = n.tex(T + '/forro.png', n.uv(escala=(UW / .95, UH / .95, 1))); g = n.tex(T + '/papel.png', n.uv(escala=(1.2, 1.6, 1)))
    k = n.rampa(f, .25, .5); c = mez(papel, (0, 0, 0), .30)
    x = n.bsdf(Base_Color=n.mix(k, c, oro), Metallic=k, Roughness=n.mix(k, (.5,) * 3 + (1,), (.32,) * 3 + (1,)), Normal=n.bump(f, .0012, n.bump(g, .0008))); n.set(x, 'Specular Tint', n.mix(k, mez([q / max(papel[:3]) for q in papel[:3]], (1, 1, 1), .15), (1, 1, 1, 1))); n.set(x, 'Specular IOR Level', .35)
    n.l(x.outputs[0], n.out.inputs[0]); return n.m
def m_canto(c):
    n = Nodos('canto'); x = n.bsdf(Base_Color=c, Roughness=.8); n.l(x.outputs[0], n.out.inputs[0]); return n.m
def m_tarjeta():
    n = Nodos('tarjeta'); f = n.tex(T + '/tarjeta.png', n.uv(), 'EXTEND'); g = n.tex(T + '/papel.png', n.uv(escala=(1, 1.4, 1))); k = n.rampa(f, .18, .42)
    c = n.mix(n.rampa(g, .2, .9), mez(champ, (0, 0, 0), .05), champ)
    x = n.bsdf(Base_Color=n.mix(k, c, oro), Metallic=n.mat('MULTIPLY', k, .95), Roughness=n.mix(k, (.6,) * 3 + (1,), (.28,) * 3 + (1,)), Normal=n.bump(f, .0035, n.bump(g, .0011)))
    n.l(x.outputs[0], n.out.inputs[0]); return n.m
def m_lacre():
    global sello; sello = mez(sello, tuple(q * q for q in sello[:3]), .42)
    n = Nodos('lacre'); uv = n.uv(); k = n.tex(T + '/letra_mask.png', uv, 'EXTEND'); h = n.tex(T + '/letra.png', uv, 'EXTEND'); u2 = n.uv('CARA')
    s = n.n('ShaderNodeSeparateXYZ'); n.l(u2, s.inputs[0]); aro = s.outputs[0]
    parecido = sum((lin(cfg['sello'])[i] - oro[i]) ** 2 for i in range(3)) ** .5 < .60       # lacre dorado: iniciales con patina oscura para que se lean
    tinta = mez(sello, (.02, .01, .004), .80) if parecido else oro
    gr = n.ruido(uv, 7, 5); fi = n.ruido(uv, 160, 2)
    c = n.mix(n.rampa(gr, .35, .7), mez(sello, (0, 0, 0), .22), mez(sello, (1, .85, .5), .16)); k2 = n.mat('MAXIMUM', k, aro)
    # la hoja de oro queda un poco gastada en los bordes
    k2 = n.mat('MULTIPLY', k2, n.rampa(n.ruido(uv, 55, 4, .7), .30, .42, .45, 1))
    b = n.bump(fi, .0005); b = n.bump(gr, .0022, b); b = n.bump(h, .010, b)
    x = n.bsdf(Base_Color=n.mix(k2, c, tinta), Metallic=n.mix(k2, (.70,) * 3 + (1,), (1, 1, 1, 1)), Roughness=n.mix(k2, (.34,) * 3 + (1,), (.24,) * 3 + (1,)), Normal=b)
    n.set(x, 'Coat Weight', .35); n.set(x, 'Coat Roughness', .22); n.l(x.outputs[0], n.out.inputs[0]); return n.m
Mb, Ms, Mf, Mt, Ml = m_papel('bolsillo', 'bolsillo', papel), m_papel('solapa', 'solapa', papel, True), m_forro(), m_tarjeta(), m_lacre()
Mc = m_canto(mez(papel, (.3, .4, .8), .12)); Mct = m_canto(mez(champ, (1, 1, 1), .2))

# ---------- laminas planas con grosor y canto
def lamina(nombre, P, z, g, mats):
    """P = contorno antihorario; cara superior en z, grosor g"""
    n = len(P); c = np.mean(P, 0); ins = [tuple(np.array(p) + (c - p) / np.linalg.norm(c - p) * .0016) for p in P]
    V = [(x, y, z) for x, y in ins] + [(x, y, z - .0016) for x, y in P] + [(x, y, z - g) for x, y in P]
    F = [tuple(range(n))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [(n + i, 2 * n + i, 2 * n + (i + 1) % n, n + (i + 1) % n) for i in range(n)] + [tuple(range(3 * n - 1, 2 * n - 1, -1))]
    o = malla(nombre, V, F, mats, uvs(V), False)
    for i, p in enumerate(o.data.polygons): p.material_index = 0 if i == 0 else 1
    return o
YB, HX, YH = -1.25, .80, 1.0       # base, media anchura, altura de la bisagra
lamina('fondo', [(-HX, YB), (HX, YB), (HX, YH), (-HX, YH)], -.045, .006, [Mf, Mc])
def redondea(P, i, r, k=10):
    P = [np.array(p, float) for p in P]; a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u = (a - b) / np.linalg.norm(a - b); v = (c - b) / np.linalg.norm(c - b)
    arc = [(1 - t) ** 2 * (b + u * r) + 2 * t * (1 - t) * b + t * t * (b + v * r) for t in np.linspace(0, 1, k)]
    return P[:i] + arc + P[i + 1:]
YV = .13
for s in (-1, 1):
    P = [(s * HX, YB), (s * HX, YH), (0 - s * .02, YV), (0 - s * .02, YB)]
    if s > 0: pass
    else: P = P[::-1]
    P = redondea(P, 2 if s > 0 else 1, .05); lamina('lado%d' % s, P, .0 - .004 * (s > 0), .007, [Mb, Mc])
P = redondea([(-HX + .0, YB), (HX, YB), (0, .09)], 2, .10); lamina('inferior', P, .010, .008, [Mb, Mc])
# tarjeta
TW, TH = 1.16, 1.64; r = .02
P = [(-TW / 2, -TH / 2), (TW / 2, -TH / 2), (TW / 2, TH / 2), (-TW / 2, TH / 2)]
for i in (3, 2, 1, 0): P = redondea(P, i, r, 6)
tar = lamina('tarjeta', P, 0, .012, [Mt, Mct]); l = tar.data.uv_layers[0]
for lo in tar.data.loops: v = tar.data.vertices[lo.vertex_index].co; l.data[lo.index].uv = (v.x / TW + .5, v.y / TH + .5)
# mesa
n = Nodos('mesa'); x = n.bsdf(Base_Color=mez(papel, (0, 0, 0), .72), Roughness=1.0); n.set(x, 'Specular IOR Level', 0); n.l(x.outputs[0], n.out.inputs[0]); malla('mesa', [(-4, -4, -.13), (4, -4, -.13), (4, 4, -.13), (-4, 4, -.13)], [(0, 1, 2, 3)], [n.m])

# ---------- solapa: rejilla que se curva
LS = 1.09; NS, NT = 120, 60; G = .008; RT = .085
al = math.atan2(HX, LS)
def ancho(s):
    y = LS * (1 - s)                      # distancia a la punta teorica
    w = y * math.tan(al); yc = RT / math.sin(al); yt = yc - RT * math.sin(al)
    if y < yt: w = math.sqrt(max(RT ** 2 - (yc - y) ** 2, 0)) if y > yc - RT else 0
    return w
smax = 1 - (RT / math.sin(al) - RT) / LS
S = [smax * (1 - (1 - i / NS) ** 1.35) for i in range(NS + 1)]; TT = [math.sin(math.pi / 2 * (2 * j / NT - 1)) for j in range(NT + 1)]
Xs = np.array([[t * max(ancho(s), 1e-4) for t in TT] for s in S]); Ss = np.array(S)
rest = [(Xs[i, j], YH - LS * S[i], 0) for i in range(NS + 1) for j in range(NT + 1)]
nv = len(rest); idx = lambda i, j: i * (NT + 1) + j; F = []; mi = []
for i in range(NS):
    for j in range(NT):
        F.append((idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1))); mi.append(0)
        F.append(tuple(nv + q for q in (idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)))); mi.append(1)
bd = [idx(i, 0) for i in range(NS + 1)] + [idx(NS, j) for j in range(1, NT + 1)] + [idx(i, NT) for i in range(NS - 1, -1, -1)]
B0 = 2 * nv
for q in range(len(bd) - 1): F.append((bd[q], bd[q + 1], nv + bd[q + 1], nv + bd[q])[::-1]); mi.append(2)
V0 = rest + rest; sol = malla('solapa', V0, F, [Ms, Mf, Mc], uvs(V0)); sol.data.polygons.foreach_set('material_index', mi)
dor = [((max(ancho(S[i]), 0) - abs(Xs[i, j])) * math.cos(al), 0) for i in range(NS + 1) for j in range(NT + 1)]; pon_uv(sol.data, dor + dor, 'ORILLA')
sol.data.set_sharp_from_angle(angle=math.radians(40))
def curva(t):
    """angulo de cada franja a lo largo de la solapa: apertura con la punta despegandose primero y luego quedandose atras"""
    ab = ANG(t); cu = CUR(t); return ab + cu * (Ss - .45)
def pose(t):
    th = curva(t); ds = np.diff(Ss, prepend=0) * LS; thm = np.concatenate([[th[0]], (th[1:] + th[:-1]) / 2])
    y = YH - np.cumsum(ds * np.cos(thm)); z = np.cumsum(ds * np.sin(thm)); cl = 1 - ss(0, .25, ANG(t))
    # cerrada descansa sobre el bolsillo, con ligera panza
    z = z + .021 - .066 * ss(.5, 2.6, ANG(t)) + cl * (.012 * np.sin(np.pi * Ss) + .002)
    ny, nz = np.sin(th), np.cos(th)
    ab = .035 * (1 - cl) * np.sin(np.pi * Ss)[:, None] * (1 - (Xs / HX) ** 2 * 2)       # abarquillado transversal
    Y = y[:, None] + ny[:, None] * ab; Z = z[:, None] + nz[:, None] * ab
    up = np.stack([Xs, Y, Z], -1); dn = np.stack([Xs, Y - ny[:, None] * G, Z - nz[:, None] * G], -1)
    return up, dn, th
def cl(x): return min(max(x, 0), 1)
def suave(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
T_CEDE, T_ABRE, D_ABRE = .55, .90, 2.15
def ANG(t):
    a = .055 * suave((t - T_CEDE) / .45); x = cl((t - T_ABRE) / D_ABRE); e = x ** 1.75 / (x ** 1.75 + (1 - x) ** 1.9) if 0 < x < 1 else x
    return a + (math.radians(181) - .055) * e
def CUR(t):
    p = .16 * suave((t - T_CEDE) / .35) * (1 - suave((t - T_ABRE) / .7)); x = cl((t - T_ABRE) / (D_ABRE + .35)); return p - .75 * math.sin(math.pi * x) ** 1.5
# ---------- sello
RS = .205; NA, NR = 540, 230
rng = np.random.default_rng(cfg['semilla'] + 3); an = np.linspace(0, 2 * np.pi, NA, endpoint=False)
def arm(ks, am): return sum(am * rng.normal() / k ** .8 * np.cos(k * an + rng.uniform(0, 6.28)) for k in ks)
ext = 1 + arm(range(2, 8), .045); dz = arm(range(2, 7), .10); R_IN = .735
rr = np.linspace(0, 1, NR) ** .85
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
R = rr[:, None] * np.ones(NA); inn = R_IN + .012 * np.cos(3 * an + 1)
radio = np.where(R < .74, R, .74 + (R - .74) * (ext - .74) / .26)
q = np.clip((R - .72) / .28, 0, 1); labio = np.clip(1 - np.abs(2 * q - 1) ** 2.4, 0, 1) ** .55
Zs = .016 + sm(.70, .77, R) * .0 + labio * .036 * (1 + dz) * 1.0
Zs = np.where(R > .86, labio * .052 * (1 + dz), .016 + labio * (.036 * (1 + dz)))
Zs += .0045 * np.exp(-((R - .655) / .013) ** 2) + .0022 * np.exp(-((R - .615) / .007) ** 2)
Zs = np.where(R > .995, -.003, Zs)
X2, Y2 = radio * RS * np.cos(an), radio * RS * np.sin(an)
im = bpy.data.images.load(T + '/letra.png'); im.colorspace_settings.name = 'Non-Color'; w = im.size[0]; px = np.empty(w * w * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(w, w, 4)[..., 0]
UL = np.clip((R * np.cos(an) / 1.24 + .5) * (w - 1), 0, w - 1).astype(int); VL = np.clip((R * np.sin(an) / 1.24 + .5) * (w - 1), 0, w - 1).astype(int)
dent = R < .6; Zs += np.where(dent, px[VL, UL] * .0055, 0)
V = np.stack([X2, Y2, Zs], -1).reshape(-1, 3); F = [(i * NA + j, (i + 1) * NA + j, (i + 1) * NA + (j + 1) % NA, i * NA + (j + 1) % NA) for i in range(NR - 1) for j in range(NA)]
seal = malla('sello', V, F, [Ml], [(R.ravel()[i] * math.cos(an[i % NA]) / 1.24 + .5, R.ravel()[i] * math.sin(an[i % NA]) / 1.24 + .5) for i in range(NR * NA)])
seal.visible_diffuse = False; seal.visible_glossy = False      # sin rebote rosa neon sobre el papel
aro = np.exp(-((R - .655) / .012) ** 2).ravel(); pon_uv(seal.data, np.c_[aro, aro * 0], 'CARA')
SC = (YH - .985 * 1.0 + .0) ; s_sello = 1 - .055
def pos_sello(t):
    up, dn, th = pose(t); i = int(np.searchsorted(Ss, min(s_sello, Ss[-1] - .03))); c = up[i, NT // 2]; a = th[i]
    # eje y local = hacia la bisagra
    ey = np.array([0, math.cos(a), -math.sin(a)]); ez = np.array([0, math.sin(a), math.cos(a)]); ex = np.cross(ey, ez)
    tiemble = .03 * math.sin(max(t - T_CEDE, 0) * 46) * math.exp(-max(t - T_CEDE, 0) * 9) if t > T_CEDE else 0
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = ex, ey, ez; M[:3, 3] = c + ez * .0005 - ez * .002
    return Matrix(M.tolist()) @ Matrix.Rotation(math.radians(-4) + tiemble, 4, 'Z')
# ---------- luces y camara
luz('clave', (-2.6, 2.2, 1.9), (0, .1, 0), .5, 300, (1, .95, .88)); luz('relleno', (2.6, -.6, 3.2), (0, 0, 0), 2.6, 34, (.72, .82, 1)); luz('contra', (1.4, 2.9, 1.3), (0, .5, 0), 1.2, 42, (1, .86, .74))
mundo((.10, .10, .14, 1), (1, .92, .84, 1), .62, 2.6)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc = bpy.context.scene; sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; D0 = 5.2; cam.data.lens = 24 * D0 / 1.92
def CAM(t):
    a = suave((t - .75) / 1.9); b = suave((t - 2.9) / 2.5); d = D0 * (1 + .30 * a - .50 * b); return 0, .0 + .16 * a + .34 * b, d
def CARTA(t): return suave((t - 2.15) / 2.1)
for f in FR:
    if os.path.exists(f'{SAL}/{f:04d}.exr'): continue      # reanudable
    t = f / FPS; up, dn, _ = pose(t); co = np.concatenate([up.reshape(-1, 3), dn.reshape(-1, 3)]).astype(np.float32); sol.data.vertices.foreach_set('co', co.ravel()); sol.data.update()
    seal.matrix_world = pos_sello(t); k = CARTA(t); tar.location = (0, .02 + .60 * k, -.022 + .012 * k); tar.rotation_euler = (0, 0, math.radians(.5 * math.sin(k * 3.1)))
    x, y, d = CAM(t); cam.location = (x, y, d); cam.rotation_euler = (0, 0, 0)
    sc.render.filepath = f'{SAL}/_tmp.exr'; t0 = time.time(); bpy.ops.render.render(write_still=True); os.replace(f'{SAL}/_tmp.exr', f'{SAL}/{f:04d}.exr'); print(f'CUADRO {f} {time.time() - t0:.1f}s', flush=True)
