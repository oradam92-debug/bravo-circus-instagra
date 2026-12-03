"""אביב · תלת מימד – חנוכייה פוטוריאליסטית על במת הקרקס (Blender/Cycles, bpy).

הרצה:  python3 studio/3d/hanukkiah.py --out OUT --w 1080 --h 1920 --samples 128 [--frames 75] [--lit 8]
--frames 1 = תמונה בודדת (still.jpg), אחרת רצף PNG + קידוד ffmpeg ל-MP4 25fps.
בלי טקסט בתוך הרינדור – הכותרות של שירה מתווספות בעריכה.
"""
import argparse, math, os, random, subprocess, sys
import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--w", type=int, default=1080)
ap.add_argument("--h", type=int, default=1920)
ap.add_argument("--samples", type=int, default=128)
ap.add_argument("--frames", type=int, default=1)
ap.add_argument("--lit", type=int, default=8, help="כמה נרות דולקים (חוץ מהשמש), מימין לשמאל")
ap.add_argument("--ignite", type=int, default=0, help="פריים שבו נדלק הנר החדש (נר מספר --lit); 0 = כולם דולקים מההתחלה")
ap.add_argument("--cam", default="dolly", choices=["dolly", "opener", "macro", "hero"],
                help="opener = דחיפה קצרה פנימה לפתיח של פרק נרות; macro = מאקרו על הנר הראשון, השמש בבוקה מאחור, דחיפה אל תוך הלהבה (נר ראשון 3.12)")
ap.add_argument("--range", type=int, nargs=2, metavar=("FIRST", "LAST"), help="לרנדר רק פריימים FIRST..LAST (להמשך רינדור שנקטע / חלוקה למנות); בלי קידוד MP4")
ap.add_argument("--push-start", type=int, default=30, help="macro/hero: פריים שבו מתחילה הדחיפה אל הלהבה")
# hero (נרות 2–8, 3.12): פריים רחב עם כל החנוכייה (ספירת נרות), הנר החדש נדלק, ואז דחיפה אל הלהבה החדשה – רינדור אחד = פתיח + סגיר
ap.add_argument("--az", type=float, default=0.0, help="hero: זווית המצלמה במעלות (חיובי = מימין לצופה)")
ap.add_argument("--drift", type=float, default=6.0, help="hero: סיבוב איטי (מעלות) לאורך הפריים הרחב")
ap.add_argument("--elev", type=float, default=0.55, help="hero: גובה המצלמה (מ')")
ap.add_argument("--dist", type=float, default=2.45, help="hero: מרחק בפריים הרחב")
ap.add_argument("--bokeh-seed", type=int, default=7, help="פיזור אחר של אורות הבמה ברקע לכל ערב")
ap.add_argument("--project-only", action="store_true", help="רק לכתוב flame.json (מיקום הלהבה החדשה במסך לכל פריים), בלי רינדור")
ap.add_argument("--warm", type=float, default=0.33, help="שיעור האורות החמים מול הסגולים ברקע (0..1)")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.render.resolution_x, sc.render.resolution_y = a.w, a.h
sc.render.fps = 25
sc.frame_start, sc.frame_end = 1, a.frames
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.film_transparent = False

# ---------- חומרים ----------
def mat(name, base=(0.8, 0.8, 0.8), metal=0.0, rough=0.5, emit=None, strength=0.0, sss=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25)
        b.inputs["Subsurface Scale"].default_value = 0.02
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m

