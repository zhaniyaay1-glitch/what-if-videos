"""Лёгкое свечение ярких мест и виньетка: python post.py in.png out.png"""
import sys, numpy as np, imageio.v3 as iio
from scipy.ndimage import gaussian_filter
a = iio.imread(sys.argv[1])[..., :3].astype(np.float32); a /= 65535 if a.max() > 255 else 255
h, w, _ = a.shape; k = w / 1080
hi = a * np.clip((a.max(-1, keepdims=True) - .80) / .2, 0, 1) ** 1.5
b = sum(g * np.stack([gaussian_filter(hi[..., c], r * k) for c in range(3)], -1) for r, g in ((5, .16), (18, .14), (55, .12)))
o = 1 - (1 - a) * (1 - np.clip(b, 0, 1))
m = o.mean(-1, keepdims=True); o = m + (o - m) * 1.10
o = np.clip(o, 0, 1); o = o + .16 * (o * o * (3 - 2 * o) - o)
y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x / w - .5) * 1.05, (y / h - .54) * .95)
o *= (1 - .42 * np.clip(r - .32, 0, 1) ** 1.3)[..., None]
iio.imwrite(sys.argv[2], (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8))
