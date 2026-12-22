"""flor_png.py carpeta salida.png  (EXR con alfa -> PNG recto, sin halo)"""
import sys, numpy as np; from PIL import Image; from leer import *; from tono import tono
convierte(sys.argv[1]); a = lee(sys.argv[1], 0); al = np.clip(a[..., 3:4], 0, 1); c = tono(a[..., :3] / np.maximum(al, 1e-4)); c = np.where(al > 1e-3, c, 0).astype(np.uint8)
Image.fromarray(np.dstack([c, (al[..., 0] * 255 + .5).astype(np.uint8)])).save(sys.argv[2], optimize=True)
