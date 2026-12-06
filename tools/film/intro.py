"""Arkan Labs: the website's opening film. An eclipse rises into the crescent, the crescent takes its place, ARKAN LABS is
revealed by a sweep of light, and it holds on the logo; then a seamless loop on the logo, where a soft light passes along
the crescent. The mark is never redrawn: the light reveals the brand's own files (brand/arkan-mark.png for the crescent,
drawn at twice the logo's resolution, and brand/arkan-logo.png for the words, at the logo's own positions).

  python3 tools/film/intro.py OUT_DIR --shape wide|tall --part intro|loop [--w W --h H] [--only F ...]

  wide: 2880 x 1216 (computers, tablets lying down; the page covers the screen with it, so the logo stays inside the part
        every screen keeps: half the frame's width, which a 4:3 tablet still shows whole)
  tall: 1440 x 2560 (phones held upright; the logo across 72% of the width, which a 19.5:9 phone still shows whole)
Frames are PNG, numbered from 0001; tools/film/encode.sh makes every version for the site from them.

The intro (8 s): 0-2.4 a total eclipse, only a ring of light round the dark disc and a few faint stars; ~2.9 the light
breaks the lower left edge (the flare); 2.4-4.5 the shadow slides off up and to the right and the crescent fills in;
4.2-4.8 the hairline on the dark side; 4.6-5.8 the crescent glides to its place; 5.85-7.2 ARKAN LABS; then the logo.
The loop (8 s): the logo, still; once, a soft light passes along the crescent's lit rim, from horn to horn.
"""
import os, math, argparse, random
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--shape", default="wide"); ap.add_argument("--part", default="intro")
ap.add_argument("--w", type=int, default=0); ap.add_argument("--h", type=int, default=0); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--only", type=int, nargs="*", default=None)
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WIDE = a.shape == "wide"
FW, FH = (a.w or (2880 if WIDE else 1440)), (a.h or (1216 if WIDE else 2560))
FPS = a.fps
DUR = 8.0
N = int(round(DUR * FPS))

# ------------------------------------------------------------------------------------------------ the brand's files
logo = Image.open(os.path.join(ROOT, "brand", "arkan-logo.png")).convert("RGB")
LW, LH = logo.size
# measured from the files. The logo: the mark's circle, and where the words are. The mark file: its circle (it is the
# logo's mark at about twice the resolution). The shadow, fit to the mark's own pixels: radius 0.77, centre 0.39 of the
# radius up and to the right at 35 degrees.
LCX, LCY, LR = 543.0, 395.0, 189.0
MCX, MCY, MR = 536.0, 501.0, 375.25
SANG, SOFF, SRAD = math.radians(35), 0.39, 0.77
SPLIT, TX0, TX1, CX0 = 780, 816, 2121, 347
text_arr = np.asarray(logo).copy(); text_arr[:, :SPLIT] = 0
TEXT = Image.fromarray(text_arr)
MARK = Image.open(os.path.join(ROOT, "brand", "arkan-mark.png")).convert("RGB")

SF = (0.50 if WIDE else 0.72) * FW / (TX1 - CX0)          # the logo's final scale (logo-file pixels to frame pixels)
OX = FW / 2 - (CX0 + TX1) / 2 * SF; OY = FH / 2 - LCY * SF
FCX, FCY, FR = OX + LCX * SF, OY + LCY * SF, LR * SF        # the crescent's final place and radius in the frame
BIG = (0.28 * FH) if WIDE else (0.31 * FW)                  # its radius while the eclipse plays, in the middle


def place(img, s, cx, cy, ax, ay):
    return np.asarray(img.transform((FW, FH), Image.AFFINE, (1 / s, 0, ax - cx / s, 0, 1 / s, ay - cy / s), resample=Image.BICUBIC)).astype(np.float32) / 255


