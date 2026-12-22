import subprocess, os, glob, numpy as np
PY = 'C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe'
def convierte(d): subprocess.run([PY, os.path.join(os.path.dirname(__file__), 'exr_npy.py'), d], check=True)
def lee(d, f): return np.load(f'{d}/{f:04d}.npy').astype(np.float32)
