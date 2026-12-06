"""Arkan Labs: five film concepts, each ending on the chosen mark (the woven crescent, the hairline on its dark side).
Low-resolution demos to choose a direction:  blender -b -P concepts.py -- --concept 1..5 --dir OUT [--w 640 --h 360 --samples 8]
  1 Eclipse   a blazing full moon with a corona; a black disc slides across, a flare at the tip, the crescent is left
  2 Loom      threads of light streak in from all round the camera and wind into the crescent as the camera pulls back
  3 Pillars   nine pillars of light rise from a black mirror floor; the camera cranes up as they feed the moon's rim
  4 Orbit     a globe woven of light turns in the sun; the camera orbits it until the lit limb is the crescent
  5 Ignition  a flash and a shockwave, then a spiral of threads that spins down and locks into the crescent
"""
import bpy, math, sys, argparse, random
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--concept", type=int, default=1); ap.add_argument("--dir", default="/tmp/c")
ap.add_argument("--w", type=int, default=640); ap.add_argument("--h", type=int, default=360)
ap.add_argument("--samples", type=int, default=8); ap.add_argument("--only", type=int, nargs="*", default=None)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
random.seed(7 + a.concept)

TAU = 2 * math.pi
# the mark: the moon has radius 1 in the XZ plane (facing the camera at -Y); its shadow is a disc of radius RD whose
# centre sits OFF from the moon's centre, up and to the right at ANG degrees (as in the brand files)
ANG, OFF, RD, SOFT = 35, 0.36, 0.88, 0.035
SX, SZ = OFF * math.cos(math.radians(ANG)), OFF * math.sin(math.radians(ANG))
BLUE, LIGHT, ICE, WHITE, HAIR = "#5B8CFF", "#7FA6FF", "#CFE0FB", "#F2F6FF", "#B8CDFF"
FPS = 24


def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)


# ------------------------------------------------------------------------------------------------ materials
class Nodes:
    def __init__(self, nt): self.nt = nt

    def n(self, t, **kw):
        nd = self.nt.nodes.new(t)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd

    def L(self, a_, b): self.nt.links.new(a_, b)

    def put(self, sock, v):
        if isinstance(v, (int, float)): sock.default_value = v
        else: self.L(v, sock)

    def math(self, op, x, y=None, clamp=False):
        m = self.n("ShaderNodeMath", operation=op, use_clamp=clamp); self.put(m.inputs[0], x)
        if y is not None: self.put(m.inputs[1], y)
        return m.outputs[0]

    def keyed(self, keys):
        v = self.n("ShaderNodeValue").outputs[0]
        for f, x in keys:
            v.default_value = x; v.keyframe_insert("default_value", frame=f)
        return v

    def remap(self, x, a0, a1):
        m = self.n("ShaderNodeMapRange", clamp=True); self.put(m.inputs["Value"], x)
        m.inputs["From Min"].default_value = a0; m.inputs["From Max"].default_value = a1
        return m.outputs["Result"]