def clamp(x, lo=0.0, hi=1.0): return np.minimum(hi, np.maximum(lo, x))
def ease(t): t = min(1.0, max(0.0, t)); return t * t * t * (t * (6 * t - 15) + 10)
def sstep(e0, e1, x): t = clamp((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t)
def pulse(t, t0, rise, fall): return 0.0 if t < t0 - rise else (ease((t - t0 + rise) / rise) if t < t0 else math.exp(-(t - t0) / fall))


def blur(img, r):
    """Soft light: an approximately Gaussian blur of radius r pixels, worked at a quarter of the size (it is all soft)."""
    k = 4; h, w = img.shape[:2]; hh, ww = h // k, w // k
    small = img[:hh * k, :ww * k].reshape(hh, k, ww, k, 3).mean(axis=(1, 3))
    rb = max(1, int(r / k)); out = small
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.pad(out, [(rb + 1, rb) if i == ax else (0, 0) for i in range(3)], mode="edge"), axis=ax)
            out = (np.take(c, np.arange(2 * rb + 1, c.shape[ax]), axis=ax) - np.take(c, np.arange(0, c.shape[ax] - 2 * rb - 1), axis=ax)) / (2 * rb + 1)
    up = np.stack([np.asarray(Image.fromarray(out[..., i].astype(np.float32), mode="F").resize((w, h), Image.BILINEAR)) for i in range(3)], axis=-1)
    return up


ICE = np.array([0.81, 0.88, 0.98], np.float32); BLUE = np.array([0.36, 0.55, 1.0], np.float32); WHITE = np.ones(3, np.float32)
yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
U = FH if WIDE else FW                                       # the frame's short side: the unit for sizes of light
rng = random.Random(5)
STARS = [(rng.uniform(0, FW), rng.uniform(0, FH), rng.uniform(0.15, 0.55)) for _ in range(90)]
TXT = place(TEXT, SF, OX, OY, 0, 0)                          # the words, in their final place

T_RISE0, T_RISE1 = 2.35, 4.5
def shadow(t):
    e = ease((t - T_RISE0) / (T_RISE1 - T_RISE0))
    return SOFF * e, 1.06 + (SRAD - 1.06) * e
T_BREAK = next(T_RISE0 + i / 1000 for i in range(5000) if (lambda o, r: r - o < 1.0)(*shadow(T_RISE0 + i / 1000)))


def screen(base, E):
    if E is not None and E.max() > 0:
        E = E + blur(E, 0.006 * U) * 0.6 + blur(E, 0.03 * U) * 0.5
        return 1 - (1 - clamp(base)) * (1 - clamp(E))
    return clamp(base)


