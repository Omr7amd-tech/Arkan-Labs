"""Arkan Labs: five cosmic film concepts. Clean and minimal: black space, one light, real bodies; the crescent is what
light does to a world.  blender -b -P cosmos.py -- --concept 1..5 --dir OUT [--w 480 --h 270 --samples 16]
  1 Eclipse rising   the black limb of a planet, only its atmosphere lit; the sun breaks the edge; pull back to the crescent
  2 Three suns       a planet under three suns: three crescents drift round it and merge into one as the suns align
  3 Orbital dawn     low over the night side toward the horizon; the sun rises; the camera climbs away to the crescent
  4 Planetrise       from the dark surface of a moon, a crescent planet rises over the curved horizon
  5 Solar crescent   a white sun; a dark world slides across it and leaves a crescent of sunlight, its air a thin line
"""
import bpy, math, sys, argparse, random
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--concept", type=int, default=1); ap.add_argument("--dir", default="/tmp/c")
ap.add_argument("--w", type=int, default=480); ap.add_argument("--h", type=int, default=270)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--only", type=int, nargs="*", default=None)
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
C = a.concept
random.seed(3 + C)
FPS = 24
ATMO, ICE, WHITE, SUN = "#6E9DFF", "#CFE0FB", "#F2F6FF", "#EAF0FF"


def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], 1.0)


def clamp(x, a0=0.0, a1=1.0): return max(a0, min(a1, x))
def ease(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)
def mixv(p, q, t): return Vector(p).lerp(Vector(q), t)


def Ldir(alpha, beta=35.0):
    """Toward the sun. alpha: degrees from straight behind the body (0: hidden behind it); beta: the side the light
    comes from on screen (35: lower left, as in the mark)."""
    al, be = math.radians(alpha), math.radians(beta)
    return Vector((-math.sin(al) * math.cos(be), math.cos(al), -math.sin(al) * math.sin(be))).normalized()


# ------------------------------------------------------------------------------------------------ nodes
class Nd:
    def __init__(self, m):
        m.use_nodes = True; self.nt = m.node_tree
        for nd in list(self.nt.nodes):
            if nd.type != "OUTPUT_MATERIAL": self.nt.nodes.remove(nd)
        self.out = self.nt.nodes["Material Output"]

    def n(self, t, **kw):
        nd = self.nt.nodes.new(t)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd

    def L(self, a_, b): self.nt.links.new(a_, b)

    def put(self, s, v):
        if isinstance(v, (int, float)): s.default_value = v
        else: self.L(v, s)

    def math(self, op, x, y=None, clamp=False):
        m = self.n("ShaderNodeMath", operation=op, use_clamp=clamp); self.put(m.inputs[0], x)
        if y is not None: self.put(m.inputs[1], y)
        return m.outputs[0]

    def remap(self, x, a0, a1):
        m = self.n("ShaderNodeMapRange", clamp=True); self.put(m.inputs["Value"], x)
        m.inputs["From Min"].default_value = a0; m.inputs["From Max"].default_value = a1
        return m.outputs["Result"]

    def keyed(self, fn, frames):
        v = self.n("ShaderNodeValue").outputs[0]
        for f in frames: v.default_value = fn(f); v.keyframe_insert("default_value", frame=f)
        return v

    def keyed_vec(self, fn, frames):
        cb = self.n("ShaderNodeCombineXYZ")
        for i, k in enumerate("XYZ"): self.L(self.keyed(lambda f, i=i: fn(f)[i], frames), cb.inputs[k])
        return cb.outputs[0]


FR = None   # the frames animation is sampled on (set once F is known)


def sphere(r, loc, mat, seg=160, rings=80):
    if seg >= 160:      # a world: no poles (they streak at the terminator), smooth to the edge
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, location=loc, subdivisions=6 if seg < 256 else 7)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=rings)
    ob = bpy.context.object; bpy.ops.object.shade_smooth(); ob.data.materials.append(mat)
    try: ob.shadow_terminator_geometry_offset = 0.2; ob.shadow_terminator_offset = 0.05
    except Exception: pass
    return ob


