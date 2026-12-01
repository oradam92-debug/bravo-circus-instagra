"""
לוכד החלומות – סטינג פתיחה/סגירה בתלת-מימד (יונתן + עמית).
Blender 5.x (bpy) headless, Cycles CPU. מרנדר רק את השכבה התלת-ממדית עם אלפא
(לוכד חלומות זהב + כרטיס הלוגו האמיתי). הרקע, הכוכבים, ה"פיצוץ" והטקסט בעברית
נוספים אחר כך ב-sting_composite.py (Pillow + ffmpeg).

שימוש:
  python3 studio/3d/dreamcatcher_sting.py intro  OUT_DIR [scale=1.0] [samples=32] [step=1]
  python3 studio/3d/dreamcatcher_sting.py outro  OUT_DIR [scale=1.0] [samples=32] [step=1]
scale=0.25 → 270x480 לבדיקה מהירה. step=4 → כל פריים רביעי (בדיקה).
"""
import math, os, sys, random, time
import bpy

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODE = sys.argv[1] if len(sys.argv) > 1 else "intro"
OUT = sys.argv[2] if len(sys.argv) > 2 else f"/tmp/3d/{MODE}"
SCALE = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 32
STEP = int(sys.argv[5]) if len(sys.argv) > 5 else 1
FPS = 25
NFRAMES = {"intro": 65, "outro": 75}[MODE]   # 2.6 s / 3.0 s
LOGO_SRC = os.path.join(REPO, "brand/templates/logo_band.jpg")
LOGO_CROP = (215, 0, 1035, 335)  # רק אזור הלוגו – בלי האקרובטית בפינה הימנית ובלי אמנים בקצוות

os.makedirs(OUT, exist_ok=True)
random.seed(7)

# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out(t):
    t = clamp(t); return 1 - (1 - t) ** 3

def ease_in_out(t):
    t = clamp(t); return t * t * (3 - 2 * t)

def back_out(t, s=1.6):
    t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1

def seg(f, a, b):
    return clamp((f - a) / float(b - a))

def lerp(a, b, t):
    return a + (b - a) * t

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 4
sc.render.film_transparent = True
sc.render.resolution_x = int(1080 * SCALE)
sc.render.resolution_y = int(1920 * SCALE)
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "8"
try:
    sc.view_settings.view_transform = "Standard"   # צבעי הלוגו בדיוק כמו במקור
except Exception:
    pass
sc.view_settings.look = "None"

world = bpy.data.worlds.new("W"); sc.world = world
wn = world.node_tree.nodes
wn["Background"].inputs["Color"].default_value = (0.20, 0.07, 0.32, 1)
wn["Background"].inputs["Strength"].default_value = 0.9

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 50; cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 36
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -10, 0); cam.rotation_euler = (math.radians(90), 0, 0)
# visible height at y=0 ≈ 7.2, width ≈ 4.05

def light(name, kind, loc, energy, color, size=1.0):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    return o, d

def aim(o, target=(0, 0, 0)):
    from mathutils import Vector
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()

k, _ = light("Key", "AREA", (-3, -6, 4), 900, (1.0, 0.85, 0.6), 3); aim(k)
r, _ = light("Rim", "AREA", (3, 4, 2), 700, (0.9, 0.3, 1.0), 3); aim(r)
f_, _ = light("Fill", "AREA", (4, -5, -2), 250, (0.6, 0.5, 1.0), 4); aim(f_)

# ---------------------------------------------------------------- materials
def mat_gold(name, emit=0.3):
    m = bpy.data.materials.new(name)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (1.0, 0.66, 0.18, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.22
    p.inputs["Emission Color"].default_value = (1.0, 0.62, 0.15, 1)
    p.inputs["Emission Strength"].default_value = emit
    return m, p

def mat_emit(name, color, strength):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = color
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    return m, e

gold, gold_p = mat_gold("Gold", 0.3)
thread, thread_e = mat_emit("Thread", (1.0, 0.75, 0.35, 1), 1.2)
bead, bead_e = mat_emit("Bead", (0.75, 0.25, 1.0, 1), 2.0)

def mat_feather():
    m = bpy.data.materials.new("Feather")
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
    ramp = N.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (1.0, 0.7, 0.25, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.42, 0.10, 0.85, 1)
    mid = cr.elements.new(0.35); mid.color = (0.85, 0.6, 0.95, 1)
    L.new(tc.outputs["UV"], sep.inputs[0]); L.new(sep.outputs["Y"], ramp.inputs[0])
    L.new(ramp.outputs[0], p.inputs["Base Color"]); L.new(ramp.outputs[0], p.inputs["Emission Color"])
    p.inputs["Roughness"].default_value = 0.6
    p.inputs["Emission Strength"].default_value = 0.3
    return m, p
feather_m, feather_p = mat_feather()

# ---------------------------------------------------------------- geometry
root = bpy.data.objects.new("Dreamcatcher", None); sc.collection.objects.link(root)

def link(o, parent=root):
    sc.collection.objects.link(o); o.parent = parent; return o

R = 1.35
bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.065, major_segments=96, minor_segments=16,
                                 rotation=(math.radians(90), 0, 0))
