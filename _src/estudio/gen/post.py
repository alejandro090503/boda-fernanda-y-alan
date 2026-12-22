"""post.py foto  config.json carpeta_exr salida.jpg
   post.py video config.json carpeta_exr foto_exr salida.mp4 ultimo_cuadro_renderizado [dur]"""
import sys, json, subprocess, numpy as np, cv2, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leer import *; from tono import tono
cv2.setNumThreads(4); W, H, FPS = 1080, 1920, 24
cfg = json.load(open(sys.argv[2], encoding='utf8'))
def lin(h): return np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)], np.float32)
champ, oro = lin(cfg['champan']), lin(cfg['oro']); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (xx - W / 2) / W, (yy - H / 2) / W
VIN = (1 - .16 * np.clip((np.hypot(X * 1.15, Y * .72) - .28) / .75, 0, 1) ** 1.6)[..., None]
def S(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def carga(d, f):
    a = lee(d, f)[..., :3]
    if a.shape[0] != H:
        a = cv2.resize(np.minimum(a, 4), (W, H), interpolation=cv2.INTER_LANCZOS4); a = np.maximum(a, 0); a = np.maximum(a + .55 * (a - cv2.GaussianBlur(a, (0, 0), 1.5)), 0)
    return a
def final(a, brillo=.07):
    p = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); y = p @ np.array([.21, .72, .07], np.float32); g = p * S(1.05, 1.7, y)[..., None];      # solo altas luces de verdad: el lacre no deja halo
    g = cv2.GaussianBlur(g, (0, 0), 5) + .6 * cv2.GaussianBlur(g, (0, 0), 22); a = a * np.array([1.0, 1.045, 1.10], np.float32); return a * VIN + brillo * 2.2 * cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
if sys.argv[1] == 'foto':
    convierte(sys.argv[3]); cv2.imwrite(sys.argv[4], tono(final(carga(sys.argv[3], 0)))[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 95]); sys.exit()
D, DF, SAL, ULT = sys.argv[3:7]; ULT = int(ULT); N = int(float(sys.argv[7] if len(sys.argv) > 7 else 6.0) * FPS); convierte(D); convierte(DF)
HAY = sorted(int(f[:4]) for f in os.listdir(D) if f.endswith('.npy'))
# ---- polvo de oro: nace en el borde del sello cuando cede
r = np.random.default_rng(cfg['semilla'] + 80); n = 420; T0 = .62 + r.gamma(1.6, .22, n); a = r.uniform(0, 2 * np.pi, n); CX, CY = W / 2, H * .492
px, py = CX + np.cos(a) * W * r.uniform(.10, .19, n), CY + np.sin(a) * W * r.uniform(.10, .19, n); v = r.gamma(2.0, 105, n); vx, vy = np.cos(a) * v * .9, np.sin(a) * v - 60
tam = .9 + 2.2 * r.random(n) ** 3; tam[:16] = r.uniform(5, 10, 16); vida = r.uniform(1.3, 3.2, n); fr, fa = r.uniform(5, 13, n), r.uniform(0, 6.28, n); br = r.uniform(.5, 2.4, n); br[:16] = r.uniform(.10, .22, 16)
def polvo(a, t):
    for i in np.where((t > T0) & (t < T0 + vida))[0]:
        q = t - T0[i]; k = 1.5; e = (1 - np.exp(-k * q)) / k; x = px[i] + vx[i] * e + 16 * np.sin(q * 1.7 + fa[i]); y = py[i] + vy[i] * e + 46 * q * q; s = tam[i]; R = int(s * 4 + 3); x0, y0 = int(x) - R, int(y) - R
        if x0 < 0 or y0 < 0 or x0 + 2 * R >= W or y0 + 2 * R >= H: continue
        w = xx[y0:y0 + 2 * R, x0:x0 + 2 * R] - x; h = yy[y0:y0 + 2 * R, x0:x0 + 2 * R] - y; d = np.hypot(w, h); f = S(0, .15, q) * (1 - S(.6, 1, q / vida[i])) * br[i]
        if i < 16: g = 1 - S(s - 1.5, s + 1.5, d)
        else: f *= .35 + .65 * abs(np.sin(fr[i] * q + fa[i])) ** 3 * 1.6; g = np.exp(-(d / s) ** 2) + .10 * np.exp(-d / (s * 1.6))
        a[y0:y0 + 2 * R, x0:x0 + 2 * R] += (g * f)[..., None] * (oro * .75 + champ * .35)
    return a
