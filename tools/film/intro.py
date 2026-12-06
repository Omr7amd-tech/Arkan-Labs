"""Arkan Labs: the website's opening, a logo intro. An eclipse rises into the crescent, the crescent takes its place,
ARKAN LABS is revealed by a sweep of light, and it holds on the logo: the last frame is brand/arkan-logo.png itself.
The mark is never redrawn: the light reveals the logo file's own pixels.

  python3 tools/film/intro.py OUT_DIR [--w 1280 --h 720 --fps 30]      (frames as PNG; encode with ffmpeg)

Timeline (seconds): 0-2.4 a total eclipse, only a ring of light round the dark disc; ~2.5 the light breaks the lower
left edge (the flare); 2.4-4.5 the shadow slides off up and to the right and the crescent fills in; 4.2-4.8 the
hairline on the dark side; 4.6-5.8 the crescent glides to its place; 5.0-6.4 ARKAN LABS, a sweep of light; to 7.5 hold.
"""
import sys, os, math, argparse, random
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--w", type=int, default=1280); ap.add_argument("--h", type=int, default=720)
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--only", type=int, nargs="*", default=None)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FW, FH, FPS = a.w, a.h, a.fps
DUR = 7.5; N = int(DUR * FPS)

# ------------------------------------------------------------------------------------------------ the logo file
logo = Image.open(os.path.join(ROOT, "brand", "arkan-logo.png")).convert("RGB")
LW, LH = logo.size
# measured from the file: the mark's circle and its shadow (fit to the mark's own pixels), and where the words are
MCX, MCY, MR = 543.0, 395.0, 189.0
SANG, SOFF, SRAD = math.radians(35), 0.39, 0.77
SPLIT, TX0, TX1 = 780, 816, 2121
arr = np.asarray(logo)
mark_img = arr.copy(); mark_img[:, SPLIT:] = 0
text_img = arr.copy(); text_img[:, :SPLIT] = 0
MARK, TEXT = Image.fromarray(mark_img), Image.fromarray(text_img)
CX0, CX1 = 347, TX1                                  # the logo's content, left to right
SF = 0.62 * FW / (CX1 - CX0)                         # the final scale: the logo across 62% of the width
OX = FW / 2 - (CX0 + CX1) / 2 * SF; OY = FH / 2 - LH / 2 * SF


def place(img, s, cx, cy, ax, ay):
    """img (logo space) scaled by s with its point (ax, ay) at frame point (cx, cy)."""
    return np.asarray(img.transform((FW, FH), Image.AFFINE, (1 / s, 0, ax - cx / s, 0, 1 / s, ay - cy / s), resample=Image.BICUBIC)).astype(np.float32) / 255


def clamp(x, lo=0.0, hi=1.0): return np.minimum(hi, np.maximum(lo, x))
def ease(t): t = min(1.0, max(0.0, t)); return t * t * t * (t * (6 * t - 15) + 10)
def sstep(e0, e1, x): t = clamp((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t)
def pulse(t, t0, rise, fall): return 0.0 if t < t0 - rise else (ease((t - t0 + rise) / rise) if t < t0 else math.exp(-(t - t0) / fall))


def blur(img, r):
    """Approximately Gaussian (three box passes), radius r pixels, on a float HxWxC array."""
    k = max(1, int(r))
    out = img
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.pad(out, [(k + 1, k) if i == ax else (0, 0) for i in range(out.ndim)], mode="edge"), axis=ax)
            hi = np.take(c, np.arange(2 * k + 1, c.shape[ax]), axis=ax); lo = np.take(c, np.arange(0, c.shape[ax] - 2 * k - 1), axis=ax)
            out = (hi - lo) / (2 * k + 1)
    return out


ICE = np.array([0.81, 0.88, 0.98], np.float32); BLUE = np.array([0.36, 0.55, 1.0], np.float32); WHITE = np.array([1.0, 1.0, 1.0], np.float32)
yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
rng = random.Random(5)
STARS = [(rng.uniform(0, FW), rng.uniform(0, FH), rng.uniform(0.15, 0.55)) for _ in range(70)]

# the light: the shadow slides from covering the disc (radius 1.06, centred) to the mark's (0.77, 0.39 up and right)
T_RISE0, T_RISE1 = 2.35, 4.5
def shadow(t):
    e = ease((t - T_RISE0) / (T_RISE1 - T_RISE0))
    return SOFF * e, 1.06 + (SRAD - 1.06) * e
T_BREAK = next(T_RISE0 + i / 1000 for i in range(5000) if (lambda o, r: r - o < 1.0)(*shadow(T_RISE0 + i / 1000)))