ring = bpy.context.active_object; ring.data.materials.append(gold)
for p_ in ring.data.polygons: p_.use_smooth = True
ring.parent = root
# thin outer wrap (twisted cord look)
bpy.ops.mesh.primitive_torus_add(major_radius=R + 0.075, minor_radius=0.018, major_segments=96, minor_segments=8,
                                 rotation=(math.radians(90), 0, 0))
ring2 = bpy.context.active_object; ring2.data.materials.append(gold); ring2.parent = root

def poly_curve(name, pts, depth=0.009, mat=thread, parent=root, closed=False):
    cd = bpy.data.curves.new(name, "CURVE"); cd.dimensions = "3D"
    cd.bevel_depth = depth; cd.bevel_resolution = 2
    sp = cd.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, (x, y, z) in enumerate(pts): sp.points[i].co = (x, y, z, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cd); cd.materials.append(mat)
    return link(o, parent)

# classic dreamcatcher web: each round connects midpoints of the previous round's segments
NP = 9
pts = [(R * math.cos(2 * math.pi * i / NP + math.pi / 2), 0.0, R * math.sin(2 * math.pi * i / NP + math.pi / 2)) for i in range(NP)]
web = []
cur = pts
for rnd in range(6):
    nxt = []
    for i in range(NP):
        a = cur[i]; b = cur[(i + 1) % NP]
        sag = 0.80 if rnd == 0 else 0.86
        m = ((a[0] + b[0]) / 2 * sag, 0.0, (a[2] + b[2]) / 2 * sag)
        nxt.append(m)
    # thread from cur[i] -> nxt[i] -> cur[i+1]
    for i in range(NP):
        web += [cur[i], nxt[i]]
    cur = nxt
web.append(cur[0])
poly_curve("Web", web, 0.008)
# center bead
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12)
cb = bpy.context.active_object; cb.data.materials.append(bead); cb.parent = root
for p_ in cb.data.polygons: p_.use_smooth = True
# small beads on the web
for i in range(0, len(web) - 1, 7):
    x, y, z = web[i]
    if math.hypot(x, z) < 0.25 or math.hypot(x, z) > R - 0.1: continue
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, segments=12, ring_count=6, location=(x, -0.01, z))
    b_ = bpy.context.active_object; b_.data.materials.append(gold); b_.parent = root

def feather_mesh(name, L=1.3, W=0.26, seed=0):
    rnd = random.Random(seed)
    n = 40
    verts, faces, uvs = [], [], []
    for i in range(n + 1):
        t = i / n
        w = W * (math.sin(math.pi * clamp(t * 1.08, 0, 1)) ** 0.65) * (1 - 0.25 * t)
        if 0.2 < t < 0.9 and rnd.random() < 0.07: w *= 0.82      # soft gaps between barbs
        bend = 0.18 * t * t
        z = -t * L
        verts += [(-w, bend + 0.03 * w, z - 0.06 * w), (0.0, bend, z), (w, bend + 0.03 * w, z - 0.06 * w)]
    for i in range(n):
        a = 3 * i; b = 3 * (i + 1)
        faces += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    uv = me.uv_layers.new(name="UV")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            row = vi // 3; col = vi % 3
            uv.data[li].uv = (col / 2.0, row / n)
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(feather_m)
    return me

feathers = []
for j, (fx, length, seed) in enumerate([(-0.65, 1.05, 1), (0.0, 1.35, 2), (0.65, 1.05, 3)]):
    top_z = -math.sqrt(max(R * R - fx * fx, 0)) - 0.05
    piv = bpy.data.objects.new(f"FPivot{j}", None); link(piv); piv.location = (fx, 0, top_z)
    string_len = 0.35 if j != 1 else 0.55
    poly_curve(f"String{j}", [(0, 0, 0), (0, 0, -string_len)], 0.006, thread, piv)
    for k_ in range(2):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, segments=12, ring_count=6,
                                             location=(0, 0, -string_len * (0.45 + 0.4 * k_)))
        bb = bpy.context.active_object; bb.data.materials.append(bead if k_ else gold); bb.parent = piv
    fo = bpy.data.objects.new(f"Feather{j}", feather_mesh(f"FeatherMesh{j}", length, 0.17 + 0.03 * (j == 1), seed))
    link(fo, piv); fo.location = (0, 0, -string_len); fo.rotation_euler = (0, 0, math.radians(8 * (j - 1)))
    qp = [(0, 0.18 * (t / 10) ** 2 - 0.012, -t / 10 * length * 0.97) for t in range(11)]
    poly_curve(f"Quill{j}", qp, 0.012, gold, fo)
    feathers.append((piv, j * 1.7))