def brass():
    m = mat("brass", (0.95, 0.68, 0.32), metal=1.0, rough=0.22)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    # שריטות ושינויי ברק עדינים – בלי זה מתכת נראית "CG"
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 180; n.inputs["Detail"].default_value = 12
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 0.14; r.inputs["To Max"].default_value = 0.34
    nt.links.new(n.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.04
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def wax():
    return mat("wax", (0.9, 0.78, 0.6), rough=0.5, sss=0.5)

def flame_mat(i):
    m = bpy.data.materials.new(f"flame{i}"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    # גרדיאנט אנכי: בסיס כחלחל → כתום → צהוב-לבן
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.15, 0.25, 1.0, 1)
    e[1].position, e[1].color = 0.3, (1.0, 0.35, 0.05, 1)
    e.new(0.75).color = (1.0, 0.7, 0.3, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 3.5
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(em.outputs[0], mix.inputs[1]); nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m

M_BRASS, M_WAX = brass(), wax()
M_WICK = mat("wick", (0.02, 0.015, 0.01), rough=0.9)
M_FLOOR = mat("stage", (0.035, 0.015, 0.045), rough=0.3, coat=0.3)
_nt = M_FLOOR.node_tree; _n = _nt.nodes.new("ShaderNodeTexNoise"); _n.inputs["Scale"].default_value = 6
_r = _nt.nodes.new("ShaderNodeMapRange"); _r.inputs["To Min"].default_value = 0.3; _r.inputs["To Max"].default_value = 0.6
_nt.links.new(_n.outputs["Fac"], _r.inputs["Value"]); _nt.links.new(_r.outputs["Result"], _nt.nodes["Principled BSDF"].inputs["Roughness"])

def obj(o, m):
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o

# ---------- החנוכייה ----------
SPACING, BASE_Z, ARM_Z = 0.11, 0.0, 0.42
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.16, depth=0.03, location=(0, 0, 0.015)); obj(bpy.context.object, M_BRASS)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.022, depth=ARM_Z, location=(0, 0, ARM_Z / 2)); obj(bpy.context.object, M_BRASS)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.04, location=(0, 0, 0.12)); obj(bpy.context.object, M_BRASS)
bpy.context.object.scale.z = 0.7
# זרועות – קשתות (חצאי טורוס) כמו חנוכייה קלאסית
for k in range(1, 5):
    r = k * SPACING
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.011, major_segments=128, minor_segments=24,
                                     location=(0, 0, ARM_Z), rotation=(math.pi / 2, 0, 0))
    t = obj(bpy.context.object, M_BRASS)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    for v in t.data.vertices:
        v.select = v.co.y > 1e-4  # אחרי הסיבוב: y מקומי = למעלה בעולם → משאירים את החצי התחתון
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")

xs = [(-4 + i) * SPACING for i in range(9)]  # i=4 = שמש
cups = []
for i, x in enumerate(xs):
    top = ARM_Z + (0.10 if i == 4 else 0.0)
    if i == 4:
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.012, depth=0.10, location=(0, 0, ARM_Z + 0.05)); obj(bpy.context.object, M_BRASS)
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.012, radius2=0.026, depth=0.035, location=(x, 0, top + 0.0175)); obj(bpy.context.object, M_BRASS)
    cups.append((x, top + 0.035))

# נרות + להבות. הדלקה מימין לשמאל (מנקודת מבט הצופה: x חיובי = ימין)
order = [8, 7, 6, 5, 3, 2, 1, 0]
lit = set(order[: a.lit]) | {4}
flames = []
for i, (x, z) in enumerate(cups):
    h = 0.13 + random.uniform(-0.004, 0.004)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0105, depth=h, location=(x, 0, z + h / 2)); c = obj(bpy.context.object, M_WAX)
    # טפטוף שעווה קטן – אי-סדירות שעושה את זה אמיתי
    # במאקרו הטפטוף פונה למצלמה ונראה כמו חור כהה בנר (רוני, נר ראשון 3.12) – מעבירים אותו לצד האחורי
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.004, location=(x + (-0.009 if a.cam == "macro" else 0.009), 0.004, z + h - random.uniform(0.01, 0.04))); obj(bpy.context.object, M_WAX)
    bpy.context.object.scale.z = 2.2
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0012, depth=0.012, location=(x, 0, z + h + 0.005)); obj(bpy.context.object, M_WICK)
    if i in lit:
        fz = z + h + 0.014
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.0085, location=(x, 0, fz + 0.004)); f = bpy.context.object
        f.scale = (1, 1, 2.9); obj(f, flame_mat(i))
        bpy.ops.object.light_add(type="POINT", location=(x, 0, fz + 0.01)); L = bpy.context.object
        L.data.energy = 1.4; L.data.color = (1.0, 0.62, 0.3); L.data.shadow_soft_size = 0.006
        flames.append((f, L, random.uniform(0, 100), i == order[a.lit - 1] and a.ignite > 0))

# הבהוב – רעש עדין בגובה, נטייה ועוצמה
def ignite_curve(fr):
    # נר שנדלק: לפני – כלום; 0–6 פריימים – הלהבה גדלה, קפיצה קטנה מעל הגודל ונרגעת (כמו פתיל אמיתי)
    d = fr - a.ignite
    if d < 0: return 0.0
    if d < 6: return (d / 6) ** 1.5 * 1.25
    return 1 + 0.25 * math.exp(-(d - 6) / 4)