def intro(t):
    # where the crescent is: in the middle and large, slowly closing in; then it glides to its place in the logo
    big = BIG * (0.93 + 0.07 * ease(t / 4.6))
    g = ease((t - 4.6) / 1.2)
    Rs = big + (FR - big) * g
    cx = FW / 2 + (FCX - FW / 2) * g; cy = FH / 2 + (FCY - FH / 2) * g
    o, rr = shadow(t)
    sx, sy = cx + o * Rs * math.cos(SANG), cy - o * Rs * math.sin(SANG)
    d0 = np.hypot(xx - cx, yy - cy); ds = np.hypot(xx - sx, yy - sy)
    lit = sstep(rr * Rs - 0.025 * Rs, rr * Rs + 0.025 * Rs, ds)
    mask = lit + (1 - lit) * ease((t - 4.2) / 0.6)
    base = place(MARK, Rs / MR, cx, cy, MCX, MCY) * mask[..., None]
    # the words: a sweep of light from left to right
    wv = 0.05 * FW if WIDE else 0.09 * FW
    xs0, xs1 = OX + (TX0 - 30) * SF, OX + TX1 * SF + 1.3 * wv
    xsw = xs0 + (xs1 - xs0) * ease((t - 5.85) / 1.35)
    if t >= 5.85: base = base + TXT * clamp((xsw - xx) / wv)[..., None]
    # light that is not the logo: all of it gone before the last frame
    E = np.zeros((FH, FW, 3), np.float32)
    cor = sstep(0.4, 2.0, t) * (1 - sstep(2.6, 4.2, t))
    if cor > 0:
        ang = np.arctan2(yy - cy, xx - cx); toward = 0.55 + 0.45 * np.cos(ang - math.atan2(math.sin(SANG), -math.cos(SANG)))
        ring = np.exp(-((d0 - Rs) / (0.010 * Rs)) ** 2) * 0.9 + np.exp(-np.maximum(0, d0 - Rs) / (0.10 * Rs)) * (d0 > Rs * 0.995) * 0.22
        E += (ring * toward * cor)[..., None] * (0.6 * ICE + 0.4 * BLUE)
    edge = sstep(T_BREAK - 0.1, T_BREAK + 0.3, t) * (1 - sstep(3.9, 4.7, t))
    if edge > 0:
        band = np.exp(-((ds - rr * Rs) / (0.035 * Rs)) ** 2) * clamp((Rs * 1.01 - d0) / (0.02 * Rs))
        E += (band * edge * 0.55)[..., None] * ICE
    fl = pulse(t, T_BREAK + 0.08, 0.12, 0.55)
    if fl > 0.002:
        px, py = cx - Rs * math.cos(SANG), cy + Rs * math.sin(SANG)
        r2 = (xx - px) ** 2 + (yy - py) ** 2
        core = np.exp(-r2 / (2 * (0.03 * Rs) ** 2)) * 3.0 + np.exp(-r2 / (2 * (0.22 * Rs) ** 2)) * 0.6
        streak = np.exp(-((yy - py) / (0.006 * U)) ** 2) * np.exp(-np.abs(xx - px) / (0.35 * max(FW, U * 1.2))) * 0.9
        E += (core * fl)[..., None] * WHITE + (streak * fl)[..., None] * ICE
    if t >= 5.85:
        E += (np.exp(-((xx - xsw) / (0.012 * max(FW, U * 1.6))) ** 2) * TXT.max(2) * 1.4 * (1 - sstep(7.0, 7.3, t)))[..., None] * WHITE
    st = 1 - sstep(4.8, 6.0, t)
    if st > 0:
        dot = max(2, int(U / 600))
        for (x0, y0, b) in STARS:
            x = (x0 - 4 * t * U / 720) % FW; xi, yi = int(x), int(y0)
            if 0 <= xi < FW - dot and 0 <= yi < FH - dot and not (d0[yi, xi] < Rs * 1.02):
                E[yi:yi + dot, xi:xi + dot] += b * st * ICE * 0.5
    return screen(base, E)


FINAL_MARK = place(MARK, FR / MR, FCX, FCY, MCX, MCY)
FINAL = FINAL_MARK + TXT
# the crescent's two horns, on its rim: the light of the loop runs along the lit rim from one to the other
_x = (1 - SRAD ** 2 + SOFF ** 2) / (2 * SOFF); _h = math.sqrt(1 - _x * _x)
_u = (math.cos(SANG), -math.sin(SANG)); _p = (math.sin(SANG), math.cos(SANG))
TH0 = math.atan2(_x * _u[1] - _h * _p[1], _x * _u[0] - _h * _p[0])
TH1 = math.atan2(_x * _u[1] + _h * _p[1], _x * _u[0] + _h * _p[0])
SPAN = (TH0 - TH1) % (2 * math.pi)                                       # from the upper horn, round the left, to the lower


def loop(t):
    env = math.sin(math.pi * min(1, max(0, (t - 1.2) / 5.6))) ** 2       # once, in the middle; nothing at either end
    if env <= 1e-4: return clamp(FINAL)
    th = TH0 - SPAN * ease((t - 1.2) / 5.6)
    ang = np.arctan2(yy - FCY, xx - FCX); d0 = np.hypot(xx - FCX, yy - FCY)
    da = np.angle(np.exp(1j * (ang - th)))
    glint = np.exp(-(da / 0.22) ** 2) * np.exp(-((d0 - 0.93 * FR) / (0.12 * FR)) ** 2)
    E = (glint * FINAL_MARK.max(2) * 0.9 * env)[..., None] * ICE
    return screen(FINAL, E)


frames = a.only or range(1, N + 1)
for fr in frames:
    t = (fr - 1) / FPS
    out = intro(t) if a.part == "intro" else loop(t)
    Image.fromarray((clamp(out) * 255 + 0.5).astype(np.uint8)).save(os.path.join(a.out, f"{fr:04d}.png"))
print(a.shape, a.part, FW, "x", FH, len(list(frames)), "frames; the light breaks at", round(T_BREAK, 2), "s")
