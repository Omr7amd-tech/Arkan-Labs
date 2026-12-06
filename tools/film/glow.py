"""Glow for the concept demos: every bright highlight blooms, tinted toward the brand's ice blue.
python3 glow.py IN_DIR OUT_DIR"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
tint = np.array([0.72, 0.82, 1.0], np.float32)
for fn in sorted(os.listdir(src)):
    if not fn.endswith(".jpg"): continue
    im = Image.open(os.path.join(src, fn)).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255
    lum = a.max(axis=2); mask = np.clip((lum - 0.45) / 0.55, 0, 1)
    hi = Image.fromarray((a * mask[..., None] * 255).astype(np.uint8)); w = im.width
    g = sum(np.asarray(hi.filter(ImageFilter.GaussianBlur(w * r))).astype(np.float32) * k for r, k in ((0.004, 0.5), (0.015, 0.6), (0.05, 0.55))) / 255
    out = 1 - (1 - a) * (1 - np.clip(g * tint, 0, 1))
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(dst, fn), quality=92)
