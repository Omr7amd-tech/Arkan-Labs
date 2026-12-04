"""Arkan Labs website film (Thread), high quality: --shape wide|tall --part build|loop. Grown from the hairline: current, network, data, signal, circuit.
All light lives in the shader, in polar coordinates round the moon's centre, so motion is smooth.
blender -b -P filmnet.py -- --concept 1..5 --dir OUTDIR --w 640 --h 360 --samples 4 [--frames 144] [--only 60]
"""
import bpy, math, sys, argparse, pathlib, random

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--concept", type=int, default=1); ap.add_argument("--dir", default="/tmp/f"); ap.add_argument("--frames", type=int, default=144)
ap.add_argument("--w", type=int, default=640); ap.add_argument("--h", type=int, default=360); ap.add_argument("--samples", type=int, default=4)
ap.add_argument("--only", type=int, nargs="*", default=None)
ap.add_argument("--shape", default="wide"); ap.add_argument("--part", default="build")
ap.add_argument("--ortho", type=float, default=0)   # a still of its own framing (the page pictures): 0 keeps the film's
a = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
src = (pathlib.Path(__file__).parent / "arkan_v2.py").read_text()
exec(src[src.index("def lin("):src.index("def stone(")], globals())
exec(src[src.index("def light("):src.index("def horizon_glow(")], globals())

TAU = 2 * math.pi
ANG, OFF, RD, SOFT = 35, 0.36, 0.88, 0.12
SX, SZ = OFF * math.cos(math.radians(ANG)), OFF * math.sin(math.radians(ANG))
SPARK = "#DCE7FF"
PIV = bpy.data.objects.new("piv", None); sc.collection.objects.link(PIV)
EASE = []      # fcurve owners that should keep linear timing (sweeps) are left out of the global ease


def key(sock, frames_vals, linear=False):
    for f, v in frames_vals:
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
    return sock