def emit(color, strength, gain=None, mask=None, maskk=None, earth=0.0, sun=None, see_through=True):
    """Light. mask: None, 'cres' (lit only on the crescent; earth keeps a little on the dark side) or 'dark' (only on the
    dark side: the hairline). maskk: keys blending the mask in (0 = no mask, 1 = the mark). sun: a light direction; the
    3D terminator of a sphere at the origin. Dark parts turn see-through so they never hide what is behind them."""
    m = bpy.data.materials.new("e"); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL": nt.nodes.remove(nd)
    N = Nodes(nt)
    tot = N.keyed(gain) if gain else 1.0
    tot = N.math("MULTIPLY", tot, strength)
    if mask or sun:
        geo = N.n("ShaderNodeNewGeometry")
    if mask:
        sep = N.n("ShaderNodeSeparateXYZ"); N.L(geo.outputs["Position"], sep.inputs[0])
        cb = N.n("ShaderNodeCombineXYZ"); N.L(sep.outputs["X"], cb.inputs["X"]); N.L(sep.outputs["Z"], cb.inputs["Y"])
        d = N.n("ShaderNodeVectorMath", operation="DISTANCE"); N.L(cb.outputs[0], d.inputs[0]); d.inputs[1].default_value = (SX, SZ, 0)
        lit = N.remap(d.outputs["Value"], RD - SOFT, RD + SOFT)
        mv = N.math("ADD", earth, N.math("MULTIPLY", lit, 1 - earth)) if mask == "cres" else N.math("SUBTRACT", 1.0, lit)
        if maskk:
            k = N.keyed(maskk); mv = N.math("ADD", 1.0, N.math("MULTIPLY", N.math("SUBTRACT", mv, 1.0), k))
        tot = N.math("MULTIPLY", tot, mv)
    if sun:
        nv = N.n("ShaderNodeVectorMath", operation="NORMALIZE"); N.L(geo.outputs["Position"], nv.inputs[0])
        dp = N.n("ShaderNodeVectorMath", operation="DOT_PRODUCT"); N.L(nv.outputs[0], dp.inputs[0]); dp.inputs[1].default_value = sun
        lit3 = N.math("ADD", 0.012, N.math("MULTIPLY", N.remap(dp.outputs["Value"], -0.04, 0.22), 0.988))
        tot = N.math("MULTIPLY", tot, lit3)
    e = N.n("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color); N.put(e.inputs["Strength"], tot)
    out = e.outputs[0]
    if see_through:
        fac = N.math("MULTIPLY", tot, 40.0, clamp=True)
        mx = N.n("ShaderNodeMixShader"); tr = N.n("ShaderNodeBsdfTransparent")
        N.L(fac, mx.inputs[0]); N.L(tr.outputs[0], mx.inputs[1]); N.L(out, mx.inputs[2]); out = mx.outputs[0]
    N.L(out, nt.nodes["Material Output"].inputs["Surface"])
    return m


def black(fade=None):
    """An opaque black surface (it hides what is behind it); fade: keys to make it see-through (0)."""
    m = bpy.data.materials.new("black"); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL": nt.nodes.remove(nd)
    N = Nodes(nt); e = N.n("ShaderNodeEmission"); e.inputs["Strength"].default_value = 0.0
    out = e.outputs[0]
    if fade:
        mx = N.n("ShaderNodeMixShader"); tr = N.n("ShaderNodeBsdfTransparent")
        N.L(N.keyed(fade), mx.inputs[0]); N.L(tr.outputs[0], mx.inputs[1]); N.L(out, mx.inputs[2]); out = mx.outputs[0]
    N.L(out, nt.nodes["Material Output"].inputs["Surface"])
    return m


# ------------------------------------------------------------------------------------------------ geometry
def poly(pts, depth, mat, cyclic=False, parent=None, name="c"):
    cd = bpy.data.curves.new(name, "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = depth; cd.bevel_resolution = 1
    sp = cd.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p[0], p[1], p[2], 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cd); sc.collection.objects.link(ob); cd.materials.append(mat)
    if parent: ob.parent = parent
    return ob


def woven_pts(R, amp, waves, ph, N=None, a0=0.0, turns=1.0):
    N = N or max(160, int(420 * R)); out = []
    for i in range(N):
        t = a0 + TAU * turns * i / N; r = R + amp * math.sin(waves * t + ph)
        out.append((r * math.cos(t), amp * math.cos(waves * t + ph), r * math.sin(t)))
    return out


def moon_spec():
    """The strands of the mark: nine woven rim threads, then the face, ring by ring, three threads a ring."""
    spec = [("rim_ice" if k == 0 else "rim", 1.0, 0.05, 11, k * TAU / 9) for k in range(9)]
    r = 0.94
    while r > 0.08:
        for k in range(3): spec.append(("fill", r, 0.026, max(5, int(13 * r)), k * TAU / 3))
        r -= 0.05
    return spec


DEPTH = {"rim_ice": 0.0065, "rim": 0.0065, "fill": 0.0042}


def moon_mats(gain=None, maskk=None, boost=1.0):
    return {"rim_ice": emit(ICE, 4.6 * boost, gain, "cres", maskk, 0.0),
            "rim": emit(BLUE, 2.6 * boost, gain, "cres", maskk, 0.0),
            "fill": emit(BLUE, 1.7 * boost, gain, "cres", maskk, 0.02)}


def moon(gain=None, maskk=None, parent=None, boost=1.0):
    mats = moon_mats(gain, maskk, boost)
    for kind, R, amp, w, ph in moon_spec():
        poly(woven_pts(R, amp, w, ph), DEPTH[kind], mats[kind], cyclic=True, parent=parent)


def hairline(gain):
    pts = [(math.cos(t), -0.06, math.sin(t)) for t in (TAU * i / 500 for i in range(500))]
    poly(pts, 0.0042, emit(HAIR, 1.6, gain, "dark"), cyclic=True)


def ball(loc, r, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    ob = bpy.context.object; ob.data.materials.append(mat)
    if parent: ob.parent = parent
    return ob


def keys(ob, path, ks):
    for f, v in ks:
        setattr(ob, path, v); ob.keyframe_insert(path, frame=f)


def camera(loc_keys, tgt_keys=((1, (0, 0, 0)),), lens_keys=((1, 50),)):
    cd = bpy.data.cameras.new("cam"); cd.clip_start = 0.02; cd.clip_end = 200
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = bpy.data.objects.new("tgt", None); sc.collection.objects.link(tgt)
    keys(cam, "location", loc_keys); keys(tgt, "location", tgt_keys); keys(cd, "lens", lens_keys)
    c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return cam


def bezier(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1); u = 1 - t
        out.append(tuple(u ** 3 * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t ** 3 * p3[k] for k in range(3)))
    return out


def tips():
    """The two points where the shadow's edge meets the moon's rim (the horns of the crescent)."""
    d = OFF; x = (1 - RD ** 2 + d * d) / (2 * d); h = math.sqrt(max(0, 1 - x * x))
    ux, uz = SX / d, SZ / d
    return [(x * ux - h * uz, x * uz + h * ux), (x * ux + h * uz, x * uz - h * ux)]


FINAL = ((0, -8, 0),)
C = a.concept
F = 132
glossy = False

# ------------------------------------------------------------------------------------------------ 1 eclipse
if C == 1:
    F = 132
    camera([(1, (0.5, -15, 0.7)), (118, (0, -8, 0))])
    moon(gain=[(1, 0), (14, 0), (46, 1.35), (96, 1.35), (122, 1.0)], maskk=[(1, 0), (100, 0), (120, 1)])
    hairline([(1, 0), (104, 0), (124, 1)])
    cor = emit(ICE, 3.2, [(1, 0), (24, 0), (58, 1), (90, 1.5), (112, 0)])
    piv = bpy.data.objects.new("cor", None); sc.collection.objects.link(piv)
    for i in range(110):
        t = random.uniform(0, TAU); ln = random.uniform(0.12, 1.0) ** 2 * 1.4 + 0.08; bend = random.uniform(-0.25, 0.25)
        pts = []
        for j in range(30):
            s = j / 29; r = 1.03 + ln * s; tt = t + bend * s * s
            pts.append((r * math.cos(tt), 0.01, r * math.sin(tt)))
        poly(pts, 0.0035 * random.uniform(0.6, 1.4), cor, parent=piv)
    keys(piv, "rotation_euler", [(1, (0, 0, 0)), (F, (0, 0.35, 0))])
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=RD * 0.99, fill_type="NGON", location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
    occ = bpy.context.object; occ.data.materials.append(black([(1, 1), (104, 1), (118, 0)]))
    keys(occ, "location", [(1, (SX * 6.5, -0.08, SZ * 6.5)), (40, (SX * 6.5, -0.08, SZ * 6.5)), (100, (SX * 0.99, -0.08, SZ * 0.99))])
    tx, tz = tips()[0]
    fl = emit(WHITE, 1.0, [(1, 0), (90, 0), (97, 70), (106, 6), (118, 0)], see_through=True)
    ball((tx, -0.15, tz), 0.03, fl)
    poly([(tx - 2.6, -0.15, tz), (tx + 2.6, -0.15, tz)], 0.004, emit(ICE, 1.0, [(1, 0), (90, 0), (97, 22), (110, 0)]))

# ------------------------------------------------------------------------------------------------ 2 loom
elif C == 2:
    F = 132
    camera([(1, (2.6, -2.0, 1.3)), (55, (1.4, -5.0, 0.7)), (112, (0, -8, 0))], lens_keys=[(1, 26), (112, 50)])
    moon(gain=[(1, 0), (98, 0), (120, 1)], maskk=[(1, 1)])
    hairline([(1, 0), (104, 0), (124, 1)])
    mats = {c: emit(c, s, [(1, 1), (100, 1), (122, 0)], "cres", [(1, 0), (96, 0), (116, 1)]) for c, s in ((ICE, 4.4), (BLUE, 3.0), (WHITE, 3.6), (LIGHT, 3.2))}
    spec = moon_spec()
    for i in range(150):
        kind, R, amp, w, ph = spec[i % len(spec)] if i < len(spec) else random.choice(spec)
        a0 = random.uniform(0, TAU)
        d = Vector((random.gauss(0, 1), random.gauss(0, 1) - 0.4, random.gauss(0, 1))).normalized() * random.uniform(5, 13)
        p3 = Vector((R * math.cos(a0), 0, R * math.sin(a0))); tg = Vector((-math.sin(a0), 0, math.cos(a0)))
        p2 = p3 - tg * (1.2 + R); p1 = d * 0.45 + Vector((random.gauss(0, 1.5), random.gauss(0, 1.5), random.gauss(0, 1.5)))
        fly = bezier(tuple(d), tuple(p1), tuple(p2), tuple(p3), 90)
        ring = woven_pts(R, amp, w, ph, a0=a0, turns=1.0)
        pts = fly + ring
        lf = sum((Vector(fly[j + 1]) - Vector(fly[j])).length for j in range(len(fly) - 1)); p0 = lf / (lf + TAU * R)
        ob = poly(pts, DEPTH[kind] * random.uniform(0.9, 1.4), random.choice(list(mats.values())))
        cd = ob.data; cd.bevel_factor_mapping_start = cd.bevel_factor_mapping_end = "SPLINE"
        s = random.uniform(2, 52); e = s + random.uniform(34, 52); e = min(e, 104)
        keys(cd, "bevel_factor_end", [(s, 0.0), (e, 1.0)])
        keys(cd, "bevel_factor_start", [(s, 0.0), (s + (e - s) * 0.55, p0 * 0.35), (e + 4, p0)])

# ------------------------------------------------------------------------------------------------ 3 pillars
elif C == 3:
    F = 144; glossy = True
    FL = -2.6
    camera([(1, (0.0, -3.4, -2.3)), (62, (0, -6.2, -1.5)), (124, (0, -8, 0))],
           tgt_keys=[(1, (0, 0, -0.6)), (62, (0, 0, -0.3)), (124, (0, 0, 0))], lens_keys=[(1, 22), (124, 50)])
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, FL)); fl = bpy.context.object
    fm = bpy.data.materials.new("floor"); fm.use_nodes = True; bs = fm.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.002, 0.002, 0.003, 1); bs.inputs["Roughness"].default_value = 0.12
    fl.data.materials.append(fm)
    moon(gain=[(1, 0), (92, 0), (122, 1)], maskk=[(1, 0), (100, 0), (122, 1)])
    hairline([(1, 0), (108, 0), (128, 1)])
    beam = emit(ICE, 6.0, [(1, 1), (110, 1), (126, 0)])
    rimm = {k: emit(c, s, [(1, 1), (112, 1), (128, 0)], "cres", [(1, 0), (100, 0), (122, 1)]) for k, c, s in (("rim_ice", ICE, 5.0), ("rim", BLUE, 3.2))}
    for i in range(9):
        t = math.radians(205 + i * 130 / 8); x, z = math.cos(t), math.sin(t)
        b = poly([(x, 0, FL + 0.001), (x, 0, z)], 0.02, beam); cd = b.data
        cd.bevel_factor_mapping_start = cd.bevel_factor_mapping_end = "SPLINE"
        s = 6 + i * 4
        keys(cd, "bevel_factor_end", [(s, 0.0), (s + 26, 1.0)])
        keys(cd, "bevel_factor_start", [(1, 0.0), (96, 0.0), (120, 1.0)])
        r = poly(woven_pts(1.0, 0.05, 11, i * TAU / 9, a0=t, turns=1.0) + [woven_pts(1.0, 0.05, 11, i * TAU / 9, a0=t, turns=1.0)[0]],
                 DEPTH["rim"], rimm["rim_ice" if i == 4 else "rim"])
        cd = r.data; cd.bevel_factor_mapping_start = cd.bevel_factor_mapping_end = "SPLINE"
        keys(cd, "bevel_factor_end", [(s + 26, 0.0), (s + 70, 1.0)])