frames = a.only or range(1, N + 1)
for fr in frames:
    t = (fr - 1) / FPS
    # where the crescent is: centred and large, slowly closing in; then it glides to its place in the logo
    sA = 0.98 * FH * 0.56 / (2 * MR) * (0.93 + 0.07 * ease(t / 4.6))
    g = ease((t - 4.6) / 1.2)
    s = sA + (SF - sA) * g
    cx = FW / 2 + (OX + MCX * SF - FW / 2) * g; cy = FH / 2 + (OY + MCY * SF - FH / 2) * g
    Rs = MR * s
    o, rr = shadow(t)
    sx, sy = cx + o * Rs * math.cos(SANG), cy - o * Rs * math.sin(SANG)
    d0 = np.hypot(xx - cx, yy - cy); ds = np.hypot(xx - sx, yy - sy)
    lit = sstep(rr * Rs - 0.025 * Rs, rr * Rs + 0.025 * Rs, ds)
    hair = ease((t - 4.2) / 0.6)
    mask = lit + (1 - lit) * hair
    base = place(MARK, s, cx, cy, MCX, MCY) * mask[..., None]

    # the words: a sweep of light from left to right
    wv = 0.05 * FW
    xs0, xs1 = OX + (TX0 - 30) * SF, OX + TX1 * SF + 1.3 * wv
    xsw = xs0 + (xs1 - xs0) * ease((t - 5.0) / 1.4)
    tx = place(TEXT, SF, OX, OY, 0, 0)
    reveal = clamp((xsw - xx) / wv) if t >= 5.0 else np.zeros_like(xx)
    base = base + tx * reveal[..., None]

    # light that is not the logo: it goes before the last frame, so the last frame is the logo file
    E = np.zeros((FH, FW, 3), np.float32)
    cor = (sstep(0.4, 2.0, t) * (1 - sstep(2.6, 4.2, t)))                       # the ring round the eclipse
    if cor > 0:
        ang = np.arctan2(yy - cy, xx - cx); toward = 0.55 + 0.45 * np.cos(ang - math.atan2(math.sin(SANG), -math.cos(SANG)))
        ring = np.exp(-((d0 - Rs) / (0.010 * Rs)) ** 2) * 0.9 + np.exp(-np.maximum(0, d0 - Rs) / (0.10 * Rs)) * (d0 > Rs * 0.995) * 0.22
        E += (ring * toward * cor)[..., None] * (0.6 * ICE + 0.4 * BLUE)
    edge = sstep(T_BREAK - 0.1, T_BREAK + 0.3, t) * (1 - sstep(3.9, 4.7, t))      # the advancing edge of the light
    if edge > 0:
        band = np.exp(-((ds - rr * Rs) / (0.035 * Rs)) ** 2) * clamp((Rs * 1.01 - d0) / (0.02 * Rs))
        E += (band * edge * 0.55)[..., None] * ICE
    fl = pulse(t, T_BREAK + 0.08, 0.12, 0.55)                                    # the flare where the light breaks
    if fl > 0.002:
        px, py = cx - Rs * math.cos(SANG), cy + Rs * math.sin(SANG)
        r2 = (xx - px) ** 2 + (yy - py) ** 2
        core = np.exp(-r2 / (2 * (0.03 * Rs) ** 2)) * 3.0 + np.exp(-r2 / (2 * (0.22 * Rs) ** 2)) * 0.6
        streak = np.exp(-((yy - py) / (0.006 * FH)) ** 2) * np.exp(-np.abs(xx - px) / (0.35 * FW)) * 0.9
        E += (core * fl)[..., None] * WHITE + (streak * fl)[..., None] * ICE
    if t >= 5.0:                                                                  # the sweep's bright edge on the letters
        E += (np.exp(-((xx - xsw) / (0.012 * FW)) ** 2) * tx.max(2) * 1.4 * (1 - sstep(6.2, 6.5, t)))[..., None] * WHITE
    st = 1 - sstep(4.8, 6.0, t)                                                   # a few faint stars
    if st > 0:
        for (x0, y0, b) in STARS:
            x = (x0 - 4 * t) % FW; y = y0
            xi, yi = int(x), int(y)
            if 0 <= xi < FW - 1 and 0 <= yi < FH - 1 and not (d0[yi, xi] < Rs * 1.02):
                E[yi:yi + 2, xi:xi + 2] += b * st * ICE * (0.5 if FW < 1600 else 1.0)
    if E.max() > 0:
        E = E + blur(E, FW * 0.004) * 0.6 + blur(E, FW * 0.02) * 0.5
    out = 1 - (1 - clamp(base)) * (1 - clamp(E))
    Image.fromarray((clamp(out) * 255 + 0.5).astype(np.uint8)).save(os.path.join(a.out, f"f{fr:04d}.png"))
print("frames", len(list(frames)), "break at", round(T_BREAK, 2), "s")
