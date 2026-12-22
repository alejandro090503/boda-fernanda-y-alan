"""Relieve botanico procedural: petalos, hojas y tallos como mapa de altura (0..1)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

class Lienzo:
    """Coordenadas en unidades de mundo; ppu = pixeles por unidad; y hacia arriba."""
    def __init__(s, w, h, ppu, seed=1):
        s.w, s.h, s.ppu = w, h, ppu
        s.H = np.zeros((int(h * ppu), int(w * ppu)), np.float32)
        s.rng = np.random.default_rng(seed)
    def _parche(s, x, y, r):
        X, Y = (x + s.w / 2) * s.ppu, (s.h / 2 - y) * s.ppu; R = r * s.ppu
        x0, x1 = max(0, int(X - R)), min(s.H.shape[1], int(X + R) + 1)
        y0, y1 = max(0, int(Y - R)), min(s.H.shape[0], int(Y + R) + 1)
        if x1 <= x0 or y1 <= y0: return None
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return (slice(y0, y1), slice(x0, x1)), (xx - X) / s.ppu, -(yy - Y) / s.ppu
    def lamina(s, x, y, ang, L, W, tipo='petalo', curva=0.0, alto=1.0, onda=0.05):
        p = s._parche(x, y, L * 1.25 + W * .4)
        if p is None: return
        sl, dx, dy = p; c, q = np.cos(ang), np.sin(ang)
        u = (dx * c + dy * q) / L; v = (-dx * q + dy * c) - curva * L * np.clip(u, 0, 1.2) ** 2
        U = np.clip(u, 1e-4, 1)
        ph = s.rng.uniform(0, 6.28); lado = v / (W / 2)
        if tipo == 'petalo':
            uu = u + onda * np.sin(lado * 4.2 + ph) * .6 + .07 * np.exp(-(lado / .22) ** 2)
            U = np.clip(uu, 1e-4, 1)
            w = W / 2 * (U ** .62) * np.sqrt(np.clip(1 - U ** 5, 0, 1)) * 1.12
        else:
            uu = u; w = W / 2 * np.sin(np.pi * U ** .78) ** 1.05 * (1 + .03 * np.sin(U * 40 + ph))
        d = np.where((uu > 0) & (uu < 1), w - np.abs(v), -1.0)
        px = 1 / s.ppu
        m = ss(-.6 * px, 1.4 * px, d)
        vn = np.clip(v / np.maximum(w, 1e-5), -1, 1)
        borde = ss(0, W * .07, d)
        if tipo == 'petalo':
            h = .50 + .30 * np.exp(-((d - W * .045) / (W * .05)) ** 2) + .16 * U
            h += .05 * np.cos(vn * 15 + np.sin(U * 5 + ph)) * ss(.05, .3, U) * (1 - ss(.55, .95, U))
            h -= .22 * np.exp(-(U / .22) ** 2)
            h += .07 * np.sin(vn * 3 + ph)
        else:
            h = .52 + .20 * (1 - np.abs(vn)) + .12 * np.exp(-((d - W * .04) / (W * .04)) ** 2)
            h -= .30 * np.exp(-(v / (W * .022)) ** 2) * (1 - ss(.85, 1, U))
            h -= .10 * np.exp(-(((U * 8 - np.abs(vn) * 1.7) % 1 - .5) / .13) ** 2) * ss(0, .2, np.abs(vn))
        h = h * borde * alto
        s.H[sl] = s.H[sl] * (1 - m) + h * m
    def trazo(s, pts, g0, g1, alto=.6):
        """tallo conico; se dibuja debajo de lo existente si se llama antes"""
        pts = np.asarray(pts, float); g = np.linspace(g0, g1, len(pts))
        k = s.ppu; im = Image.new('L', (s.H.shape[1], s.H.shape[0]), 0); d = ImageDraw.Draw(im)
        P = np.c_[(pts[:, 0] + s.w / 2) * k, (s.h / 2 - pts[:, 1]) * k]
        for i in range(len(P)):
            r = g[i] * k / 2; d.ellipse([P[i][0] - r, P[i][1] - r, P[i][0] + r, P[i][1] + r], fill=255)
        bb = im.getbbox()
        if not bb: return
        b = (max(bb[0] - 4, 0), max(bb[1] - 4, 0), min(bb[2] + 4, im.width), min(bb[3] + 4, im.height))
        a = np.asarray(im.crop(b)) > 0
        e = nd.distance_transform_edt(a).astype(np.float32); R = max(g0, g1) * k / 2
        h = np.sqrt(np.clip(1 - (1 - np.clip(e / R, 0, 1)) ** 2, 0, 1)) * alto
        h = nd.gaussian_filter(h, 1.0); sl = (slice(b[1], b[3]), slice(b[0], b[2]))
        s.H[sl] = np.maximum(s.H[sl], h)
    def punto(s, x, y, r, alto=1.0):
        p = s._parche(x, y, r * 1.6)
        if p is None: return
        sl, dx, dy = p; q = np.sqrt(np.clip(1 - (dx * dx + dy * dy) / r ** 2, 0, 1)) * alto
        s.H[sl] = np.maximum(s.H[sl], q * .5 + .5 * alto * (q > 0))
    # --- compuestos
    def flor(s, x, y, R, giro=0, n=5, escorzo=1.0):
        r = s.rng
        orden = [0, 2, 4, 1, 3] if n == 5 else list(range(0, n, 2)) + list(range(1, n, 2))
        for i in orden:
            a = giro + i * 2 * np.pi / n + r.normal(0, .06)
            k = 1 - (1 - escorzo) * abs(np.sin(a))
            s.lamina(x + .06 * R * np.cos(a), y + .06 * R * np.sin(a), a, R * k * r.uniform(.94, 1.05), R * r.uniform(.98, 1.12), curva=r.normal(0, .05))
        for i in range(17):
            a = r.uniform(0, 6.28); l = R * r.uniform(.2, .42)
            t = np.linspace(.12, 1, 14); b = r.normal(0, .25)
            s.trazo(np.c_[x + l * t * np.cos(a + b * t), y + l * t * np.sin(a + b * t)], R * .018, R * .014, .9)
            s.punto(x + l * np.cos(a + b), y + l * np.sin(a + b), R * .034, 1.0)
        s.punto(x, y, R * .09, 1.0)
    def peonia(s, x, y, R, giro=0):
        """flor doble: tres coronas de petalos anchos y corazon cerrado"""
        r = s.rng
        for n, k, w in ((7, 1, .92), (6, .74, .84), (5, .50, .66), (4, .30, .46)):
            a0 = r.uniform(0, 6.28)
            for i in range(n):
                a = a0 + i * 2 * np.pi / n + r.normal(0, .09); s.lamina(x, y, a, R * k * r.uniform(.92, 1.06), R * w * r.uniform(.9, 1.1), curva=r.normal(0, .10), alto=.84 + .16 * (1 - k))
        for i in range(9): a = r.uniform(0, 6.28); l = R * r.uniform(0, .10); s.punto(x + l * np.cos(a), y + l * np.sin(a), R * .03, 1.0)
    def rellena(s, n, claro=.055, zona=None, tam=.062):
        """ramitas de hojas en los huecos, para una trama continua sin encimar"""
        r = s.rng; e = 6
        for _ in range(n):
            m = s.H[::e, ::e] > .03
            if zona is not None: m = m | ~zona[::e, ::e]
            D = nd.distance_transform_edt(np.pad(~m, 0)) * e / s.ppu; D = np.where(D > claro, D + r.uniform(0, .03, D.shape), 0)
            if D.max() <= 0: return
            iy, ix = np.unravel_index(D.argmax(), D.shape); x, y = ix * e / s.ppu - s.w / 2, s.h / 2 - iy * e / s.ppu; R = min(D[iy, ix], .17); a = r.uniform(0, 6.28); b = r.uniform(-1, 1)
            t = np.linspace(-1, 1, 120); P = np.c_[x + R * .86 * t * np.cos(a + b * t), y + R * .86 * t * np.sin(a + b * t)]; s.trazo(P, .007, .004, .6); k = max(4, int(R / .02))
            for i in range(k):
                q = P[int(8 + 108 * i / (k - 1))]; aa = a + 2 * b * (-1 + 2 * i / (k - 1)); ld = (1 if i % 2 else -1) if i < k - 1 else 0; l = tam * r.uniform(.8, 1.1) * min(1, R / .09)
                s.lamina(q[0], q[1], aa + ld * .85, l, l * .44, 'hoja', curva=-ld * .15)
    def boton(s, x, y, R, a):
        for o in (-.38, .38, 0): s.lamina(x, y, a + o, R * (1.0 if o else 1.08), R * .62, curva=-o * .35)
        for o in (-.75, .75, 0.05): s.lamina(x - .06 * R * np.cos(a), y - .06 * R * np.sin(a), a + o, R * .48, R * .2, 'hoja', curva=-o * .4)
    def rama(s, p0, p1, p2, flor=.12, hojas=6, boton=2, tam=.15, doble=False):
        """tallo bezier p0->p2, flor al final, hojas alternas y ramitas con boton"""
        r = s.rng; p0, p1, p2 = map(np.array, (p0, p1, p2)); B = lambda t: (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2
        T = np.linspace(0, 1, 420); s.trazo([B(t) for t in T], .013, .008, .62)
        bot = []
        for i in range(hojas + boton):
            t = .10 + .74 * i / max(hojas + boton - 1, 1); q = B(t); d = B(t + .01) - q; a = np.arctan2(d[1], d[0])
            lado = 1 if i % 2 else -1
            esb = boton and i in (hojas + boton - 2, hojas // 2)[:boton]
            aa = a + lado * r.uniform(.62, .95); l = tam * r.uniform(.8, 1.15)
            k = np.linspace(0, 1, 90); largo = l * (.75 if esb else .22)
            cur = lado * -.35
            tr = np.c_[q[0] + largo * k * np.cos(aa + cur * k), q[1] + largo * k * np.sin(aa + cur * k)]
            s.trazo(tr, .008, .006, .6); e = tr[-1]
            if esb: bot.append((e, aa + cur))
            else: s.lamina(e[0], e[1], aa + cur * .8, l, l * r.uniform(.36, .46), 'hoja', curva=-lado * r.uniform(.08, .25))
        for e, a in bot: s.boton(e[0], e[1], flor * .62, a)
        if flor and doble: s.peonia(p2[0], p2[1], flor * 1.12)
        elif flor: s.flor(p2[0], p2[1], flor, r.uniform(0, 6.28), escorzo=r.uniform(.78, .98))