# ------------------------------------------------------------------------------------------------ 4 orbit
elif C == 4:
    F = 144
    th = math.radians(ANG); ph_ = math.radians(121)
    SUN = (-math.sin(ph_) * math.cos(th), -math.cos(ph_), -math.sin(ph_) * math.sin(th))
    def orb(ang, r, h): return (r * math.sin(math.radians(ang)), -r * math.cos(math.radians(ang)), h)
    camera([(1, orb(150, 2.3, 0.9)), (50, orb(95, 3.6, 0.7)), (96, orb(35, 6.2, 0.3)), (124, (0, -8, 0))], lens_keys=[(1, 24), (124, 50)])
    piv = bpy.data.objects.new("globe", None); sc.collection.objects.link(piv)
    keys(piv, "rotation_euler", [(1, (0, 0, 0)), (F, (0, 0, 1.4))])
    g_ice = emit(ICE, 7.0, [(1, 1), (100, 1), (122, 0)], sun=SUN)
    g_blue = emit(BLUE, 4.8, [(1, 1), (100, 1), (122, 0)], sun=SUN)
    for i in range(46):
        ax = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
        u = ax.orthogonal().normalized(); v = ax.cross(u); w = random.randint(7, 13); ph = random.uniform(0, TAU)
        pts = []
        for j in range(420):
            t = TAU * j / 420; r = 1.0 + 0.022 * math.sin(w * t + ph)
            p = (u * math.cos(t) + v * math.sin(t)) * r + ax * 0.022 * math.cos(w * t + ph); pts.append(tuple(p))
        poly(pts, 0.0045, g_ice if i % 6 == 0 else g_blue, cyclic=True, parent=piv)
    ball((0, 0, 0), 0.975, black([(1, 1), (100, 1), (114, 0)]))
    moon(gain=[(1, 0), (100, 0), (122, 1)], maskk=[(1, 1)])
    hairline([(1, 0), (106, 0), (126, 1)])
    halo = emit(LIGHT, 0.5, [(1, 1), (100, 1), (120, 0)], sun=SUN)
    poly([(1.06 * math.cos(t), 0, 1.06 * math.sin(t)) for t in (TAU * i / 400 for i in range(400))], 0.02, halo, cyclic=True, parent=piv)

