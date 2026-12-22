"""hoja rapida: ver.py salida.jpg alto carpeta [cuadros...]"""
import sys, cv2, numpy as np, glob, os
from tono import tono; from leer import *
d = sys.argv[3]; convierte(d); F = [int(x) for x in sys.argv[4:]] or [int(os.path.basename(p)[:4]) for p in sorted(glob.glob(d + '/*.exr'))]; h = int(sys.argv[2])
I = [cv2.resize(tono(a[..., :3]), (int(a.shape[1] * h / a.shape[0]), h), interpolation=cv2.INTER_AREA) for a in (lee(d, f) for f in F)]
cv2.imwrite(sys.argv[1], np.hstack(I)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
