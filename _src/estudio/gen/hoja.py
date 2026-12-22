"""hoja.py carpeta_salida -> hoja.jpg: piezas, cuadros del video y comparacion con sobres reales"""
import sys, subprocess, os, glob
from PIL import Image, ImageDraw, ImageFont
S = sys.argv[1]; F = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 26); H = 760; w = int(H * 9 / 16); C = Image.new('RGB', (w * 6 + 70, H * 3 + 200), (244, 240, 233)); d = ImageDraw.Draw(C)
def cuadro(v, t, n):
    p = f'{S}/_c{n}.png'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', p], check=True); im = Image.open(p).convert('RGB'); im.load(); os.remove(p); return im
def pon(im, i, fila, t):
    y = 50 + fila * (H + 60); C.paste(im.convert('RGB').resize((w, H), Image.LANCZOS), (10 + i * (w + 10), y)); d.text((14 + i * (w + 10), y - 36), t, font=F, fill=(40, 40, 60))
pon(Image.open(f'{S}/sobre.jpg'), 0, 0, 'sobre.jpg'); pon(Image.open(f'{S}/fondo-acuarela.webp'), 1, 0, 'fondo-acuarela.webp')
fl = Image.open(f'{S}/flor.png').resize((H, H), Image.LANCZOS)
for k, (x, c) in enumerate(((30 + 2 * w, (250, 246, 238)), (30 + 2 * w + H + 6, (0, 30, 87)))): d.rectangle([x, 50, x + H, 50 + H], fill=c); C.paste(fl, (x, 50), fl)
d.text((34 + 2 * w, 14), 'flor.png (transparente, sobre claro y sobre azul)', font=F, fill=(40, 40, 60))
for i, t in enumerate((.8, 1.45, 1.8, 2.5, 4.0, 5.0)): pon(cuadro(f'{S}/apertura.mp4', t, i), i, 1, f'apertura.mp4  {t:.2f} s')
U = 'C:/Users/aleja/'; R = [Image.open(f'{S}/sobre.jpg'), Image.open(U + 'boda-beatriz-y-mario/sobre2.jpg'), cuadro(U + 'boda-diana-laura-y-marco-antonio/sobre.mp4', 0, 8), cuadro(f'{S}/apertura.mp4', 1.6, 9), cuadro(U + 'boda-beatriz-y-mario/vid/sobre2.mp4', 2.2, 10), cuadro(U + 'boda-diana-laura-y-marco-antonio/sobre.mp4', 1.6, 11)]
for i, (im, t) in enumerate(zip(R, ('CODIGO', 'real: Beatriz y Mario', 'real: Diana y Marco', 'CODIGO, abriendo', 'real: Beatriz, abriendo', 'real: Diana, abriendo'))): pon(im, i, 2, t)
C.save(f'{S}/hoja.jpg', quality=90)