# ------------------------------------------------------------------------------------------------ 5 ignition
else:
    F = 144
    camera([(1, (0, -3.0, 3.6)), (70, (0.8, -6.0, 1.6)), (120, (0, -8, 0))], lens_keys=[(1, 30), (120, 50)])
    ball((0, 0, 0), 0.05, emit(WHITE, 1.0, [(1, 0), (4, 90), (12, 10), (26, 0), (106, 0), (110, 26), (120, 0)]))
    wave = poly([(math.cos(t), 0, math.sin(t)) for t in (TAU * i / 300 for i in range(300))], 0.01, emit(ICE, 5, [(1, 0), (4, 1), (30, 0)]), cyclic=True)
    keys(wave, "scale", [(3, (0.05, 0.05, 0.05)), (30, (7, 7, 7))])
    piv = bpy.data.objects.new("spin", None); sc.collection.objects.link(piv)
    keys(piv, "rotation_euler", [(1, (0, 0, 0)), (116, (0, -2 * TAU, 0))])
    mats = moon_mats(gain=[(1, 0), (8, 0), (22, 1.4), (100, 1.2), (110, 1.9), (124, 1.0)], maskk=[(1, 0), (100, 0), (120, 1)])
    for kind, R, amp, w, ph in moon_spec():
        N = max(160, int(420 * R)); ring = woven_pts(R, amp, w, ph, N=N)
        a0 = random.uniform(0, TAU); arm = random.choice((0, math.pi)); sp = []
        k_r = random.uniform(0.85, 1.15); k_y = random.uniform(-1, 1); wv = random.uniform(3, 7); wp = random.uniform(0, TAU)
        for j in range(N):
            u = j / (N - 1); rad = 0.15 + 4.2 * k_r * u ** 1.4
            t = a0 + arm + 2.1 * math.log(1 + 6 * u) * 1.6
            sp.append((rad * math.cos(t), (0.02 + 0.18 * u) * (k_y + 0.4 * math.sin(wv * TAU * u + wp)), rad * math.sin(t)))
        ob = poly(sp, DEPTH[kind] * 1.2, mats[kind], cyclic=True, parent=piv)
        ob.shape_key_add(name="Basis", from_mix=False); kb = ob.shape_key_add(name="moon", from_mix=False)
        for j, p in enumerate(ring): kb.data[j].co = Vector(p)
        kb.value = 0.0; kb.keyframe_insert("value", frame=34); kb.value = 1.0; kb.keyframe_insert("value", frame=112)
    dust = emit(LIGHT, 3.0, [(1, 0), (10, 1), (80, 1), (104, 0)])
    for i in range(260):
        r = random.uniform(0.4, 5.0); t = random.uniform(0, TAU)
        ball((r * math.cos(t), random.gauss(0, 0.12), r * math.sin(t)), random.uniform(0.004, 0.012), dust, parent=piv)
    hairline([(1, 0), (106, 0), (126, 1)])

# ------------------------------------------------------------------------------------------------ render
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2 if glossy else 0; sc.cycles.glossy_bounces = 1 if glossy else 0
sc.cycles.diffuse_bounces = 0; sc.cycles.transmission_bounces = 0; sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x, sc.render.resolution_y = a.w, a.h
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, F
if a.only:
    for f in a.only:
        sc.frame_set(f); sc.render.filepath = f"{a.dir.rstrip('/')}/f{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = a.dir.rstrip("/") + "/f"; bpy.ops.render.render(animation=True)
print("DONE concept", C, F, "frames")