for f, L, ph, new in flames:
    for fr in range(1, a.frames + 1):
        t = fr / 25.0 + ph
        s = 1 + 0.12 * math.sin(t * 11.3) * math.sin(t * 3.7 + 1)
        g = ignite_curve(fr) if new else 1.0
        f.scale = (g * 0.9 + 0.1 * (g > 0), g + 1e-4, 2.9 * s * g + 1e-4)
        f.rotation_euler = (0.06 * math.sin(t * 5.1), 0.08 * math.sin(t * 4.3), 0)
        L.data.energy = 1.4 * (0.85 + 0.15 * s) * g
        if a.frames > 1:
            f.keyframe_insert("scale", frame=fr); f.keyframe_insert("rotation_euler", frame=fr); L.data.keyframe_insert("energy", frame=fr)

# ---------- במה ----------
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0)); obj(bpy.context.object, M_FLOOR)
# אורות במה מטושטשים ברקע (בוקה) בסגול-זהב של המותג
_rb = random.Random(a.bokeh_seed)
for k in range(26):
    x, z = _rb.uniform(-3, 3), _rb.uniform(0.3, 3.5)
    col = (0.55, 0.2, 1.0) if _rb.random() > a.warm * 1.5 else _rb.choice([(1.0, 0.7, 0.25), (1.0, 0.5, 0.15)])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=_rb.uniform(0.03, 0.07), location=(x, 6 + _rb.uniform(0, 3), z))
    obj(bpy.context.object, mat(f"bokeh{k}", emit=col, strength=_rb.uniform(6, 18)))
# אור מילוי סגול מאחור + אור כתר זהוב
bpy.ops.object.light_add(type="AREA", location=(0, 2.5, 1.6)); L = bpy.context.object
L.data.energy = 30; L.data.size = 2; L.data.color = (0.5, 0.25, 1.0); L.rotation_euler = (math.radians(-60), 0, 0)
bpy.ops.object.light_add(type="SPOT", location=(-1.2, -1.0, 2.4)); L = bpy.context.object
L.data.energy = 90; L.data.spot_size = math.radians(30); L.data.color = (1.0, 0.8, 0.55); L.data.shadow_soft_size = 0.3
L.rotation_euler = (Vector((0, 0, 0.4)) - L.location).to_track_quat("-Z", "Y").to_euler()

# ערפל במה (volume) – אלומות אור, הדבר שהכי מוכר "במה אמיתית"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.002, 0.008, 1)
vol = w.node_tree.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value = 0.025
w.node_tree.links.new(vol.outputs[0], w.node_tree.nodes["World Output"].inputs["Volume"])

# ---------- מצלמה: 50 מ"מ, עומק שדה, דולי איטי + רעד יד קל ----------
bpy.ops.object.empty_add(location=(0, 0, 0.36)); tgt = bpy.context.object
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 45; cam.data.sensor_width = 36
cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 2.0
tr = cam.constraints.new("TRACK_TO"); tr.target = tgt
if a.cam == "macro":
    # הנר הראשון = הקיצוני מימין (x חיובי). המצלמה מימין-קדימה, כך שהשמש יושבת מאחוריו בעומק, מטושטשת
    fx, fz = xs[order[0]], cups[order[0]][1] + 0.144
    tgt.location = (fx - 0.03, 0, fz - 0.01)
    cam.data.lens = 60; cam.data.dof.aperture_fstop = 1.8
if a.cam == "hero":
    nx, nz = xs[order[a.lit - 1]], cups[order[a.lit - 1]][1] + 0.144   # הלהבה של הנר החדש
