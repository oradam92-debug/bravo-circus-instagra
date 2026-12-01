"""
"נוצי" – קמע קרקס החלומות (ליאור): נוצת חלום קטנה וזוהרת עם עיניים, דמות מקורית.
Blender 5.x headless, Cycles CPU, רקע שקוף. לולאה של 80 פריימים (3.2 ש׳ ב-25fps) שנסגרת בדיוק.

שימוש:
  python3 studio/3d/mascot_notzi.py OUT_DIR [size=1080] [samples=24] [step=1]
"""
import math, os, sys, time
import bpy
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/3d/mascot"
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 24
STEP = int(sys.argv[4]) if len(sys.argv) > 4 else 1
NF = 80
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = SIZE
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
try: sc.view_settings.view_transform = "Standard"
except Exception: pass
world = bpy.data.worlds.new("W"); sc.world = world
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.3, 0.15, 0.45, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8

cd = bpy.data.cameras.new("C"); cd.lens = 60
cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -6.3, 0.1); cam.rotation_euler = (math.radians(90), 0, 0)

def light(kind, loc, e, col, size=2):
    d = bpy.data.lights.new(kind + str(loc), kind); d.energy = e; d.color = col
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(d.name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light("AREA", (-3, -5, 3), 280, (1, 0.88, 0.7)); light("AREA", (3, 3, 2), 420, (0.85, 0.4, 1.0))
light("AREA", (2, -4, -3), 200, (0.7, 0.6, 1.0), 3)

def principled(name, base, emit_col=None, emit=0.0, rough=0.4, metal=0.0):
    m = bpy.data.materials.new(name); p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = base; p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit_col: p.inputs["Emission Color"].default_value = emit_col
    p.inputs["Emission Strength"].default_value = emit
    return m, p

def emit_mat(name, col, s):
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = col; e.inputs[1].default_value = s
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m, e

# body material: gradient along Z (gold bottom -> lavender -> violet tip), soft glow
body_m = bpy.data.materials.new("Body"); nt = body_m.node_tree; N = nt.nodes
p = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); mr = N.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 1.0
ramp = N.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = (1.0, 0.62, 0.15, 1)
cr.elements[1].position = 1.0; cr.elements[1].color = (0.36, 0.08, 0.82, 1)
cr.elements.new(0.42).color = (0.82, 0.5, 1.0, 1)
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs[0])
nt.links.new(ramp.outputs[0], p.inputs["Base Color"]); nt.links.new(ramp.outputs[0], p.inputs["Emission Color"])
p.inputs["Emission Strength"].default_value = 0.12; p.inputs["Roughness"].default_value = 0.45
p.inputs["Subsurface Weight"].default_value = 0.0

root = bpy.data.objects.new("Notzi", None); sc.collection.objects.link(root)
body_rig = bpy.data.objects.new("BodyRig", None); sc.collection.objects.link(body_rig); body_rig.parent = root
body_rig.location = (0, 0, -1.1)  # pivot at the bottom, so the sway bends from the quill

# body = a deformed sphere: plump teardrop with a soft curled feather tip and barb notches
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=48)
body = bpy.context.active_object
for v in body.data.vertices:
    x, y, z = v.co
    t = (z + 1) / 2                                  # 0 bottom .. 1 top
    prof = (math.sin(math.pi * min(1, t * 1.02)) ** 0.75) * (1.15 - 0.45 * t)
    notch = 1 - 0.12 * max(0, math.sin(t * 34)) ** 6 if t > 0.25 else 1
    nx = x * 0.62 * prof * notch
    ny = y * 0.26 * (0.6 + 0.4 * prof)
    nz = z * 1.05
    nx += 0.22 * max(0, t - 0.6) ** 2 * 6          # tip curls to the side
    v.co = (nx, ny, nz + 1.1)
for f_ in body.data.polygons: f_.use_smooth = True
body.data.materials.append(body_m); body.parent = body_rig

# vein + barbs on the front (lower half only, below the face)
def prof_t(t): return (math.sin(math.pi * min(1, t * 1.02)) ** 0.75) * (1.15 - 0.45 * t)
def front(xn, t):
    xw = 0.62 * prof_t(t); dep = 0.26 * (0.6 + 0.4 * prof_t(t))
    u = min(0.97, abs(xn) / max(xw, 1e-3))
    return (xn, -dep * math.sqrt(1 - u * u) - 0.012, t * 2.1)
vein_m, _ = emit_mat("Vein", (1.0, 0.8, 0.45, 1), 1.5)
barb_m, _ = emit_mat("Barb", (0.98, 0.85, 1.0, 1), 1.2)
def curve(name, pts, depth, mat):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = depth; c.bevel_resolution = 2
    sp_ = c.splines.new("POLY"); sp_.points.add(len(pts) - 1)
    for i, co in enumerate(pts): sp_.points[i].co = (*co, 1)
    c.materials.append(mat); o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.parent = body_rig
curve("Vein", [front(0, 0.03 + 0.01 * i) for i in range(40)], 0.016, vein_m)
for i, t in enumerate([0.10, 0.145, 0.19, 0.235, 0.28, 0.325, 0.37]):
    for sgn in (-1, 1):
        pts = []
        for k in range(12):
            u = k / 11.0; tt = t + 0.1 * u
            pts.append(front(sgn * u * 0.62 * prof_t(tt) * 0.78, tt))
        curve(f"Barb{i}{sgn}", pts, 0.0055, barb_m)

