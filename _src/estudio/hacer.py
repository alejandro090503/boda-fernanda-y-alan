"""Un comando para todo:  python hacer.py <slug> <config.json> [foto video flor acuarela | prueba]
Salida en salida/<slug>/ . Reanudable: si se corta, el mismo comando sigue donde iba. Corre en segundo plano."""
import sys, os, json, subprocess, time, shutil, hashlib
AQ = os.path.dirname(os.path.abspath(__file__)); os.chdir(AQ); slug, cfg = sys.argv[1], sys.argv[2]; P = sys.argv[3:] or ['foto', 'video', 'flor', 'acuarela']
T, S = f'trabajo/{slug}', f'salida/{slug}'; os.makedirs(T, exist_ok=True); os.makedirs(S, exist_ok=True); PY = sys.executable; TIEMPOS = f'{S}/tiempos.txt'
def corre(n, *c):
    t = time.time(); r = subprocess.run([PY, *map(str, c)]).returncode; open(TIEMPOS, 'a', encoding='utf8').write(f'{n}: {time.time() - t:.0f}s rc={r}\n')
    if r: sys.exit(f'fallo {n}')
def limpia(h, *ds):
    """si cambio el config o el codigo del sobre, no reutiliza cuadros viejos"""
    f = f'{T}/huella.txt'; v = open(f).read() if os.path.exists(f) else ''
    if v != h:
        for d in ds: shutil.rmtree(f'{T}/{d}', ignore_errors=True)
        open(f, 'w').write(h)
if set(P) & {'foto', 'video', 'prueba'}:
    h = hashlib.md5(b''.join(open(x, 'rb').read() for x in (cfg, 'gen/sobre.py', 'gen/comun.py', 'gen/texturas.py', 'gen/botanica.py'))).hexdigest(); limpia(h, 'tex', 'foto', 'video', 'prueba')
    if not os.path.exists(f'{T}/tex/letra_mask.png'): corre('texturas', 'gen/texturas.py', cfg, f'{T}/tex')
def sobre(n, d, w, h, spp, fr): corre(n, 'C:/Users/aleja/kit-efectos-elysium/estudio-codigo/render.py', slug, AQ + '/gen/sobre.py', '--', cfg, f'{AQ}/{T}/tex', f'{AQ}/{T}/{d}', 'cycles', w, h, spp, fr)
if 'prueba' in P: sobre('prueba', 'prueba', 270, 480, 16, '0,38,96'); corre('hoja prueba', 'gen/ver.py', f'{S}/prueba.jpg', 960, f'{T}/prueba')
if 'foto' in P or 'video' in P: sobre('sobre 1080x1920', 'foto', 1080, 1920, 40, '0'); corre('post foto', 'gen/post.py', 'foto', cfg, f'{T}/foto', f'{S}/sobre.jpg')
if 'video' in P:
    F = list(range(14, 30, 2)) + list(range(30, 62)) + list(range(62, 80, 3)) + list(range(80, 99)) + list(range(101, 120, 3)); ULT = F[-1]      # completos donde el texto sale del bolsillo
    for i in range(0, len(F), 20): sobre(f'video tanda {i // 20 + 1}', 'video', 720, 1280, 8, ','.join(map(str, F[i:i + 20])))      # tandas cortas: la fila deja pasar a otras sesiones entre una y otra
    corre('post video', 'gen/post.py', 'video', cfg, f'{T}/video', f'{T}/foto', f'{S}/apertura.mp4', ULT)
if 'flor' in P: corre('flor 1200', 'C:/Users/aleja/kit-efectos-elysium/estudio-codigo/render.py', slug, 'gen/flor.py', '--', cfg, f'{T}/flor', 1200, 1200, 64); corre('flor png', 'gen/flor_png.py', f'{T}/flor', f'{S}/flor.png')
if 'acuarela' in P: corre('acuarela', 'gen/acuarela.py', cfg, f'{S}/fondo-acuarela.webp')
print('listo', S)
