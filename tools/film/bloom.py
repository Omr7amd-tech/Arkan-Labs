"""Soft glow around the brightest light (the door), added after rendering: python3 bloom.py IN_DIR OUT_DIR"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
for fn in sorted(os.listdir(src)):
    if not fn.endswith(".jpg"): continue
    im = Image.open(os.path.join(src, fn)).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255
    # only blue-ish highlights glow: the door and its light, not the pale pillars
    lum = a.max(axis=2); blue = np.clip((a[..., 2] - a[..., 0]) * 3.0, 0, 1)
    mask = np.clip((lum - 0.55) / 0.45, 0, 1) * blue
    hi = Image.fromarray((a * mask[..., None] * 255).astype(np.uint8))
    w = im.width
    g = sum(np.asarray(hi.filter(ImageFilter.GaussianBlur(w * r))).astype(np.float32) * k for r, k in ((0.006, 0.6), (0.02, 0.7), (0.06, 0.6))) / 255
    out = 1 - (1 - a) * (1 - np.clip(g, 0, 1))      # screen blend
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(dst, fn), quality=93)
