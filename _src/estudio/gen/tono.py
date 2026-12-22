import numpy as np
def tono(a, exp=1.0):
    """lineal -> sRGB 8 bits con hombro suave en altas luces (conserva el matiz del papel)"""
    a = np.maximum(a * exp, 0); k = .72; m = a.max(-1, keepdims=True); m2 = np.where(m > k, k + (1 - k) * (1 - np.exp(-(m - k) / (1 - k))), m)
    r = a * (m2 / np.maximum(m, 1e-6)); r = r + (m2 - r) * np.clip((m - 1) / 6, 0, .8)
    r = np.where(r <= .0031308, r * 12.92, 1.055 * np.power(np.maximum(r, 1e-8), 1 / 2.4) - .055)
    r = r + np.random.default_rng(1).normal(0, .0035, r.shape[:2] + (1,))
    return (np.clip(r, 0, 1) * 255 + .5).astype(np.uint8)