def surface(base="#46516A", rough=0.92, bump=0.12, scale=3.0):
    """A world's ground: near black, a little relief that the raking light finds at the terminator."""
    m = bpy.data.materials.new("ground"); N = Nd(m)
    bs = N.n("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = lin(base); bs.inputs["Roughness"].default_value = rough
    tc = N.n("ShaderNodeTexCoord"); nz = N.n("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 10
    N.L(tc.outputs["Object"], nz.inputs["Vector"])
    bp = N.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; N.L(nz.outputs["Fac"], bp.inputs["Height"]); N.L(bp.outputs["Normal"], bs.inputs["Normal"])
    N.L(bs.outputs[0], N.out.inputs["Surface"]); return m


def atmosphere(Lfn, color=ATMO, strength=6.0, power=4.0, spread=(-0.22, 0.4), gain=None):
    """Thin air round a world: glows at the limb, where the sun is behind or beside it; purely additive."""
    m = bpy.data.materials.new("air"); N = Nd(m)
    tc = N.n("ShaderNodeTexCoord"); lw = N.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    rim = N.math("POWER", lw.outputs["Facing"], power)
    nv = N.n("ShaderNodeVectorMath", operation="NORMALIZE"); N.L(tc.outputs["Object"], nv.inputs[0])
    dp = N.n("ShaderNodeVectorMath", operation="DOT_PRODUCT"); N.L(nv.outputs[0], dp.inputs[0]); N.L(N.keyed_vec(Lfn, FR), dp.inputs[1])
    lit = N.remap(dp.outputs["Value"], *spread)
    s = N.math("MULTIPLY", N.math("MULTIPLY", rim, lit), strength)
    if gain: s = N.math("MULTIPLY", s, N.keyed(gain, FR))
    e = N.n("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color); N.L(s, e.inputs["Strength"])
    ad = N.n("ShaderNodeAddShader"); tr = N.n("ShaderNodeBsdfTransparent"); N.L(tr.outputs[0], ad.inputs[0]); N.L(e.outputs[0], ad.inputs[1])
    N.L(ad.outputs[0], N.out.inputs["Surface"]); return m


def glow(color, strength, power=None, gain=None, limb=0.0, halo=False):
    """Light itself (a sun, a star). limb: limb darkening. power: an additive halo shell (strongest at its edge)."""
    m = bpy.data.materials.new("glow"); N = Nd(m)
    s = strength
    if gain: s = N.math("MULTIPLY", N.keyed(gain, FR), strength)
    lw = N.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    if limb: s = N.math("MULTIPLY", s, N.math("SUBTRACT", 1.0, N.math("MULTIPLY", N.math("POWER", lw.outputs["Facing"], 2.0), limb)))
    if power: s = N.math("MULTIPLY", s, N.math("POWER", N.math("SUBTRACT", 1.0, lw.outputs["Facing"]) if halo else lw.outputs["Facing"], power))
    e = N.n("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color); N.put(e.inputs["Strength"], s)
    if power:
        ad = N.n("ShaderNodeAddShader"); tr = N.n("ShaderNodeBsdfTransparent"); N.L(tr.outputs[0], ad.inputs[0]); N.L(e.outputs[0], ad.inputs[1])
        N.L(ad.outputs[0], N.out.inputs["Surface"])
    else: N.L(e.outputs[0], N.out.inputs["Surface"])
    return m


def black():
    m = bpy.data.materials.new("black"); N = Nd(m); e = N.n("ShaderNodeEmission"); e.inputs["Strength"].default_value = 0
    N.L(e.outputs[0], N.out.inputs["Surface"]); return m


def sun_lamp(Lfn, strength=4.0, color=WHITE, gain=None):
    ld = bpy.data.lights.new("sun", "SUN"); ld.angle = math.radians(0.5); ld.color = lin(color)[:3]
    ob = bpy.data.objects.new("sun", ld); sc.collection.objects.link(ob); prev = None
    for f in FR:
        q = (-Lfn(f)).to_track_quat("-Z", "Y"); e = q.to_euler("XYZ", prev) if prev else q.to_euler("XYZ"); prev = e
        ob.rotation_euler = e; ob.keyframe_insert("rotation_euler", frame=f)
        ld.energy = strength * (gain(f) if gain else 1.0); ld.keyframe_insert("energy", frame=f)
    return ob


def stars(n, dist=400, spread=0.55, k=1.0):
    mats = [glow(WHITE, 8 * k), glow(ICE, 5 * k), glow(WHITE, 3 * k)]
    for i in range(n):
        d = Vector((random.gauss(0, spread), 1.0, random.gauss(0, spread * 0.6))).normalized() * dist * random.uniform(0.8, 1.2)
        sphere(dist * random.uniform(0.0008, 0.0022), d, random.choice(mats), 8, 4)


def camera(fn):
    """fn(frame) -> (location, target, lens, up)."""
    cd = bpy.data.cameras.new("cam"); cd.clip_start = 0.01; cd.clip_end = 5000
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; prev = None
    for f in FR:
        loc, tgt, lens, up = fn(f); loc, tgt, up = Vector(loc), Vector(tgt), Vector(up)
        fw = (tgt - loc).normalized(); rt = fw.cross(up).normalized(); u = rt.cross(fw)
        M = Matrix(((rt.x, u.x, -fw.x), (rt.y, u.y, -fw.y), (rt.z, u.z, -fw.z)))
        e = M.to_euler("XYZ", prev) if prev else M.to_euler("XYZ"); prev = e
        cam.location = loc; cam.rotation_euler = e; cd.lens = lens
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cd.keyframe_insert("lens", frame=f)
    return cam


Z = (0, 0, 1)

# ------------------------------------------------------------------------------------------------ 1 eclipse rising
if C == 1:
    F = 156; FR = range(1, F + 1)
    R = 3.0
    al = lambda f: 62 * ease((f - 36) / 104)
    Lf = lambda f: Ldir(al(f))
    sphere(R, (0, 0, 0), surface())
    sphere(R * 1.016, (0, 0, 0), atmosphere(Lf, strength=7.0, power=5.0, spread=(-0.35, 0.35)))
    sphere(R * 1.06, (0, 0, 0), atmosphere(Lf, color="#4C7BFF", strength=1.6, power=7.0, spread=(-0.3, 0.3)))
    sun_lamp(Lf, 4.5)
    sunb = sphere(2.2, Lf(1) * 140, glow(SUN, 40.0)); prevs = None
    for f in FR: sunb.location = Lf(f) * 140; sunb.keyframe_insert("location", frame=f)
    stars(120)
    limb = Vector((-math.cos(math.radians(35)), 0, -math.sin(math.radians(35)))) * R * 0.97
    def cam(f):
        t = ease((f - 96) / 58)
        return (0, -11 - 11 * t, 0), mixv(limb, (0, 0, 0), t), 85 - 35 * t, Z
    camera(cam)

# ------------------------------------------------------------------------------------------------ 2 three suns
elif C == 2:
    F = 168; FR = range(1, F + 1)
    R = 2.0
    sphere(R, (0, 0, 0), surface(bump=0.0), 256, 128)
    cfg = [(0, 0.9, 0.0, "#FFFFFF"), (120, 1.3, 2.1, "#8FB0FF"), (240, 0.7, 4.0, "#C9D6FF")]
    for b0, wv, ph, col in cfg:
        def Lf(f, b0=b0, wv=wv, ph=ph):
            c = ease((f - 24) / 116)
            be = 35 + (b0 + 40 * math.sin(wv * f / 24 + ph)) * (1 - c)
            alv = 62 + (14 * math.sin(0.7 * wv * f / 24 + ph * 1.7) + 16) * (1 - c)
            return Ldir(alv, be)
        sun_lamp(Lf, 2.0, col)
        sphere(R * 1.016, (0, 0, 0), atmosphere(Lf, color=ATMO, strength=3.2, power=5.0, spread=(-0.35, 0.35)))
    stars(140)
    camera(lambda f: ((0, -15.5 + 2.0 * ease(f / F), 0), (0, 0, 0), 50, Z))

# ------------------------------------------------------------------------------------------------ 3 orbital dawn
elif C == 3:
    F = 168; FR = range(1, F + 1)
    R = 4.0
    Lfin = Ldir(62)
    n = Vector((0, 0.7, 1.0)).normalized()
    t_ = (Lfin - Lfin.dot(n) * n).normalized(); k_ = n.cross(t_).normalized()
    def Lf(f):
        ang = math.radians(22 * (1 - ease((f - 20) / 84)))
        return (Lfin * math.cos(ang) + k_.cross(Lfin) * math.sin(ang) + k_ * k_.dot(Lfin) * (1 - math.cos(ang))).normalized()
    sphere(R, (0, 0, 0), surface(bump=0.5, scale=6.0), 256, 128)
    sphere(R * 1.012, (0, 0, 0), atmosphere(Lf, strength=5.0, power=9.0, spread=(-0.15, 0.3)), 256, 128)
    sun_lamp(Lf, 4.5)
    sunb = sphere(3.0, Lf(1) * 220, glow(SUN, 40.0))
    for f in FR: sunb.location = Lf(f) * 220; sunb.keyframe_insert("location", frame=f)
    stars(120)
    Q = n * R * 1.06; dip = math.radians(16)
    H = Q + (t_ * math.cos(dip) - n * math.sin(dip)) * 12
    Fin = Vector((0, -29, 0)); Cp = Vector((0, -3.5, 11.0))
    def cam(f):
        drift = t_ * 0.25 * f / F
        u = ease((f - 108) / 60)
        p = (1 - u) ** 2 * (Q + drift) + 2 * (1 - u) * u * Cp + u * u * Fin
        return p, mixv(H, (0, 0, 0), ease((f - 112) / 50)), 26 + 24 * u, mixv(n, Vector(Z), u).normalized()
    camera(cam)

# ------------------------------------------------------------------------------------------------ 4 planetrise
elif C == 4:
    F = 168; FR = range(1, F + 1)
    Lf = lambda f: Ldir(64, -6)
    Rm, cy, cz = 10.0, -6.0, -10.35
    sphere(Rm, (0, cy, cz), surface(base="#121419", bump=0.9, scale=14.0), 256, 128)
    P = sphere(2.2, (0, 22, -7.0), surface(bump=0.0))
    air = sphere(2.2 * 1.02, (0, 22, -7.0), atmosphere(Lf, strength=6.0, power=5.0, spread=(-0.3, 0.35)))
    for f in FR:
        z = -7.0 + 10.5 * ease((f - 6) / 140)
        for ob in (P, air): ob.location = (0, 22, z); ob.keyframe_insert("location", frame=f)
    sun_lamp(Lf, 4.5)
    stars(150)
    zc = cz + math.sqrt(Rm * Rm - (-8.0 - cy) ** 2) + 0.12
    def cam(f):
        u = ease((f - 40) / 120)
        pz = -7.0 + 10.5 * ease((f - 6) / 140)
        return (0, -8.0, zc), (0, 22, -1.2 + (pz + 1.2) * 0.72), 34 + 24 * u, Z
    camera(cam)

# ------------------------------------------------------------------------------------------------ 5 solar crescent
else:
    F = 156; FR = range(1, F + 1)
    Rs, Ys = 3.0, 30.0
    sphere(Rs, (0, Ys, 0), glow(SUN, 14.0, limb=0.55))
    sphere(Rs * 1.6, (0, Ys, 0), glow(ICE, 0.9, power=6.0, halo=True))
    sphere(Rs * 3.2, (0, Ys, 0), glow("#7FA6FF", 0.25, power=8.0, halo=True))
    s = Rs / (Ys + 20); rb = 0.88 * s * 20; off = 0.36 * s * 20
    fin = Vector((off * math.cos(math.radians(35)), 0, off * math.sin(math.radians(35))))
    start = fin * 9.0
    body = sphere(rb, start, black())
    bair = sphere(rb * 1.045, start, atmosphere(lambda f: Vector((0, 1, 0)), strength=5.0, power=6.0, spread=(-0.5, -0.1)))
    for f in FR:
        p = mixv(start, fin, ease((f - 18) / 100))
        for ob in (body, bair): ob.location = p; ob.keyframe_insert("location", frame=f)
    camera(lambda f: ((0, -20, 0), (0, 0, 0), 62 + 50 * ease(f / F), Z))

# ------------------------------------------------------------------------------------------------ render
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 2; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 0; sc.cycles.transparent_max_bounces = 12
sc.render.resolution_x, sc.render.resolution_y = a.w, a.h
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, F
if a.only:
    for f in a.only:
        sc.frame_set(f); sc.render.filepath = f"{a.dir.rstrip('/')}/f{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = a.dir.rstrip("/") + "/f"; bpy.ops.render.render(animation=True)
print("DONE concept", C, F, "frames")
