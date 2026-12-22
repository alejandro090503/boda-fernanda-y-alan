"""Fondo de seccion en acuarela: python gen/acuarela.py config.json salida.webp
Pigmento por absorcion (las capas se multiplican), borde de secado, aguadas humedas, granulado en el papel."""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as nd
cfg = json.load(open(sys.argv[1], encoding='utf8')); W, H, E = 1080, 1920, 1.4
w, h = int(W * E), int(H * E); rng = np.random.default_rng(cfg['semilla'] + 40)
def rgb(x): return np.array([int(x.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def fbm(esc, oct=5, rug=.55, sh=None, seed=None):
    """ruido fractal suave, media 0 desv 1; esc = tamano en px de la mancha mayor"""
    r = rng if seed is None else np.random.default_rng(seed); sh = sh or (h, w); f = np.zeros(sh, np.float32); a = 1
    for _ in range(oct):
        n = r.standard_normal((int(sh[0] / esc) + 4, int(sh[1] / esc) + 4)).astype(np.float32)
        f += a * nd.zoom(n, (esc, esc), order=3)[:sh[0], :sh[1]] if esc > 1.5 else a * r.standard_normal(sh).astype(np.float32); a *= rug; esc /= 2
        if esc < 1.5: break
    return (f - f.mean()) / f.std()
# --- papel prensado en frio
r_ = nd.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 2.6); r2 = nd.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 5.5)
grano = r_ / r_.std() * .6 + r2 / r2.std() * .7; valle = ss(-.6, 1.8, -grano)
dx, dy = nd.sobel(grano, 1), nd.sobel(grano, 0); luzp = np.clip(-(dx + dy) / (np.abs(dx).std() * 6), -1, 1)
OD = np.zeros((h, w, 3), np.float32)
def pig(c, osc=1.0): return -np.log(np.clip(rgb(c) if isinstance(c, str) else c, .02, .985)) * osc
azul, sello, oro, champ = cfg['papel'], cfg['sello'], cfg['oro'], cfg['champan']
def mezcla(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t if isinstance(a, str) else a * (1 - t) + b * t
wx, wy = fbm(170, 6), fbm(170, 6); fl = fbm(90, 5); fl2 = fbm(260, 5)
gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
def aplicar(sl, d, p): OD[sl] += np.maximum(d, 0)[..., None] * p
def aguada(cx, cy, rx, ry, p, dens, warp=70, humedo=0.0, borde=.5, giro=0):
    """mancha grande: humedo 0 = borde seco definido, 1 = difuminado en mojado"""
    X, Y = gx - cx * w + wx * warp + fl * 9, gy - cy * h + wy * warp + fl * 7; c, s = np.cos(giro), np.sin(giro)
    q = np.sqrt(((X * c + Y * s) / (rx * w)) ** 2 + ((-X * s + Y * c) / (ry * w)) ** 2); d = (1 - q) * min(rx, ry) * w
    seco = ss(-1.2, 1.8, d); moj = ss(-.55, .75, 1 - q) ** 1.5; m = seco * (1 - humedo) + moj * humedo
    cuerpo = .62 + .34 * np.tanh(fl2 * .9) + .08 * fl; ani = np.exp(-np.maximum(d, 0) / 3.2) + .45 * np.exp(-np.maximum(d, 0) / 13)
    D = dens * m * np.clip(cuerpo, .12, 2) * (1 + .5 * (valle - .4)) + dens * borde * (1 - humedo) * ani * seco
    aplicar(np.s_[:, :], D, p)
def petalo(x, y, a, L, A, p, dens, curva=0, tipo='p', base=.6, sec=None):
    """x,y,L,A en px finales"""
    x, y, L, A = x * E, y * E, L * E, A * E; R = L * 1.2 + A * .4
    x0, x1, y0, y1 = int(max(0, x - R)), int(min(w, x + R)), int(max(0, y - R)), int(min(h, y + R))
    if x1 - x0 < 4 or y1 - y0 < 4: return
    sl = np.s_[y0:y1, x0:x1]; k = L * .032; X = gx[sl] - x + (wx[sl] * .9 + fl[sl] * .8) * k; Y = gy[sl] - y + (wy[sl] * .9 - fl[sl] * .8) * k
    c, s = np.cos(a), np.sin(a); u = (X * c + Y * s) / L; v = -X * s + Y * c - curva * L * np.clip(u, 0, 1.2) ** 2; ph = rng.uniform(0, 6.28)
    if tipo == 'p':
        lad = v / (A / 2); uu = u + .035 * np.sin(lad * 3.7 + ph) + .05 * np.exp(-((lad - rng.normal(0, .3)) / .2) ** 2); U = np.clip(uu, 1e-4, 1); an = A / 2 * U ** .55 * np.sqrt(np.clip(1 - U ** 4.5, 0, 1)) * 1.1
    else: uu = u; U = np.clip(uu, 1e-4, 1); an = A / 2 * np.sin(np.pi * U ** .8) ** 1.05
    d = np.where((uu > 0) & (uu < 1), an - np.abs(v), -2.); m = ss(-.8, 1.6, d); dd = np.maximum(d, 0)
    g = base * np.exp(-(U / .38) ** 1.5) + (1 - base) * U ** 1.5 + .28; lado = .22 * np.tanh(v / (A * .25)) * rng.choice([-1, 1])
    n = .11 * fl[sl] + .26 * np.tanh(fl2[sl]); D = m * np.clip(g + lado + n, .08, 2) * (1 + .55 * (valle[sl] - .4)); D += m * (.36 * np.exp(-dd / 2.0) + .16 * np.exp(-dd / 8)) * np.clip(.7 + .5 * fl[sl], .1, 1.6)
    if tipo == 'p': D += m * .10 * np.clip(np.sin(v / A * 34 + np.sin(U * 6 + ph) * 1.2 + wx[sl]), 0, 1) ** 3 * np.exp(-(U / .5) ** 2)
    else: D *= 1 - .55 * np.exp(-(v / (A * .030 + .8)) ** 2) * (U < .93); D *= 1 - .2 * np.exp(-(((U * 7 - np.abs(v) / A * 3) % 1 - .5) / .1) ** 2)
    if sec is not None:       # segundo pigmento cargado en mojado
        q = ss(-.2, 1.0, fl2[sl] + 1.4 * (.5 - U) + rng.normal(0, .5))[..., None]; OD[sl] += (np.maximum(D * dens, 0)[..., None]) * (p * (1 - q) + sec * q)
    else: aplicar(sl, D * dens, p)
def quita(x, y, R, k):
    """levanta pigmento debajo de una flor para que respire"""
    global OD
    q = np.sqrt((gx - x * E + wx * R * .09) ** 2 + (gy - y * E + wy * R * .09) ** 2) / (R * E); OD *= (1 - k * (1 - ss(.55, 1.05, q)))[..., None]
def tallo(P, g, p, dens):
    from PIL import ImageDraw
    P = np.array(P, float) * E; t = np.linspace(0, 1, 300)[:, None]; Q = (1 - t) ** 2 * P[0] + 2 * t * (1 - t) * P[1] + t * t * P[2]
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); gr = g * E * (.8 + .35 * np.sin(np.linspace(0, 9, 300) + rng.uniform(0, 6)))
    for (a, b), r in zip(Q, gr): d.ellipse([a - r / 2, b - r / 2, a + r / 2, b + r / 2], fill=255)
    m = nd.gaussian_filter(np.asarray(im, np.float32) / 255, .8); aplicar(np.s_[:, :], m * dens * (.8 + .25 * fl), p); return Q / E
def hoja(x, y, a, L, p, dens, sec=None): petalo(x, y, a, L, L * rng.uniform(.34, .44), p, dens, rng.normal(0, .16), 'h', .45, sec)
def rama(P, n, L, p, dens, sec=None, g=3):
    Q = tallo(P, g, p, dens)
    for i in range(n):
        k = int(30 + 262 * i / max(n - 1, 1)); k = min(k, 296); d = Q[k + 3] - Q[k - 3]; a = np.arctan2(d[1], d[0]); lado = 1 if i % 2 else -1
        hoja(*Q[k], a + (lado * rng.uniform(.55, .95) if i < n - 1 else 0), L * rng.uniform(.75, 1.15) * (1 - .3 * i / n), p, dens * rng.uniform(.6, 1.15), sec)
def flor(x, y, R, p, sec, dens, capas=((6, 1, 1), (5, .72, .9), (4, .45, 1.05)), corazon=True, giro=0):
    quita(x, y, R * .97, .88)
    for n, k, dd in capas:
        a0 = rng.uniform(0, 6.28)
        for i in range(n):
            a = a0 + i * 2 * np.pi / n + rng.normal(0, .12); petalo(x + rng.normal(0, 3), y + rng.normal(0, 3), a, R * k * rng.uniform(.88, 1.08), R * k * rng.uniform(.95, 1.25), p, dens * dd * rng.uniform(.65, 1.2), rng.normal(0, .08), 'p', .62, sec)
    if corazon:
        OSC = p.max() > 1.2; q = pig(mezcla(oro, '#5a3410', .35)); ORO_C.append((x, y, R)) if OSC else None 
        for _ in range(34):
            a = rng.uniform(0, 6.28); l = R * rng.uniform(.05, .25); X, Y = x + l * np.cos(a), y + l * np.sin(a); gota(X, Y, R * rng.uniform(.012, .026), q, 1.3)
        gota(x, y, R * .06, q, 1.0)
def gota(x, y, r, p, dens):
    x, y, r = x * E, y * E, r * E; s = int(r * 2 + 4); x0, x1, y0, y1 = max(0, int(x) - s), min(w, int(x) + s), max(0, int(y) - s), min(h, int(y) + s)
    if x1 <= x0 or y1 <= y0: return
    sl = np.s_[y0:y1, x0:x1]; d = r - np.hypot(gx[sl] - x, gy[sl] - y) + fl[sl] * r * .18; m = ss(-.7, .9, d); aplicar(sl, m * dens * (.65 + .6 * np.exp(-np.maximum(d, 0) / 1.6)), p)
ORO_C = []
# ---------- composicion
Paz, Paz2 = pig(azul, .62), pig(mezcla(azul, '#ffffff', .42), .9); Pro = pig(mezcla(sello, champ, .30), .95); Pch = pig(mezcla(champ, sello, .16), 1.25); Pdu = pig(mezcla(champ, oro, .42), 1.05); Pho = pig(mezcla(azul, '#6f8f86', .52), .9); Pvi = pig(mezcla(azul, sello, .45), .85)
aguada(.08, .02, .62, .30, Paz2, .34, 95, .75); aguada(.98, .01, .42, .26, Pch, .75, 90, .8); aguada(.95, .99, .66, .32, Paz2, .36, 95, .75); aguada(.02, .985, .46, .28, Pch, .8, 90, .8)
aguada(.04, .01, .40, .20, Paz, .30, 80, .15, .35, .4); aguada(.98, 1.0, .42, .20, Paz, .32, 80, .15, .35, .4); aguada(.80, .0, .20, .09, Pro, .24, 60, .35, .3); aguada(.2, 1.0, .22, .09, Pro, .24, 60, .35, .3)
def ramillete(fx, fy):
    f = lambda x, y: (x if fx else W - x, y if fy else H - y); ang = lambda P: [f(*q) for q in P]
    rama(ang([(150, 190), (360, 150), (610, 62)]), 9, 92, Pho, .75, Paz2); rama(ang([(130, 210), (120, 420), (46, 640)]), 9, 90, Pho, .75, Paz2)
    rama(ang([(220, 230), (390, 260), (505, 210)]), 7, 60, Paz2, .55, Pvi, 2.2); rama(ang([(170, 290), (230, 450), (180, 575)]), 7, 58, Paz2, .55, Pvi, 2.2)
    rama(ang([(230, 120), (420, 60), (720, 30)]), 9, 48, Pdu, .8, Pro, 2); rama(ang([(60, 330), (26, 560), (40, 800)]), 9, 46, Pdu, .8, Pro, 2)
    flor(*f(70, 395), 92, Paz2, Paz, .7); flor(*f(392, 92), 100, Pch, Pro, 1.0); flor(*f(178, 182), 178, Paz, Paz2, .86, ((7, 1, .62), (6, .74, .55), (5, .46, .62)))
    flor(*f(300, 318), 78, Pch, Pro, 1.0); flor(*f(30, 60), 105, Pch, Pro, .9)
ramillete(True, True); ramillete(False, False)
def salpica(n, p, dens, cx, cy, sp, rmax):
    for _ in range(n):
        x, y = cx * W + rng.normal(0, sp * W), cy * H + rng.normal(0, sp * W)
        if abs(x / W - .5) < .33 and .24 < y / H < .76: continue
        gota(x, y, 1 + rng.random() ** 4 * rmax, p, dens * rng.uniform(.4, 1))
for cx, cy in ((.2, .15), (.8, .85)): salpica(80, Paz, .8, cx, cy, .22, 7); salpica(60, Pro, .9, cx, cy, .25, 6)
# ---------- papel + pigmento + hoja de oro
base = rgb('#fdfaf4') * .8 + rgb(champ) * .2; tinte = 1 - .012 * fl2[..., None] * np.array([.3, .7, 1.2], np.float32); 
mx = OD.max(-1, keepdims=True); OD *= (3.1 * (1 - np.exp(-mx / 3.1))) / np.maximum(mx, 1e-6)   # el papel nunca se empasta en negro
im = base * tinte * np.exp(-OD)
im *= (1 + .028 * luzp)[..., None]
g = np.zeros((h, w), np.float32)
for cx, cy in ((.2, .15), (.8, .85)):
    for _ in range(170):
        x, y = cx * w + rng.normal(0, .25 * w), cy * h + rng.normal(0, .27 * w)
        if abs(x / w - .5) < .33 and .24 < y / h < .76: continue
        r = E * (1 + rng.random() ** 4 * 2.6); s = int(r * 2 + 3); a, b = int(x), int(y)
        if a - s < 0 or b - s < 0 or a + s >= w or b + s >= h: continue
        sl = np.s_[b - s:b + s, a - s:a + s]; d = r - np.hypot(gx[sl] - x, (gy[sl] - y) * rng.uniform(1, 1.7)) + fl[sl] * r * .35; g[sl] = np.maximum(g[sl], ss(-.6, .8, d))
for X, Y, R in ORO_C:      # estambres de oro sobre las flores oscuras
    for i in range(46):
        a = rng.uniform(0, 6.28); l = R * (.06 + .24 * rng.random() ** .6); x, y = (X + l * np.cos(a)) * E, (Y + l * np.sin(a)) * E; q = E * R * rng.uniform(.009, .021); s = int(q * 2 + 3); a, b = int(x), int(y)
        if a - s < 0 or b - s < 0 or a + s >= w or b + s >= h: continue
        sl = np.s_[b - s:b + s, a - s:a + s]; g[sl] = np.maximum(g[sl], ss(-.6, .8, q - np.hypot(gx[sl] - x, gy[sl] - y) + fl[sl] * q * .25))
br = (.78 + .22 * np.sin(gx / w * 9 + gy / h * 14 + fl) + .18 * luzp)[..., None]; im = im * (1 - g[..., None]) + g[..., None] * np.clip(rgb(oro) * 1.08 * br, 0, 1)
o = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).resize((W, H), Image.LANCZOS); o.save(sys.argv[2], quality=88, method=6); print('acuarela lista')
