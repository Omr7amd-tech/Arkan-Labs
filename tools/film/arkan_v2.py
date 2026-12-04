"""Arkan Labs, five directions: stone and blue light.

blender -b -P arkan_v2.py -- --view gate|halo|alif|plan|colonnade --w 1920 --h 1080 --samples 64 --out file.png
"""
import bpy, bmesh, math, sys, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--view", default="gate")
ap.add_argument("--w", type=int, default=960)
ap.add_argument("--h", type=int, default=540)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--out", default="/tmp/a.png")
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
LIT = bpy.data.collections.new("lit")   # what the rim lights may touch (never the floor)


def lin(h, al=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], al)


BLUE, LIGHT, ICE = "#5B8CFF", "#7FA6FF", "#CFE0FB"


def stone(name="stone", color="#15181D", rough=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 7; n.inputs["Detail"].default_value = 10
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough * 0.7; mr.inputs["To Max"].default_value = rough * 1.4
    nt.links.new(n.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def glow(color, strength, name=None):
    m = bpy.data.materials.new(name or f"g{color}{strength}"); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def floor(grid=1.8, width=0.0035, strength=0.2, fade=(3.5, 16), rough=0.22, color=BLUE):
    m = bpy.data.materials.new("floor"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("#06080C"); b.inputs["Roughness"].default_value = rough
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sep.inputs[0])

    def line(ax):
        d = nt.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = grid; L(sep.outputs[ax], d.inputs[0])
        p = nt.nodes.new("ShaderNodeMath"); p.operation = "PINGPONG"; p.inputs[1].default_value = 0.5; L(d.outputs[0], p.inputs[0])
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width; L(p.outputs[0], lt.inputs[0])
        return lt
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L(line("X").outputs[0], mx.inputs[0]); L(line("Y").outputs[0], mx.inputs[1])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(geo.outputs["Position"], ln.inputs[0])
    fd = nt.nodes.new("ShaderNodeMapRange"); fd.inputs["From Min"].default_value = fade[0]; fd.inputs["From Max"].default_value = fade[1]
    fd.inputs["To Min"].default_value = 1; fd.inputs["To Max"].default_value = 0; L(ln.outputs["Value"], fd.inputs["Value"])
    f = nt.nodes.new("ShaderNodeMath"); f.operation = "MULTIPLY"; L(mx.outputs[0], f.inputs[0]); L(fd.outputs["Result"], f.inputs[1])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color); e.inputs["Strength"].default_value = strength
    mix = nt.nodes.new("ShaderNodeMixShader"); L(f.outputs[0], mix.inputs[0]); L(b.outputs[0], mix.inputs[1]); L(e.outputs[0], mix.inputs[2])
    L(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    me = bpy.data.meshes.new("floor"); ob = bpy.data.objects.new("floor", me); sc.collection.objects.link(ob)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=120); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    return ob


def prism(name, pts, z0, z1, mat, bevel=0.008, lit=True):
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    area = sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts)))
    if area < 0:
        pts = list(reversed(pts))
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    if bevel:
        md = ob.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    if lit:
        LIT.objects.link(ob)
    return ob


def box(name, cx, cy, sx, sy, z0, z1, mat, **kw):
    return prism(name, [(cx - sx, cy - sy), (cx + sx, cy - sy), (cx + sx, cy + sy), (cx - sx, cy + sy)], z0, z1, mat, **kw)


def pavilion(st, H=3.9, S=2.05, ARM=1.05, T=0.34, plinth=True, center=True, core=9):
    top = 0.0
    if plinth:
        pm = stone("plinth", "#0D1014", 0.7)
        box("slab", 0, 0, 3.3, 3.3, 0, 0.14, pm, lit=False); box("plinth", 0, 0, 2.75, 2.75, 0.14, 0.46, pm, lit=False); top = 0.46
    for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        ox, oy, ix, iy, tx, ty = sx * S, sy * S, sx * (S - ARM), sy * (S - ARM), sx * (S - T), sy * (S - T)
        prism(f"p{i}", [(ox, oy), (ix, oy), (ix, ty), (tx, ty), (tx, iy), (ox, iy)], top, top + H, st)
        box(f"seam{i}", sx * (S - T - 0.006), sy * (S - T - 0.006), 0.011, 0.011, top + 0.25, top + H - 0.25, glow(LIGHT, 10), lit=False)
    if center:
        box("core", 0, 0, 0.6, 0.6, top, top + 0.004, glow(BLUE, core), lit=False)
    return top


