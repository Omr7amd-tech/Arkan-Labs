"""Arkan Labs: five film concepts, round two. The crescent is never swapped or masked in: it comes out of the scene's own
logic (a real occluding body, a compass construction, a moonrise), among the stars, in the language of the hilal.
  blender -b -P concepts2.py -- --concept 1..5 --dir OUT [--w 480 --h 270 --samples 8]
  1 Hilal      dusk over the dunes; the stars come out and the crescent rises from behind the dune as the camera climbs
  2 Eclipse    a full woven moon among the stars; a dark body slides across and leaves the crescent, a flare at the horn
  3 Geometer   an Islamic compass construction: circle, eight divisions, the eight-pointed star, the second circle; the
               threads are drawn inside the lune the two circles make; the construction fades; its arc on the dark side
               stays as the hairline
  4 Orbits     stars fall into orbit round a dark new moon, each leaving a woven trail; its shadow hides all but the crescent
  5 Dome       inside a dome of eight-pointed stars (the heavens); we rise through its oculus to the crescent in the sky
"""
import bpy, math, sys, argparse, random, pathlib
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--concept", type=int, default=1); ap.add_argument("--dir", default="/tmp/c")
ap.add_argument("--w", type=int, default=480); ap.add_argument("--h", type=int, default=270)
ap.add_argument("--samples", type=int, default=8); ap.add_argument("--only", type=int, nargs="*", default=None)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = a.concept
random.seed(11 + C)
TAU = 2 * math.pi
ANG, OFF, RD, SOFT = 35, 0.36, 0.88, 0.035
SX, SZ = OFF * math.cos(math.radians(ANG)), OFF * math.sin(math.radians(ANG))
BLUE, LIGHT, ICE, WHITE, HAIR = "#5B8CFF", "#7FA6FF", "#CFE0FB", "#F2F6FF", "#B8CDFF"
FPS = 24
# the shared helpers (materials, curves, the mark's strands, camera) from concepts.py
src = (pathlib.Path(__file__).parent / "concepts.py").read_text()
exec(src[src.index("def lin("):src.index("FINAL = ")], globals())


def shadowed(x, z):
    return (x - SX) ** 2 + (z - SZ) ** 2 <= RD * RD


def runs(pts, keep):
    """The contiguous runs of a closed loop of points that satisfy keep (the loop is cut where it leaves)."""
    flags = [keep(p) for p in pts]
    if all(flags): return [pts + [pts[0]]]
    if not any(flags): return []
    i0 = flags.index(False); n = len(pts); out, cur = [], []
    for k in range(1, n + 1):
        j = (i0 + k) % n
        if flags[j]: cur.append(pts[j])
        elif cur: out.append(cur); cur = []
    if cur: out.append(cur)
    return [r for r in out if len(r) > 2]


def lune_arcs(mats, parent=None, y=0.0):
    """The mark as it is drawn: each strand of the moon kept only where the shadow does not fall. Returns (kind, R, ob)."""
    obs = []
    for kind, R, amp, w, ph in moon_spec():
        for r in runs(woven_pts(R, amp, w, ph), lambda p: not shadowed(p[0], p[2])):
            obs.append((kind, R, poly([(p[0], p[1] + y, p[2]) for p in r], DEPTH[kind], mats[kind], parent=parent)))
    return obs


def plain_mats(gain=None, boost=1.0):
    return {"rim_ice": emit(ICE, 4.6 * boost, gain), "rim": emit(BLUE, 2.6 * boost, gain), "fill": emit(BLUE, 1.7 * boost, gain)}


def hair_arc(gain, parent=None, y=-0.06):
    ring = [(math.cos(t), y, math.sin(t)) for t in (TAU * i / 600 for i in range(600))]
    m = emit(HAIR, 1.6, gain)
    return [poly(r, 0.0042, m, parent=parent) for r in runs(ring, lambda p: shadowed(p[0], p[2]))]


def disc(cx, cz, r, y, mat, parent=None):
    bpy.ops.mesh.primitive_circle_add(vertices=160, radius=r, fill_type="NGON", location=(cx, y, cz), rotation=(math.pi / 2, 0, 0))
    ob = bpy.context.object; ob.data.materials.append(mat)
    if parent: ob.parent = parent
    return ob


def stars(n, gain=None, xr=16, z0=-9, z1=12, y0=6, y1=26):
    mats = [emit(c, s, gain) for c, s in ((WHITE, 6.0), (ICE, 4.0), (LIGHT, 3.0), (WHITE, 2.0))]
    for i in range(n):
        y = random.uniform(y0, y1); k = random.random() ** 2.2
        ball((random.uniform(-xr, xr) * (y + 8) / 20, y, random.uniform(z0, z1) * (y + 8) / 20), (0.012 + 0.03 * k) * (y + 8) / 20,
             mats[min(3, int((1 - k) * 4))])


