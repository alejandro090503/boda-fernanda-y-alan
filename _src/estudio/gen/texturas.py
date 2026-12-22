"""Mapas del sobre: relieve de bolsillo y solapa, laminado (foil), forro, tarjeta y sello."""
import json, sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(__file__))
from botanica import Lienzo, ss
cfg = json.load(open(sys.argv[1], encoding='utf8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
W, HH, P = 1.6, 2.2, 1300
rng = np.random.default_rng(cfg['semilla'])
def g16(n, a): Image.fromarray((np.clip(a, 0, 1) * 65535).astype(np.uint16)).save(f'{out}/{n}.png')
def papel(shape, seed):
    r = np.random.default_rng(seed); f = np.zeros(shape, np.float32)
    for s, k in ((.9, .5), (2.2, .8), (6, .55)):
        x = nd.gaussian_filter(r.standard_normal(shape, dtype=np.float32), s); f += k * x / x.std()
    # fibras cortas
    im = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(im)
    for _ in range(int(shape[0] * shape[1] / 5200)):
        x, y = r.uniform(0, shape[1]), r.uniform(0, shape[0]); a = r.uniform(0, 6.28); l = r.uniform(8, 34); b = r.normal(0, .5)
        q = [(x + l * t * np.cos(a + b * t), y + l * t * np.sin(a + b * t)) for t in np.linspace(0, 1, 7)]
        d.line(q, fill=int(r.uniform(60, 200)), width=1)
    f += 1.6 * nd.gaussian_filter(np.asarray(im, np.float32) / 255, .7)
    f -= f.min(); return f / np.percentile(f, 99.8)
def estrellas(n, seed, evitar):
    """polvo de estrellas en laminado de oro: puntitos y destellos de 4 puntas"""
    r = np.random.default_rng(seed); im = Image.new('L', (int(W * P), int(HH * P)), 0); d = ImageDraw.Draw(im); k = 0
    while k < n:
        x, y = r.uniform(0, im.width - 1), r.uniform(0, im.height - 1)
        if evitar[int(y), int(x)] > .02: continue
        k += 1; q = r.random()
        if q < .82: s = r.uniform(1.3, 3.6); d.ellipse([x - s, y - s, x + s, y + s], fill=255)
        else:
            s = r.uniform(12, 25); c = s * .13
            d.polygon([(x, y - s), (x + c, y - c), (x + s * .72, y), (x + c, y + c), (x, y + s), (x - c, y + c), (x - s * .72, y), (x - c, y - c)], fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255
def relieve(ramas, seed, zona=None):
    L = Lienzo(W, HH, P, seed)
    for r in ramas: L.rama(**r)
    L.rellena(60, zona=zona)
    return L.H
B = [ # bolsillo
 dict(p0=(-.62,-1.05),p1=(-.55,-.72),p2=(-.26,-.64),flor=.16,hojas=6,boton=2,doble=True),
 dict(p0=(.70,-1.02),p1=(.62,-.60),p2=(.33,-.46),flor=.15,hojas=6,boton=2),
 dict(p0=(-.76,-.62),p1=(-.62,-.32),p2=(-.36,-.24),flor=.125,hojas=5,boton=1),
 dict(p0=(.74,-.36),p1=(.70,.02),p2=(.43,.05),flor=.125,hojas=5,boton=2,doble=True),
 dict(p0=(-.74,-.10),p1=(-.60,.12),p2=(-.47,.27),flor=.11,hojas=5,boton=1),
 dict(p0=(.05,-1.08),p1=(-.05,-.98),p2=(.07,-.82),flor=.10,hojas=4,boton=0,tam=.12),
 dict(p0=(.70,.22),p1=(.60,.38),p2=(.62,.55),flor=.10,hojas=4,boton=0),
]
F = [ # solapa
 dict(p0=(-.66,1.04),p1=(-.42,.66),p2=(-.17,.50),flor=.165,hojas=8,boton=2,doble=True),
 dict(p0=(.66,1.04),p1=(.42,.80),p2=(.15,.70),flor=.15,hojas=7,boton=2),
 dict(p0=(.45,.62),p1=(.26,.42),p2=(.10,.32),flor=.105,hojas=5,boton=1,tam=.11),
 dict(p0=(-.12,1.08),p1=(-.05,.95),p2=(-.13,.86),flor=.095,hojas=3,boton=0,tam=.11),
]
yy, xx = np.mgrid[0:int(HH * P), 0:int(W * P)]; Z = (np.abs(xx / P - W / 2) < (HH / 2 - yy / P + .09) / 1.09 * .80 - .055)      # triangulo de la solapa con margen: sin hojas cortadas
# --- yesería de Tonantzintla: los mismos roleos de los fondos, pegados a los bordes
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import yeseria as Y
KR = 2.0; U = Y.Hoja(640, 980, KR); Y.ramo(U, np.random.default_rng(4)); UZ = nd.gaussian_filter(U.Z, 1.6)
def roleos(piezas):
    hh, ww = int(HH * P), int(W * P); H = np.zeros((hh, ww), np.float32)
    for fx, fy, e, x, y in piezas:          # e = px del mapa por unidad del ramo; x,y = separación del borde
        M = np.float32([[e / KR, 0, x if fx > 0 else ww - x - 640 * e], [0, e / KR, y if fy > 0 else hh - y - 980 * e]])
        H = np.maximum(H, cv2.warpAffine(np.ascontiguousarray(UZ[::fy, ::fx]), M, (ww, hh), flags=cv2.INTER_AREA))
    return np.clip(H / np.percentile(H[H > 1], 99.5), 0, 1)
k = cfg.get('escala', 1.9)
hb = roleos([(1, -1, k * 1.08, 0, 0), (-1, -1, k * .74, 0, 0), (-1, -1, k * .60, 0, 1390), (1, -1, k * .44, 0, 1900)])
V = Y.Hoja(860, 980, KR); Y.ramo(V, np.random.default_rng(4), 190); UZ = nd.gaussian_filter(V.Z, 1.6)      # solapa: un solo ramo entero y centrado
hf = roleos([(1, 1, 1.36, W * P / 2 - 360 * 1.36, -20)]) * nd.gaussian_filter(Z.astype(np.float32), 16); UZ = nd.gaussian_filter(U.Z, 1.6)
for n, h, s in (('bolsillo', hb, 3), ('solapa', hf, 4)):
    h = nd.gaussian_filter(h, 1.1); 
    # cavidad: oscurece surcos y contorno, aclara crestas (0.5 = neutro)
    c = nd.gaussian_filter(h, 7) - h
    k = np.stack([np.zeros_like(h), .5 + c * .95, h], -1); cv2.imwrite(f'{out}/{n}.png', (np.clip(k, 0, 1) * 65535).astype(np.uint16))   # R relieve, G cavidad, B oro
g16('papel', papel((2048, 2048), 5))
# --- forro: cielo nocturno en laminado de oro (estrellas, polvo y constelaciones finas)
W0, H0, P0 = W, HH, P; r = np.random.default_rng(cfg['semilla'] + 9); n = 1300; pts = []
while len(pts) < 64:
    q = r.uniform(0, n, 2)
    if all(min(abs(q[0] - p[0]), n - abs(q[0] - p[0])) ** 2 + min(abs(q[1] - p[1]), n - abs(q[1] - p[1])) ** 2 > 105 ** 2 for p in pts): pts.append(q)
im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im)
def cada(f):
    for ox in (-n, 0, n):
        for oy in (-n, 0, n): f(ox, oy)
usado = set()
for i in range(0, 64, 2):
    v = sorted(range(64), key=lambda j: np.hypot(*(pts[i] - pts[j])))[1:3]
    for j in v:
        if (j, i) in usado: continue
        usado.add((i, j)); a, b = pts[i], pts[j]; u = (b - a) / np.hypot(*(b - a)); a, b = a + u * 24, b - u * 24
        cada(lambda ox, oy: d.line([a[0] + ox, a[1] + oy, b[0] + ox, b[1] + oy], fill=170, width=2))
for i, (x, y) in enumerate(pts):
    s = r.choice([5, 7, 13, 19], p=[.35, .3, .22, .13])
    def f(ox, oy):
        X, Y = x + ox, y + oy
        if s < 10: d.ellipse([X - s * .7, Y - s * .7, X + s * .7, Y + s * .7], fill=255)
        else: c = s * .16; d.polygon([(X, Y - s * 1.2), (X + c, Y - c), (X + s * .9, Y), (X + c, Y + c), (X, Y + s * 1.2), (X - c, Y + c), (X - s * .9, Y), (X - c, Y - c)], fill=255)
    cada(f)
for _ in range(420):
    x, y = r.uniform(4, n - 4, 2); s = r.uniform(.8, 2.0); d.ellipse([x - s, y - s, x + s, y + s], fill=int(r.uniform(120, 255)))
fr = np.zeros((n, n), np.float32); e = .62
for fx, fy, x, y in ((1, 1, 0, 0), (-1, -1, n - 640 * e, n - 980 * e), (-1, 1, n - 640 * e, -120), (1, -1, 0, n - 980 * e + 120)):
    q = cv2.warpAffine(np.ascontiguousarray(U.O[::fy, ::fx] * (.35 + .65 * np.clip(UZ / 14, 0, 1))[::fy, ::fx]), np.float32([[e / KR, 0, x], [0, e / KR, y]]), (n, n), flags=cv2.INTER_AREA); fr = np.maximum(fr, q)
g16('forro', fr)
# --- tarjeta: marco doble con esquinas botanicas y monograma
TW, TH = 1.16, 1.64; P2 = 1300
H = np.zeros((int(TH * P2), int(TW * P2)), np.float32); e = .50; mg = 74
for fx in (1, -1):
    for fy in (1, -1):
        q = (U.O * np.clip(.24 + .30 * UZ / 14, 0, .62))[::fy, ::fx]
        H = np.maximum(H, cv2.warpAffine(np.ascontiguousarray(q), np.float32([[e / KR, 0, mg if fx > 0 else H.shape[1] - mg - 640 * e], [0, e / KR, mg if fy > 0 else H.shape[0] - mg - 980 * e]]), H.shape[::-1], flags=cv2.INTER_AREA))
im = Image.new('L', (H.shape[1], H.shape[0]), 0); d = ImageDraw.Draw(im)
for m, w in ((.045, 5), (.058, 2)):
    m = int(m * P2); d.rectangle([m, m, im.width - m, im.height - m], outline=255, width=w)
f = ImageFont.truetype(cfg['fuente'], int(.30 * P2)); t = cfg['iniciales']
bb = d.textbbox((0, 0), t, font=f); yM = .40
cx, cy = im.width / 2, im.height * yM
d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), t, font=f, fill=255)
for yy in (.275, .525):
    y = im.height * yy; d.line([(cx - 190, y), (cx - 26, y)], fill=255, width=3); d.line([(cx + 26, y), (cx + 190, y)], fill=255, width=3)
    d.polygon([(cx, y - 17), (cx + 5, y - 5), (cx + 13, y), (cx + 5, y + 5), (cx, y + 17), (cx - 5, y + 5), (cx - 13, y), (cx - 5, y - 5)], fill=255)