def strand_ring(center, R=0.9, n=7, amp=0.07, waves=9, depth=0.006, rot=(90, 0, 0), color=LIGHT, strength=7):
    """A ring drawn in fine strands of light that wave around one another (the Mihak seal's manner)."""
    for k in range(n):
        cd = bpy.data.curves.new(f"ring{k}", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = depth * (1 if k == 0 else 0.7)
        sp = cd.splines.new("POLY"); N = 360; sp.points.add(N - 1)
        ph = k * 2 * math.pi / n
        for i in range(N):
            t = 2 * math.pi * i / N
            r = R + amp * math.sin(waves * t + ph)
            z = amp * math.cos(waves * t + ph)
            sp.points[i].co = (r * math.cos(t), r * math.sin(t), z, 1)
        sp.use_cyclic_u = True
        ob = bpy.data.objects.new(f"ring{k}", cd); sc.collection.objects.link(ob)
        ob.location = center; ob.rotation_euler = [math.radians(v) for v in rot]
        cd.materials.append(glow(ICE if k == 0 else color, strength * (1 if k == 0 else 0.55)))


def light(name, kind, loc, power, color="#FFFFFF", size=4, target=None, spread=None, linked=False):
    ld = bpy.data.lights.new(name, kind); ld.energy = power; ld.color = lin(color)[:3]
    if kind == "AREA":
        ld.size = size
        if spread:
            ld.spread = math.radians(spread)
    else:
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); ob.location = loc; sc.collection.objects.link(ob)
    if target is not None:
        t = bpy.data.objects.new(name + "_t", None); t.location = target; sc.collection.objects.link(t)
        c = ob.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    if linked:
        ob.light_linking.receiver_collection = LIT
    return ob


def camera(loc, target, lens=40, ortho=None, shift=(0, 0), dof=None):
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = loc; cd.lens = lens; cd.shift_x, cd.shift_y = shift
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    t = bpy.data.objects.new("cam_t", None); t.location = target; sc.collection.objects.link(t)
    c = cam.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_object = t; cd.dof.aperture_fstop = dof


def horizon_glow(y=45, color=BLUE, strength=0.5, height=9):
    """A faint band of light far behind, low on the horizon."""
    m = bpy.data.materials.new("hz"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0; mr.inputs["From Max"].default_value = 1
    mr.inputs["To Min"].default_value = 1; mr.inputs["To Max"].default_value = 0; mr.interpolation_type = "SMOOTHERSTEP"
    L(sep.outputs["Z"], mr.inputs["Value"])
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = lin(color)
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = strength; L(mr.outputs["Result"], mul.inputs[0])
    L(mul.outputs[0], e.inputs["Strength"]); L(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, height / 2)); ob = bpy.context.object
    ob.scale = (600, 0.1, height); ob.data.materials.append(m)


w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = lin("#020409")

st = stone()
v = a.view
if v == "gate":
    floor()
    top = pavilion(st)
    strand_ring((0, 0, top + 1.95), R=0.95, rot=(90, 0, 0))
    light("rim", "AREA", (-5, 8, 8.5), 1300, "#DCE6FF", 5, (0, 0, 2.4), 32, linked=True)
    light("rim2", "AREA", (5, 8, 8.5), 800, "#DCE6FF", 5, (0, 0, 2.4), 32, linked=True)
    light("core", "POINT", (0, 0, top + 1.95), 160, BLUE, 0.5)
    light("key", "AREA", (-7, -9, 8), 700, "#C9D6F2", 4, (0, 0, 2.5), 35, linked=True)
    light("fill", "AREA", (-9, -10, 9), 120, "#9FB4E6", 6, (0, 0, 2))
    camera((0, -14.2, 2.7), (0, 0, 2.45), 42, dof=8)
elif v == "halo":
    floor(fade=(4, 20))
    for sx in (-1, 1):
        box(f"slab{sx}", sx * 3.1, 0, 0.55, 1.6, 0, 7.2, st)
        box(f"seam{sx}", sx * 2.54, -1.0, 0.01, 0.01, 0.4, 6.8, glow(LIGHT, 8), lit=False)
    strand_ring((0, 0, 3.2), R=2.0, n=9, amp=0.11, waves=11, depth=0.009, rot=(90, 0, 0), strength=8)
    light("core", "POINT", (0, 0.2, 3.2), 420, BLUE, 1.0)
    light("rim", "AREA", (0, 9, 10), 2600, "#DCE6FF", 6, (0, 0, 3.4), 30, linked=True)
    light("fill", "AREA", (0, -12, 4), 140, "#9FB4E6", 10, (0, 0, 3))
    horizon_glow(strength=0.16, height=5)
    camera((0, -15.5, 1.35), (0, 0, 3.15), 30)