def draw(ob, s, e, start=None):
    cd = ob.data; cd.bevel_factor_mapping_start = cd.bevel_factor_mapping_end = "SPLINE"
    keys(cd, "bevel_factor_end", [(s, 0.0), (e, 1.0)])
    if start: keys(cd, "bevel_factor_start", start)


F = 144
glossy = False

# ------------------------------------------------------------------------------------------------ 1 hilal
if C == 1:
    F = 150
    camera([(1, (0.0, -11.0, -1.15)), (60, (0, -10.0, -0.7)), (128, (0, -8, 0))],
           tgt_keys=[(1, (0, 0, -1.25)), (60, (0, 0, -0.9)), (128, (0, 0, 0))], lens_keys=[(1, 32), (128, 50)])
    # the sky's last light, low on the horizon
    m = bpy.data.materials.new("sky"); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL": nt.nodes.remove(nd)
    N = Nodes(nt); geo = N.n("ShaderNodeNewGeometry"); sep = N.n("ShaderNodeSeparateXYZ"); N.L(geo.outputs["Position"], sep.inputs[0])
    g = N.math("POWER", N.remap(sep.outputs["Z"], 7.0, -3.5), 2.2)
    e = N.n("ShaderNodeEmission"); e.inputs["Color"].default_value = lin("#1D3A8A")
    N.put(e.inputs["Strength"], N.math("MULTIPLY", g, N.keyed([(1, 0.9), (70, 0.45), (140, 0.18)]))); N.L(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 60, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(m)
    stars(420, gain=[(1, 0), (20, 0), (90, 1)], z0=-3, z1=14)
    # dunes: black silhouettes, their crests just catching the light
    for y, base, amp, seed, cs in ((-3.2, -1.55, 0.35, 1, 0.5), (3.0, -1.9, 0.6, 2, 0.28), (14, -2.6, 1.3, 3, 0.16)):
        rnd = random.Random(seed); xs = [-40 + i * 0.25 for i in range(321)]
        ph1, ph2 = rnd.uniform(0, TAU), rnd.uniform(0, TAU)
        top = [base + amp * (0.6 * math.sin(x * 0.23 + ph1) + 0.4 * math.sin(x * 0.61 + ph2)) for x in xs]
        verts = [(x, y, z) for x, z in zip(xs, top)] + [(x, y, -40) for x in xs]; n = len(xs)
        faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        me = bpy.data.meshes.new("dune"); me.from_pydata(verts, [], faces); ob = bpy.data.objects.new("dune", me)
        sc.collection.objects.link(ob); me.materials.append(black())
        poly([(x, y - 0.01, z) for x, z in zip(xs, top)], 0.006, emit(LIGHT, cs, [(1, 1), (80, 0.6), (140, 0.25)]))
    moonp = bpy.data.objects.new("moon", None); sc.collection.objects.link(moonp)
    keys(moonp, "location", [(1, (0.75, 0, -2.75)), (118, (0, 0, 0))])
    lune_arcs(plain_mats(), parent=moonp); hair_arc(None, parent=moonp)
    disc(0, 0, 1.0, 0.07, black(), parent=moonp)

# ------------------------------------------------------------------------------------------------ 2 eclipse
elif C == 2:
    F = 144
    camera([(1, (0.5, -16, 0.7)), (124, (0, -8, 0))], lens_keys=[(1, 50)])
    stars(460)
    full = plain_mats(gain=[(1, 0), (8, 0), (36, 1.3), (100, 1.3), (124, 1.0)])
    for kind, R, amp, w, ph in moon_spec(): poly(woven_pts(R, amp, w, ph), DEPTH[kind], full[kind], cyclic=True)
    disc(0, 0, 1.0, 0.07, black())
    k = 7.9 / 8
    occ = disc(0, 0, RD * k, -0.1, black())
    keys(occ, "location", [(1, (SX * 6.5, -0.1, SZ * 6.5)), (34, (SX * 6.5, -0.1, SZ * 6.5)), (104, (SX * k, -0.1, SZ * k))])
    tx, tz = tips()[0]
    ball((tx, -0.15, tz), 0.028, emit(WHITE, 1.0, [(1, 0), (96, 0), (103, 80), (112, 6), (124, 0)]))
    poly([(tx - 2.8, -0.15, tz), (tx + 2.8, -0.15, tz)], 0.004, emit(ICE, 1.0, [(1, 0), (96, 0), (103, 24), (118, 0)]))
    hair_arc([(1, 0), (104, 0), (128, 1)], y=-0.14)

# ------------------------------------------------------------------------------------------------ 3 geometer
elif C == 3:
    F = 150
    camera([(1, (0.25, -10.5, 0.35)), (130, (0, -8, 0))], lens_keys=[(1, 50)])
    stars(160, gain=[(1, 0), (40, 0), (120, 0.5)])
    con = emit(ICE, 0.9, [(1, 1), (98, 1), (126, 0)]); faint = emit(LIGHT, 0.45, [(1, 1), (98, 1), (126, 0)])
    y = -0.02
    def circ(cx, cz, r, n=360, a0=0.0): return [(cx + r * math.cos(a0 + TAU * i / n), y, cz + r * math.sin(a0 + TAU * i / n)) for i in range(n + 1)]
    ball((0, y, 0), 0.012, emit(WHITE, 4, [(1, 0), (3, 1), (98, 1), (120, 0)]))
    draw(poly(circ(0, 0, 1.0, a0=math.radians(215)), 0.003, con), 6, 30)                   # the moon's circle
    for i, rr in enumerate(hair_arc(None)): draw(rr, 14, 26)                                  # its arc on the dark side stays
    for i in range(4):                                                                       # eight divisions
        t = i * math.pi / 4; draw(poly([(-1.25 * math.cos(t), y, -1.25 * math.sin(t)), (1.25 * math.cos(t), y, 1.25 * math.sin(t))], 0.0025, con), 22 + 3 * i, 36 + 3 * i)
    for off in (0, math.pi / 4):                                                             # two squares: the eight-pointed star
        sq = [(math.cos(off + q * math.pi / 2), y, math.sin(off + q * math.pi / 2)) for q in range(5)]
        draw(poly(sq, 0.003, con), 34 + (8 if off else 0), 52 + (8 if off else 0))
    draw(poly(circ(0, 0, 0.7654), 0.0025, con), 50, 64)
    for R2, a0 in ((2.3, 0.0), (2.3, math.pi / 8)):                                           # the pattern around it
        for off in (0, math.pi / 4):
            sq = [(R2 * math.cos(a0 + off + q * math.pi / 2), y + 0.3, R2 * math.sin(a0 + off + q * math.pi / 2)) for q in range(5)]
            draw(poly(sq, 0.003, faint), 40, 66)
    draw(poly(circ(0, 0, 2.3), 0.003, faint), 38, 62); draw(poly(circ(0, 0, 1.76), 0.003, faint), 46, 66)
    tx, tz = tips()[0]                                                                       # the second circle, swung from its centre
    ball((SX, y, SZ), 0.012, emit(WHITE, 4, [(1, 0), (56, 0), (58, 1), (98, 1), (120, 0)]))
    draw(poly([(SX, y, SZ), (tx, y, tz)], 0.0025, con), 58, 64)
    draw(poly(circ(SX, SZ, RD, a0=math.atan2(tz - SZ, tx - SX)), 0.003, con), 62, 80)
    mats = plain_mats()
    for kind, R, ob in lune_arcs(mats):                                                      # the threads, horn to horn, outside in
        s = 72 + (1 - R) * 44 + (random.uniform(0, 6) if kind == "fill" else random.uniform(0, 10)); draw(ob, s, s + 22)

# ------------------------------------------------------------------------------------------------ 4 orbits
elif C == 4:
    F = 150
    camera([(1, (1.3, -5.2, 1.7)), (70, (0.6, -6.6, 0.8)), (126, (0, -8, 0))], lens_keys=[(1, 32), (126, 50)])
    stars(380)
    disc(0, 0, 1.0, 0.07, black())                                                           # the new moon's dark body
    k = 7.9 / 8; disc(SX * k, SZ * k, RD * k, -0.1, black())                                 # its shadow, in front of the orbits
    hair_arc([(1, 0), (100, 0), (130, 1)], y=-0.12)
    mats = {c: emit(c, s) for c, s in ((ICE, 4.6), (BLUE, 2.6), (LIGHT, 2.0))}
    starm = emit(WHITE, 14.0)
    for kind, R, amp, w, ph in moon_spec():
        a0 = random.uniform(0, TAU); r0 = random.uniform(2.2, 6.5); y0 = random.uniform(-2.5, 3.0); turns = random.uniform(0.6, 1.3)
        fly = []
        for j in range(120):                                                                 # falling in, spiralling to its orbit
            u = j / 119; t = a0 - TAU * turns * (1 - u); r = R + (r0 - R) * (1 - u) ** 1.6
            fly.append((r * math.cos(t) + 0.0, y0 * (1 - u) ** 1.4, r * math.sin(t)))
        ring = woven_pts(R, amp, w, ph, a0=a0)
        pts = fly + ring + [ring[0]]
        lf = sum((Vector(pts[j + 1]) - Vector(pts[j])).length for j in range(119)); p0 = lf / (lf + TAU * R)
        col = ICE if kind == "rim_ice" else (BLUE if kind == "rim" or random.random() < 0.8 else LIGHT)
        ob = poly(pts, DEPTH[kind], mats[col]); cd = ob.data; cd.bevel_factor_mapping_start = cd.bevel_factor_mapping_end = "SPLINE"
        s = random.uniform(4, 44); e = min(s + random.uniform(56, 72), 120)
        st = ball(pts[0], 0.022, starm)
        for f in range(int(s), int(e) + 3, 2):
            u = min(1, max(0, (f - s) / (e - s))); u = u * u * (3 - 2 * u)
            cd.bevel_factor_end = u; cd.keyframe_insert("bevel_factor_end", frame=f)
            v = min(1, max(0, (u - 0.12) / 0.88)); cd.bevel_factor_start = p0 * v * v * (3 - 2 * v); cd.keyframe_insert("bevel_factor_start", frame=f)
            st.location = pts[min(len(pts) - 1, int(u * (len(pts) - 1)))]; st.keyframe_insert("location", frame=f)
        keys(st, "scale", [(1, (1, 1, 1)), (e - 4, (1, 1, 1)), (e + 4, (0.001, 0.001, 0.001))])
        if s > 2: keys(st, "scale", [(1, (0.001,) * 3), (s - 1, (0.001,) * 3), (s + 3, (1, 1, 1))])

# ------------------------------------------------------------------------------------------------ 5 dome
else:
    F = 150
    camera([(1, (0, -19.5, 0.0)), (96, (0, -12.2, 0.0)), (132, (0, -8, 0))],
           tgt_keys=[(1, (0, -12, 0)), (96, (0, 0, 0))], lens_keys=[(1, 13), (96, 26), (132, 50)])
    domep = bpy.data.objects.new("dome", None); sc.collection.objects.link(domep); domep.location = (0, -17, 0)
    keys(domep, "rotation_euler", [(1, (0, 0, 0)), (150, (0, math.radians(50), 0))])
    stars(420)
    lune_arcs(plain_mats()); hair_arc(None); disc(0, 0, 1.0, 0.07, black())
    Cy, Rd = -17.0, 5.0
    def P(th, ph): th, ph = math.radians(th), math.radians(ph); return (Rd * math.sin(th) * math.cos(ph), Rd * math.cos(th), Rd * math.sin(th) * math.sin(ph))
    rib = emit(LIGHT, 1.8, [(1, 0), (6, 0), (30, 1)]); band = emit(ICE, 2.6, [(1, 0), (6, 0), (34, 1)]); rim = emit(ICE, 5.0, [(1, 0), (2, 0), (20, 1)])
    for k in range(16):                                                                      # the ribs, rising to the oculus
        draw(poly([P(th, k * 22.5) for th in range(90, 11, -2)], 0.012, rib, parent=domep), 4 + k % 4, 40 + k % 4)
    for th in (90, 68, 48, 30):
        draw(poly([P(th, ph) for ph in range(0, 361, 2)], 0.012, band, parent=domep), 4 + (90 - th) // 3, 30 + (90 - th) // 3)
    draw(poly([P(12, ph) for ph in range(0, 361, 2)], 0.02, rim, parent=domep), 30, 52)
    for (t_in, t_out), off in (((68, 88), 0.0), ((48, 66), 11.25), ((30, 46), 0.0), ((14, 28), 11.25)):   # eight-pointed stars, band by band
        pts = [P(t_out if q % 2 == 0 else t_in, off + q * 22.5) for q in range(17)]
        draw(poly(pts, 0.014, band, parent=domep), 10 + (90 - t_out) // 2, 44 + (90 - t_out) // 2)
        for q in range(8):                                                                   # the star's inner square lines
            draw(poly([P(t_out, off + q * 45), P(t_out, off + q * 45 + 90)], 0.008, rib, parent=domep), 20 + (90 - t_out) // 2, 50 + (90 - t_out) // 2)

# ------------------------------------------------------------------------------------------------ render
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x, sc.render.resolution_y = a.w, a.h
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, F
if a.only:
    for f in a.only:
        sc.frame_set(f); sc.render.filepath = f"{a.dir.rstrip('/')}/f{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = a.dir.rstrip("/") + "/f"; bpy.ops.render.render(animation=True)
print("DONE concept", C, F, "frames")