# ---------------------------------------------------------------- logo card (real logo image, untouched)
from PIL import Image
crop_path = os.path.join("/tmp", "logo_card_tex.png")
Image.open(LOGO_SRC).convert("RGB").crop(LOGO_CROP).save(crop_path)
cw, ch = LOGO_CROP[2] - LOGO_CROP[0], LOGO_CROP[3] - LOGO_CROP[1]
CARD_W = 3.1; CARD_H = CARD_W * ch / cw
card = bpy.data.objects.new("LogoCard", None); sc.collection.objects.link(card)
bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.radians(90), 0, 0))
plane = bpy.context.active_object; plane.scale = (CARD_W, CARD_H, 1); plane.parent = card
lm = bpy.data.materials.new("Logo"); nt = lm.node_tree; nt.nodes.clear()
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(crop_path); tex.interpolation = "Cubic"
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs[0])
plane.data.materials.append(lm)
# gold frame around the card (the logo itself is not redrawn)
fw = 0.05
for (x, z, sx, sz) in [(0, CARD_H / 2 + fw / 2, CARD_W + 2 * fw, fw), (0, -CARD_H / 2 - fw / 2, CARD_W + 2 * fw, fw),
                       (CARD_W / 2 + fw / 2, 0, fw, CARD_H), (-CARD_W / 2 - fw / 2, 0, fw, CARD_H)]:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0.01, z))
    bar = bpy.context.active_object; bar.scale = (sx, 0.06, sz); bar.data.materials.append(gold); bar.parent = card
# back of the card (so the flip shows a gold back, not a mirrored logo)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.02, 0), rotation=(math.radians(90), 0, 0))
back = bpy.context.active_object; back.scale = (CARD_W, CARD_H, 1); back.data.materials.append(gold); back.parent = card

# ---------------------------------------------------------------- animation (computed per frame)
def pose(f):
    """f = frame index from 0. returns nothing, sets the scene."""
    if MODE == "intro":
        # 0-40 spin in + grow, 40-46 burst, 44-58 logo flips in, dreamcatcher recedes as a halo
        s = ease_out(seg(f, 0, 40))
        root.rotation_euler = (0, 0, math.radians(lerp(-540, 0, s)))
        sc_ = lerp(0.45, 1.0, ease_out(seg(f, 0, 30)))
        rec = ease_in_out(seg(f, 42, 60))
        root.scale = (sc_ * lerp(1, 1.25, rec),) * 3
        root.location = (0, lerp(0, 5.0, rec), lerp(0.15, 0.55, rec))
        glow = lerp(0.3, 1.4, seg(f, 0, 38)) + 5.0 * math.exp(-((f - 44) / 3.0) ** 2)
        lt = seg(f, 43, 55)
        card.scale = (max(0.001, back_out(lt) if f >= 43 else 0.001),) * 3
        card.rotation_euler = (0, 0, math.radians(lerp(110, 0, ease_out(seg(f, 43, 54)))))
        card.location = (0, -1.2, lerp(-0.2, -0.15, lt))
    else:  # outro: drop in from top, spin, burst, logo + space for the Hebrew line under it
        d = ease_out(seg(f, 0, 24))
        root.location = (0, lerp(0, 5.0, ease_in_out(seg(f, 30, 48))), lerp(5.2, 0.9, d))
        root.rotation_euler = (0, 0, math.radians(lerp(-400, 0, ease_out(seg(f, 0, 30)))))
        root.scale = (lerp(0.8, 1.0, d) * lerp(1, 1.25, ease_in_out(seg(f, 30, 48))),) * 3
        glow = lerp(0.4, 1.4, seg(f, 0, 26)) + 5.0 * math.exp(-((f - 30) / 3.0) ** 2)
        lt = seg(f, 29, 41)
        card.scale = (max(0.001, back_out(lt) if f >= 29 else 0.001),) * 3
        card.rotation_euler = (0, 0, math.radians(lerp(-110, 0, ease_out(seg(f, 29, 40)))))
        card.location = (0, -1.2, 0.35)
    gold_p.inputs["Emission Strength"].default_value = glow * 0.35
    thread_e.inputs["Strength"].default_value = 0.9 + glow * 0.6
    bead_e.inputs["Strength"].default_value = 1.5 + glow
    feather_p.inputs["Emission Strength"].default_value = 0.15 + glow * 0.08
    spin_v = 1.0 - ease_out(seg(f, 0, 40 if MODE == "intro" else 30))
    for piv, ph in feathers:
        sway = 0.12 * math.sin(2 * math.pi * f / 38 + ph) + 0.35 * spin_v * math.sin(f / 4 + ph)
        piv.rotation_euler = (sway * 0.6, sway, 0)

t0 = time.time()
frames = list(range(0, NFRAMES, STEP)) if not os.environ.get("ONLY") else [int(x) for x in os.environ["ONLY"].split(",")]
for f in frames:
    pose(f)
    sc.frame_set(f + 1)
    sc.render.filepath = os.path.join(OUT, f"{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"[{MODE}] frame {f} done {time.time() - t0:.0f}s", flush=True)
print(f"[{MODE}] total {time.time() - t0:.0f}s for {len(frames)} frames", flush=True)