elif v == "alif":
    floor(grid=2.4, fade=(3, 26), strength=0.3)
    box("alif", 0, 0, 0.55, 0.55, 0, 8.5, st, bevel=0.01)
    box("seam", 0, -0.556, 0.012, 0.002, 0.35, 8.15, glow(ICE, 14), lit=False)
    box("base", 0, 0, 1.7, 1.7, 0, 0.012, glow(BLUE, 0.9), lit=False)
    light("rim", "AREA", (-4, 6, 11), 2400, "#DCE6FF", 4, (0, 0, 5), 28, linked=True)
    light("rimR", "AREA", (5, 5, 6), 900, "#7FA6FF", 3, (0, 0, 4), 28, linked=True)
    horizon_glow(strength=0.2, height=4)
    camera((3.2, -24, 0.75), (0, 0, 4.6), 44, shift=(0.16, 0))
elif v == "plan":
    floor(grid=1.0, width=0.006, strength=0.28, fade=(2, 11))
    top = pavilion(st, plinth=True, core=1.2)
    for ax in range(4):   # surveyed axes running out from the frame
        ang = ax * math.pi / 2
        for off in (-2.05, 2.05):
            x0, y0 = (off, 0) if ax % 2 == 0 else (0, off)
            L = 26
            if ax % 2 == 0:
                box(f"ax{ax}{off}", off, 0, 0.006, L, 0.02, 0.024, glow(LIGHT, 3.5), lit=False)
            else:
                box(f"ax{ax}{off}", 0, off, L, 0.006, 0.02, 0.024, glow(LIGHT, 3.5), lit=False)
    strand_ring((0, 0, top + 0.05), R=1.05, n=7, amp=0.05, waves=12, depth=0.007, rot=(0, 0, 0), strength=7)
    light("key", "AREA", (-6, -4, 14), 1800, "#DCE6FF", 6, (0, 0, 0), None, linked=True)
    camera((0, 0, 30), (0, 0, 0), 50, ortho=13.5)
elif v == "rising":
    floor(grid=2.0, fade=(4, 30), strength=0.2)
    xs = [k * 3.2 for k in range(5)]
    heights = [6.4, 0.9, 0.45, 0.22, 0.1]
    for k, (x, hgt) in enumerate(zip(xs, heights)):
        box(f"r{k}", x, 0, 0.55, 0.55, 0, hgt, st, bevel=0.01)
        if k == 0:
            box("seam", x, -0.556, 0.012, 0.002, 0.3, 6.1, glow(ICE, 14), lit=False)
            box("base0", x, 0, 1.3, 1.3, 0, 0.012, glow(BLUE, 0.8), lit=False)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, 3.2)); ob = bpy.context.object
            ob.scale = (1.1, 1.1, 6.4)
            wm = ob.modifiers.new("w", "WIREFRAME"); wm.thickness = 0.012
            ob.data.materials.append(glow(LIGHT, 1.7 - k * 0.25))
            box(f"pad{k}", x, 0, 0.9, 0.9, 0, 0.008, glow(BLUE, 0.35), lit=False)
    light("rim", "AREA", (-3, 7, 10), 2200, "#DCE6FF", 5, (2, 0, 3), 30, linked=True)
    light("key", "AREA", (-8, -8, 6), 500, "#C9D6F2", 4, (0, 0, 3), 35, linked=True)
    light("core", "POINT", (0, -1.2, 0.6), 60, BLUE, 0.5)
    horizon_glow(y=40, strength=0.07, height=4)
    camera((-6.5, -13.5, 1.6), (5.2, 0, 2.6), 34)
elif v in ("colonnade", "door"):
    floor(grid=3.0, fade=(4, 40), strength=0.22)
    for row in (-1, 1):
        for k in range(11):
            box(f"c{row}{k}", row * 2.6, k * 3.4, 0.32, 0.32, 0, 6.2, st)
            box(f"cs{row}{k}", row * 2.27, k * 3.4 - 0.33, 0.008, 0.008, 0.3, 5.9, glow(LIGHT, 7), lit=False)
    box("aisle", 0, 17, 0.018, 22, 0.002, 0.006, glow(BLUE, 9), lit=False)
    D = v == "door"
    box("gate", 0, 38.5, 0.9, 0.02, 0, 4.4, glow(ICE, 2.2 if D else 6), lit=False)
    light("end", "AREA", (0, 37.5, 2.5), 700 if D else 1800, "#7FA6FF", 3, (0, 0, 2))
    light("top", "AREA", (0, 16, 14), 500 if D else 1600, "#DCE6FF", 8, (0, 16, 0), 40, linked=True)
    horizon_glow(y=60, strength=0.05 if D else 0.14)
    if v == "door":
        camera((0.5, 15.5, 1.6), (0, 38.5, 2.3), 38, dof=5)
    else:
        camera((0, -5.5, 1.75), (0, 30, 2.4), 28)

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = a.w, a.h
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.view_settings.exposure = 0.3
sc.render.filepath = a.out
bpy.ops.render.render(write_still=True)
print("WROTE", a.out)