class M:
    """One emission material: base light * crescent * reveal, plus a white spark."""

    def __init__(self, color, strength, earth, spark=3.0):
        m = bpy.data.materials.new("m"); m.use_nodes = True; self.m = m; nt = self.nt = m.node_tree
        for nd in list(nt.nodes):
            if nd.type != "OUTPUT_MATERIAL":
                nt.nodes.remove(nd)
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = self.n("ShaderNodeSeparateXYZ"); self.L(geo.outputs["Position"], sep.inputs[0])
        self.x, self.z = sep.outputs["X"], sep.outputs["Z"]
        self.r = self.math("SQRT", self.math("ADD", self.math("MULTIPLY", self.x, self.x), self.math("MULTIPLY", self.z, self.z)))
        self.th = self.math("ARCTAN2", self.z, self.x)
        # crescent: distance to the shadow centre
        comb = self.n("ShaderNodeCombineXYZ"); self.L(self.x, comb.inputs["X"]); self.L(self.z, comb.inputs["Y"])
        d = self.n("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (SX, SZ, 0); self.L(comb.outputs[0], d.inputs[0])
        self.shadow = d.inputs[1]
        self.lit = self.smooth(d.outputs["Value"], RD - SOFT, RD + SOFT, earth, 1.0)
        self.color, self.strength, self.spark_k = color, strength, spark
        self.reveal = None; self.spark = None

    def n(self, t):
        return self.nt.nodes.new(t)

    def L(self, a_, b):
        self.nt.links.new(a_, b)

    def val(self, v):
        nd = self.n("ShaderNodeValue"); nd.outputs[0].default_value = v; return nd.outputs[0]

    def math(self, op, x, y=None):
        nd = self.n("ShaderNodeMath"); nd.operation = op
        for i, s in enumerate((x, y)):
            if s is None:
                continue
            if isinstance(s, (int, float)):
                nd.inputs[i].default_value = s
            else:
                self.L(s, nd.inputs[i])
        return nd.outputs[0]

    def smooth(self, v, a0, a1, b0=0.0, b1=1.0):
        mr = self.n("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.clamp = True
        for name, s in (("Value", v), ("From Min", a0), ("From Max", a1), ("To Min", b0), ("To Max", b1)):
            if isinstance(s, (int, float)):
                mr.inputs[name].default_value = s
            else:
                self.L(s, mr.inputs[name])
        return mr.outputs["Result"]

    def add_reveal(self, f):
        self.reveal = f if self.reveal is None else self.math("MAXIMUM", self.reveal, f)

    def add_spark(self, f):
        self.spark = f if self.spark is None else self.math("ADD", self.spark, f)

    def sweep(self, start, keys, tail=0.9, reverse=False, spark=True, period=TAU, mirror=False):
        """Light travels round the circle from angle `start`; keys = [(frame, swept angle)]."""
        dth = self.math("SUBTRACT", start, self.th) if reverse else self.math("SUBTRACT", self.th, start)
        if mirror:
            u = self.math("ABSOLUTE", self.math("SUBTRACT", self.math("FLOORED_MODULO", self.math("ADD", dth, math.pi), TAU), math.pi))
        else:
            u = self.math("FLOORED_MODULO", dth, period)
        keys = [(f, v if v > 0 else -0.06) for f, v in keys]      # start just short of zero: no seam line
        keys[-1] = (keys[-1][0], keys[-1][1] + tail + 0.05)          # run the head fully off the end: nothing left glowing
        S = key(self.n("ShaderNodeValue").outputs[0], keys)
        x = self.math("SUBTRACT", S, u)
        self.add_reveal(self.smooth(x, -0.015, 0.02))
        if spark:
            self.add_spark(self.math("MULTIPLY", self.smooth(x, -0.015, 0.0), self.smooth(x, tail, 0.0)))
        return S

    def radial(self, keys, width=0.07, reveal=True, k=1.0):
        """A wave front at radius W travels; keys = [(frame, W)]. Inside-out reveal: lit where r > W."""
        W = key(self.n("ShaderNodeValue").outputs[0], keys)
        dr = self.math("SUBTRACT", self.r, W)
        if reveal:
            self.add_reveal(self.smooth(dr, -0.03, 0.03))
        band = self.smooth(self.math("ABSOLUTE", dr), width, 0.0)
        self.add_spark(self.math("MULTIPLY", band, k) if k != 1.0 else band)
        return W

    def fade(self, keys):
        v = key(self.n("ShaderNodeValue").outputs[0], keys); self.add_reveal(v); return v

    def travel(self, start, T, front=0.10, tail=0.7, k=1.0):
        """A soft pulse of current goes once round the circle in T frames, breathing in and out: frame T+1 is frame 1."""
        H = self.n("ShaderNodeValue").outputs[0]
        dv = H.driver_add("default_value").driver; dv.type = "SCRIPTED"; dv.expression = f"(frame - 1) / {T} * {TAU}"
        d = self.math("FLOORED_MODULO", self.math("SUBTRACT", H, self.math("SUBTRACT", self.th, start)), TAU)
        p = self.math("ADD", self.smooth(d, tail, 0.0), self.smooth(self.math("SUBTRACT", TAU, d), front, 0.0))
        env = self.n("ShaderNodeValue").outputs[0]
        de = env.driver_add("default_value").driver; de.type = "SCRIPTED"
        de.expression = f"sin(pi * (frame - 1) / {T}) * sin(pi * (frame - 1) / {T})"
        self.add_spark(self.math("MULTIPLY", self.math("MULTIPLY", p, env), k))

    def build(self, spark_floor=0.3, gain=None):
        rev = self.reveal if self.reveal is not None else self.val(1.0)
        base = self.math("MULTIPLY", self.math("MULTIPLY", self.lit, rev), self.strength)
        e1 = self.n("ShaderNodeEmission"); e1.inputs["Color"].default_value = lin(self.color); self.L(base, e1.inputs["Strength"])
        out = e1.outputs[0]
        if self.spark is not None:
            # the spark shows on the dark side too, a little: current runs through the whole network
            sk = self.math("MULTIPLY", self.spark, self.math("ADD", self.math("MULTIPLY", self.lit, 1 - spark_floor), spark_floor))
            sk = self.math("MULTIPLY", sk, self.spark_k)
            e2 = self.n("ShaderNodeEmission"); e2.inputs["Color"].default_value = lin(SPARK); self.L(sk, e2.inputs["Strength"])
            ad = self.n("ShaderNodeAddShader"); self.L(out, ad.inputs[0]); self.L(e2.outputs[0], ad.inputs[1]); out = ad.outputs[0]
        if gain is not None:      # an overall animated fade
            g = key(self.n("ShaderNodeValue").outputs[0], gain)
            mix = self.n("ShaderNodeMixShader"); tr = self.n("ShaderNodeBsdfTransparent")
            self.L(g, mix.inputs[0]); self.L(tr.outputs[0], mix.inputs[1]); self.L(out, mix.inputs[2]); out = mix.outputs[0]
        self.L(out, self.nt.nodes["Material Output"].inputs["Surface"])
        return self.m


def curve(name, pts, depth, mat, y=0.0, parent=PIV, draw=None, packet=None):
    cd = bpy.data.curves.new(name, "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = depth; cd.bevel_resolution = 2
    sp = cd.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts):
        sp.points[i].co = (x, 0, z, 1)
    sp.use_cyclic_u = False
    ob = bpy.data.objects.new(name, cd); sc.collection.objects.link(ob); ob.parent = parent; ob.location = (0, y, 0)
    cd.materials.append(mat)
    if draw or packet:
        cd.bevel_factor_mapping_start = cd.bevel_factor_mapping_end = "SPLINE"
    if draw:
        s, e = draw; cd.bevel_factor_end = 0.0; cd.keyframe_insert("bevel_factor_end", frame=s)
        cd.bevel_factor_end = 1.0; cd.keyframe_insert("bevel_factor_end", frame=e)
    if packet:      # a short piece of light runs along the line: (start frame, end frame, length)
        s, e, ln = packet
        cd.bevel_factor_start = 0.0; cd.bevel_factor_end = 0.0
        cd.keyframe_insert("bevel_factor_start", frame=s); cd.keyframe_insert("bevel_factor_end", frame=s)
        d = (e - s) * ln
        cd.bevel_factor_end = 1.0; cd.keyframe_insert("bevel_factor_end", frame=int(e - d))
        cd.bevel_factor_start = 1.0; cd.keyframe_insert("bevel_factor_start", frame=e)
    return ob


def ring_pts(R, amp=0.0, waves=0, ph=0.0, N=None):
    N = N or max(180, int(460 * R)); out = []
    for i in range(N + 1):
        t = TAU * i / N + math.pi * 0.62; r = R + amp * math.sin(waves * t + ph)
        out.append((r * math.cos(t), r * math.sin(t)))
    return out


def woven(R, amp, waves, ph, depth, mat, y=0.0):
    """A woven strand: wobbles in radius and depth, like the mark."""
    cd = bpy.data.curves.new("w", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = depth
    sp = cd.splines.new("POLY"); N = max(180, int(460 * R)); sp.points.add(N - 1)
    for i in range(N):
        t = TAU * i / N; r = R + amp * math.sin(waves * t + ph); yy = amp * math.cos(waves * t + ph)
        sp.points[i].co = (r * math.cos(t), yy, r * math.sin(t), 1)
    sp.use_cyclic_u = True
    ob = bpy.data.objects.new("w", cd); sc.collection.objects.link(ob); ob.parent = PIV; ob.location = (0, y, 0); cd.materials.append(mat)
    return ob


def moon(make):
    """make(kind, index, R) -> material. kind: 'rim_ice', 'rim', 'fill'. Returns the list of ring radii."""
    for k in range(9):
        woven(1.0, 0.05, 11, k * TAU / 9, 0.0045, make("rim_ice" if k == 0 else "rim", k, 1.0))
    r, j = 0.94, 0
    while r > 0.08:
        s_ = round(1.9 * (0.6 + 0.4 * r), 1)
        for k in range(3):
            woven(r, 0.026, max(5, int(13 * r)), k * TAU / 3, 0.0028, make("fill", (j, k, s_), r), y=0.002 * j)
        r -= 0.05; j += 1


def base_mat(kind, idx, R):
    if kind == "rim_ice":
        return M(ICE, 4.6, 0.11)
    if kind == "rim":
        return M(BLUE, 4.6 * 0.55, 0.09)
    return M(BLUE, idx[2], 0.012)


def gather_hairline(gain=None):
    """The brand's outer line: bright only on the dark side."""
    m = M("#B8CDFF", 0.0001, 1.5 / 0.0001).build(gain=gain)
    curve("gh", ring_pts(1.0), 0.0045, m, y=-0.12)


def node(x, z, mat, size, appear):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=size, location=(x, -0.2, z), segments=16, ring_count=8)
    ob = bpy.context.object; ob.data.materials.append(mat); ob.parent = PIV
    s, e = appear
    ob.scale = (0.001,) * 3; ob.keyframe_insert("scale", frame=s); ob.scale = (1,) * 3; ob.keyframe_insert("scale", frame=e)
    return ob


def flat(color, keys):
    m = bpy.data.materials.new("flat"); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color)
    v = key(nt.nodes.new("ShaderNodeValue").outputs[0], keys); nt.links.new(v, e.inputs["Strength"])
    # when dark it turns see-through, so an unlit line never hides what is behind it
    fac = nt.nodes.new("ShaderNodeMath"); fac.operation = "MULTIPLY"; fac.use_clamp = True; fac.inputs[1].default_value = 20
    nt.links.new(v, fac.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(fac.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(e.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


F = a.frames
TOP = math.radians(90)
LOOP = 240        # the loop: 8 seconds at 30 frames a second
BUILD = a.part == "build"


def hair_line():
    hm = M(SPARK, 1.5, 1.0, spark=3.0)
    hm.sweep(TOP, [(1, 0.0), (36, TAU + 0.05)], tail=0.35)
    hm.build(spark_floor=1.0, gain=[(1, 1), (118, 1), (160, 0)])
    curve("h", ring_pts(1.0), 0.0045, hm.m, y=-0.13)


if BUILD:       # THREAD: the line closes, the nine rim threads are laid one after another, then the face, ring by ring
    hair_line()
    gather_hairline(gain=[(1, 0), (118, 0), (160, 1)])

    def make(kind, idx, R):
        m = base_mat(kind, idx, R)
        if R >= 1.0:
            s = 33 + idx * 6; m.sweep(TOP, [(s, 0.0), (s + 30, TAU + 0.05)], tail=0.3)
        else:
            s = 82 + idx[0] * 4; m.sweep(TOP, [(s, 0.0), (s + 24, TAU + 0.05)], tail=0.25)
        m.spark_k = 1.0
        return m.build(spark_floor=0.0)
    moon(make)
else:           # the loop: the finished crescent; one soft current breathes round the lit rim, and a fainter one through the face
    gather_hairline()

    def make(kind, idx, R):
        m = base_mat(kind, idx, R)
        if R >= 1.0:
            m.travel(TOP - (idx * 0.0), LOOP, front=0.12, tail=0.9, k=1.0); m.spark_k = 1.3
        else:
            m.travel(TOP + math.pi + idx[0] * 0.18, LOOP, front=0.10, tail=0.6, k=1.0); m.spark_k = 0.55
        return m.build(spark_floor=0.0)
    moon(make)

# framing: wide (computers, tablets lying down) keeps the moon in the middle of a 2.37:1 frame so the page can pan it;
# tall (phones held upright) sets the moon whole across the upper part of a 9:16 frame
if a.shape == "wide":
    end = a.ortho or 7.46; camera((0, -10, 0), (0, 0, 0), ortho=end)
else:
    end = 4.44; camera((0, -10, 0), (0, 0, 0), ortho=end, shift=(0, -0.14))
cd = sc.camera.data
if BUILD:
    cd.ortho_scale = end * 1.07; cd.keyframe_insert("ortho_scale", frame=1)
    cd.ortho_scale = end; cd.keyframe_insert("ortho_scale", frame=190)
# ease: camera and object animation smooth; shader sweeps keep the ease too (they read as acceleration and settle)
for idb in list(bpy.data.objects) + list(bpy.data.curves) + list(bpy.data.cameras) + [m.node_tree for m in bpy.data.materials if m.node_tree]:
    ad = idb.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, "fcurves", []) or []:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = a.w, a.h
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, F
pathlib.Path(a.dir).mkdir(parents=True, exist_ok=True)
if a.only:
    for f in a.only:
        sc.frame_set(f); sc.render.filepath = f"{a.dir.rstrip('/')}/f{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = a.dir.rstrip("/") + "/f"
    bpy.ops.render.render(animation=True)
print("DONE", a.shape, a.part)