tx = cfg.get('texto_tarjeta', '')
if tx:      # versalitas espaciadas bajo el monograma
    q = .050
    while True:         # se encoge hasta caber en la V del bolsillo
        f2 = ImageFont.truetype(cfg.get('fuente_texto', cfg['fuente']), int(q * P2)); esp = .36 * q * P2; an = [d.textlength(ch, font=f2) for ch in tx]
        if sum(an) + esp * (len(tx) - 1) < .47 * im.width: break
        q *= .96
    x = cx - (sum(an) + esp * (len(tx) - 1)) / 2
    for ch, q in zip(tx, an): d.text((x, im.height * .575), ch, font=f2, fill=255); x += q + esp
g16('tarjeta', np.maximum(H, np.asarray(im.filter(ImageFilter.GaussianBlur(.7)), np.float32) / 255))
# --- sello: altura de iniciales y mascara
n = 1400; im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); size = 1700
while True:
    f = ImageFont.truetype(cfg['fuente'], size); bb = d.textbbox((0, 0), t, font=f)
    if bb[2] - bb[0] < n * .74 and bb[3] - bb[1] < n * .56: break
    size -= 10
d.text((n / 2 - (bb[0] + bb[2]) / 2, n / 2 - (bb[1] + bb[3]) / 2), t, font=f, fill=255)
a = np.asarray(im) > 127; a = nd.binary_dilation(a, iterations=3)
e = nd.distance_transform_edt(a); g16('letra', nd.gaussian_filter(ss(0, 11, e).astype(np.float32), 1.6))
g16('letra_mask', nd.gaussian_filter(a.astype(np.float32), 1.5))
print('texturas listas')