memo = {}
def trae(q):
    if q not in memo:
        for v in [v for v in memo if v < q - 4]: del memo[v]
        memo[q] = carga(D, q)
    return memo[q]
def flujo(a, b):
    g = [cv2.resize(cv2.cvtColor(tono(x), cv2.COLOR_RGB2GRAY), (W // 2, H // 2), interpolation=cv2.INTER_AREA) for x in (a, b)]; g = [cv2.createCLAHE(3, (8, 14)).apply(x) for x in g]
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return cv2.GaussianBlur(cv2.resize(d.calc(g[0], g[1], None), (W, H)) * 2, (0, 0), 2)
def cuadro(f):
    """cuadro renderizado, o interpolado por movimiento entre los dos vecinos"""
    p = max(q for q in HAY if q <= f)
    if p == f: return trae(f)
    s = min(q for q in HAY if q >= f); k = (f - p) / (s - p); a, b = trae(p), trae(s); fl, bl = flujo(a, b), flujo(b, a); m = lambda x, v: cv2.remap(x, xx - v[..., 0], yy - v[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.maximum(m(a, fl * k) * (1 - k) + m(b, bl * (1 - k)) * k, 0)
ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '4', '-movflags', '+faststart', SAL], stdin=subprocess.PIPE)
base = carga(DF, 0); F0 = HAY[0]; tf = N / FPS; XF = 6
for f in range(N):
    t = f / FPS
    if f < F0: a = base
    else:
        g = max(q for q in HAY if q <= min(f, ULT)); a = cuadro(min(f, ULT))
        g = min(f, ULT)
        if f > g:       # cola del fundido: ultimo cuadro con un acercamiento suave
            z = 1 + .0016 * (f - g); a = cv2.warpAffine(a, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        k = S(F0 - 1, F0 + XF, f); a = base * (1 - k) + a * k
    a = a.copy()
    de = S(.50, .74, t) * (1 - S(.78, 1.5, t))           # destello calido al ceder el sello
    if de > 0:
        d = np.hypot(X, Y + .015); b = np.exp(-((Y + .015) / .006) ** 2) * np.exp(-(X / .42) ** 2) * .35; a += (de * (.55 * np.exp(-(d / .17) ** 2) + .16 * np.exp(-(d / .42) ** 2) + b))[..., None] * np.array([.95, .62, .36], np.float32) * .85
    a = final(polvo(a, t)); lu = S(tf - 1.55, tf - .12, t)
    if lu > 0:                                            # luz que nace de la tarjeta y llena todo
        d = np.hypot(X, (Y + .12) * .8); m = np.clip(lu * 2.3 - d * 1.25, 0, 1); m = (m * m * (3 - 2 * m))[..., None]; m = m * (1 - S(.93, 1, lu)) + S(.93, 1, lu); a = a * (1 + .5 * lu * np.exp(-(d / .5) ** 2))[..., None]
        s = tono(a).astype(np.float32); cl = np.array([int(cfg['champan'][i:i + 2], 16) for i in (1, 3, 5)], np.float32) * .35 + np.array([255, 252, 246]) * .65; o = (s * (1 - m) + cl * m + .5).clip(0, 255).astype(np.uint8)
    else: o = tono(a)
    ff.stdin.write(o.tobytes())
ff.stdin.close(); sys.exit(ff.wait())