# quill (gold) coming out of the bottom with a little curl
gold_m, _ = principled("Gold", (1.0, 0.68, 0.2, 1), (1.0, 0.6, 0.15, 1), 0.3, 0.25, 1.0)
cdat = bpy.data.curves.new("Quill", "CURVE"); cdat.dimensions = "3D"; cdat.bevel_depth = 0.035; cdat.bevel_resolution = 3
sp = cdat.splines.new("BEZIER"); sp.bezier_points.add(2)
for bp, co in zip(sp.bezier_points, [(0, -0.02, 0.35), (0.02, -0.02, -0.15), (0.2, -0.02, -0.38)]):
    bp.co = co; bp.handle_left_type = bp.handle_right_type = "AUTO"
cdat.materials.append(gold_m)
quill = bpy.data.objects.new("Quill", cdat); sc.collection.objects.link(quill); quill.parent = body_rig
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0.2, -0.02, -0.4))
bb = bpy.context.active_object; bb.data.materials.append(gold_m); bb.parent = body_rig

# face (on the front, upper-middle of the body)
white_m, _ = principled("EyeWhite", (1, 1, 1, 1), (1, 1, 1, 1), 0.15, 0.2)
pupil_m, _ = principled("Pupil", (0.09, 0.03, 0.18, 1), None, 0, 0.15)
hl_m, _ = emit_mat("Highlight", (1, 1, 1, 1), 6)
cheek_m, cheek_e = emit_mat("Cheek", (1.0, 0.45, 0.65, 1), 1.2)
mouth_m, _ = principled("Mouth", (0.25, 0.05, 0.2, 1), None, 0, 0.5)
face = bpy.data.objects.new("Face", None); sc.collection.objects.link(face); face.parent = body_rig
face.location = (0.0, -0.27, 1.25)
eyes, pupils = [], []
for s in (-1, 1):
    eye = bpy.data.objects.new(f"EyeRig{s}", None); sc.collection.objects.link(eye); eye.parent = face
    eye.location = (s * 0.17, 0, 0.05)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, segments=32, ring_count=16)
    w = bpy.context.active_object; w.scale = (0.9, 0.55, 1.1); w.data.materials.append(white_m); w.parent = eye
    for f_ in w.data.polygons: f_.use_smooth = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, segments=24, ring_count=12, location=(0, -0.055, -0.01))
    pu = bpy.context.active_object; pu.scale = (1, 0.6, 1.15); pu.data.materials.append(pupil_m); pu.parent = eye
    for f_ in pu.data.polygons: f_.use_smooth = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(0.03, -0.11, 0.05))
    h = bpy.context.active_object; h.data.materials.append(hl_m); h.parent = pu
    eyes.append(eye); pupils.append(pu)
    bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.055, fill_type="NGON",
                                      location=(s * 0.3, -0.05, -0.14), rotation=(math.radians(90), 0, 0))
    c = bpy.context.active_object; c.scale = (1.3, 1, 0.8); c.data.materials.append(cheek_m); c.parent = face
# smile
md = bpy.data.curves.new("Smile", "CURVE"); md.dimensions = "3D"; md.bevel_depth = 0.018
spl = md.splines.new("POLY"); pts = [(0.09 * math.sin(a), -0.04, -0.14 - 0.045 * math.cos(a))
                                    for a in [math.radians(x) for x in range(-70, 71, 10)]]
spl.points.add(len(pts) - 1)
for i, co in enumerate(pts): spl.points[i].co = (*co, 1)
md.materials.append(mouth_m)
mo = bpy.data.objects.new("Smile", md); sc.collection.objects.link(mo); mo.parent = face

# orbiting sparkles (small 4-point stars)
spark_m, spark_e = emit_mat("Spark", (1.0, 0.72, 0.25, 1), 2.6)
sparks = []
for k in range(3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.06)
    s_ = bpy.data.objects.new(f"Spark{k}", None); sc.collection.objects.link(s_); s_.parent = root
    a1 = bpy.context.active_object; a1.scale = (0.35, 0.35, 2.0); a1.data.materials.append(spark_m); a1.parent = s_
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.06)
    a2 = bpy.context.active_object; a2.scale = (2.0, 0.35, 0.35); a2.data.materials.append(spark_m); a2.parent = s_
    sparks.append(s_)

def pose(f):
    ph = 2 * math.pi * f / NF
    root.location = (0, 0, 0.12 * math.sin(ph))
    body_rig.rotation_euler = (0.05 * math.sin(2 * ph), 0.14 * math.sin(ph + 0.6), 0.1 * math.sin(ph))
    sq = 1 + 0.035 * math.sin(2 * ph)
    body_rig.scale = (1 / math.sqrt(sq), 1, sq)
    # blink at frames 50-55 (once per loop)
    b = 1.0
    if 50 <= f <= 56: b = max(0.08, abs((f - 53) / 3.0))
    for e in eyes: e.scale = (1, 1, b)
    look = 0.025 * math.sin(ph)
    for pu in pupils: pu.location = (look, -0.055, -0.01)
    cheek_e.inputs[1].default_value = 1.0 + 0.4 * (0.5 + 0.5 * math.sin(2 * ph))
    for k, s_ in enumerate(sparks):
        a = ph + k * 2 * math.pi / 3
        s_.location = (1.05 * math.cos(a), -0.6 * math.sin(a), -0.1 - 0.4 * math.sin(a))
        tw = 0.7 + 0.5 * (0.5 + 0.5 * math.sin(3 * a))
        s_.scale = (tw, tw, tw * 1.6)
        s_.rotation_euler = (0, 0.3 * math.sin(a), 0)

t0 = time.time()
for f in range(0, NF, STEP):
    pose(f); sc.frame_set(f + 1)
    sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[mascot] frame {f} {time.time() - t0:.0f}s", flush=True)
print(f"[mascot] total {time.time() - t0:.0f}s", flush=True)
