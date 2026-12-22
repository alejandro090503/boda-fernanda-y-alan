import sys, glob, os, numpy as np, OpenImageIO as oi
for p in sorted(glob.glob(sys.argv[1] + '/*.exr')):
    q = p[:-3] + 'npy'
    if os.path.exists(q) and os.path.getmtime(q) > os.path.getmtime(p): continue
    b = oi.ImageBuf(p); np.save(q, b.get_pixels(oi.FLOAT).astype(np.float16))