for fr in range(1, a.frames + 1):
    p = (fr - 1) / max(1, a.frames - 1)
    if a.cam == "hero":
        q = min(1.0, max(0.0, (fr - a.push_start) / max(1, a.frames - a.push_start)))
        e = q ** 2.4                      # דחיפה שמאיצה אל תוך הלהבה החדשה
        hold = min(1.0, (fr - 1) / max(1, a.push_start - 1))
        ang = math.radians(a.az + a.drift * hold)
        d = a.dist - (a.dist - 0.07) * e
        tx, tz = 0.0 + (nx - 0.0) * e, 0.38 + (nz - 0.38) * e
        jx, jz = 0.0015 * math.sin(fr * 0.9), 0.0012 * math.sin(fr * 1.3 + 2)
        tgt.location = (tx, 0, tz)
        cam.location = (tx + d * math.sin(ang) + jx, -d * math.cos(ang), a.elev + (nz + 0.01 - a.elev) * e + jz)
        cam.data.dof.aperture_fstop = 2.8 - 1.0 * e
        if a.frames > 1:
            cam.keyframe_insert("location", frame=fr); tgt.keyframe_insert("location", frame=fr)
            cam.data.dof.keyframe_insert("aperture_fstop", frame=fr)
        continue
    if a.cam == "macro":
        q = min(1.0, max(0.0, (fr - a.push_start) / max(1, a.frames - a.push_start)))
        e = q ** 2.2  # דחיפה שמאיצה אל תוך הלהבה
        ang = math.radians(74 - 6 * p); d = 0.62 - 0.53 * e
        jx, jz = 0.0012 * math.sin(fr * 0.9), 0.001 * math.sin(fr * 1.3 + 2)
        tgt.location = (fx - 0.03 * (1 - e), 0, fz - 0.01 + 0.012 * e)
        cam.location = (fx + d * math.sin(ang) + jx, -d * math.cos(ang), fz + 0.05 * (1 - e) + 0.004 + jz)
        if a.frames > 1:
            cam.keyframe_insert("location", frame=fr); tgt.keyframe_insert("location", frame=fr)
        continue
    if a.cam == "opener":
        e = 1 - (1 - p) ** 2  # מאטה לקראת הסוף – תנועת מצלמה עם משקל
        ang = math.radians(4 - 4 * e); d = 2.5 - 0.2 * e
    else:
        ang = math.radians(-14 + 22 * p); d = 2.35 - 0.3 * p
    jx, jz = 0.002 * math.sin(fr * 0.9), 0.0015 * math.sin(fr * 1.3 + 2)
    cam.location = (d * math.sin(ang) + jx, -d * math.cos(ang), 0.55 + jz)
    if a.frames > 1:
        cam.keyframe_insert("location", frame=fr)

# ---------- רינדור ----------
os.makedirs(a.out, exist_ok=True)
if a.cam == "hero" and a.frames > 1:
    # לבניית הסרטון: איפה הפתיל/הלהבה של הנר החדש על המסך (0..1, y מלמעלה) – לניצוץ שמדליק אותו
    import json
    from bpy_extras.object_utils import world_to_camera_view
    pos = {}
    for fr in range(1, a.frames + 1):
        sc.frame_set(fr)
        v = world_to_camera_view(sc, cam, Vector((nx, 0, nz - 0.01)))
        pos[fr] = [v.x, 1 - v.y]
    json.dump(pos, open(os.path.join(a.out, "flame.json"), "w"))
    if a.project_only: sys.exit(0)
sc.render.image_settings.file_format = "PNG"
# "עדשה אמיתית": הילה סביב מקורות אור + גרעין עדין – רינדור נקי מדי מסגיר CG
LOOK = ("format=gbrp,split[a][b];[b]curves=all='0/0 0.75/0 1/1',gblur=sigma=18[g];"
        "[a][g]blend=all_mode=screen:all_opacity=0.55,noise=alls=5:allf=t,format=yuv420p")
if a.frames == 1:
    raw = os.path.join(a.out, "still_raw.png")
    sc.render.filepath = raw; bpy.ops.render.render(write_still=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-vf", LOOK.replace(",format=yuv420p", ""),
                    os.path.join(a.out, "still.jpg")], check=True)
else:
    sc.render.filepath = os.path.join(a.out, "f_####")
    if a.range:
        sc.frame_start, sc.frame_end = a.range
        bpy.ops.render.render(animation=True); sys.exit(0)
    bpy.ops.render.render(animation=True)
    mp4 = os.path.join(a.out, "anim.mp4")
    # גרעין צילום עדין – רינדור נקי מדי מסגיר CG
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "25", "-i", os.path.join(a.out, "f_%04d.png"),
                    "-vf", LOOK, "-c:v", "libx264", "-crf", "17", mp4], check=True)
    print("MP4:", mp4)
