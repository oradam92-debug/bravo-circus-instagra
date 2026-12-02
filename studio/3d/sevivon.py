"""אביב · תלת מימד – סביבון פליז מסתובב על במה סגולה (Blender/Cycles, bpy). בלי אותיות ובלי טקסט ברינדור.
הרצה: python3 sevivon.py --out DIR --w 540 --h 960 --samples 16 --frames 40
"""
import argparse, math, os, random, sys
import bpy
from mathutils import Vector
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--w", type=int, default=540); ap.add_argument("--h", type=int, default=960)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--frames", type=int, default=40)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = a.w, a.h; sc.render.fps = 25
sc.frame_start, sc.frame_end = 1, a.frames
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"

def mat(name, base, metal=0.0, rough=0.5, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = strength
    return m
def brass():
    m = mat("brass", (0.95, 0.68, 0.32), 1.0, 0.22); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 160; n.inputs["Detail"].default_value = 12
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 0.12; r.inputs["To Max"].default_value = 0.34
    nt.links.new(n.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.05
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m
BR = brass(); PURPLE = mat("gem", (0.35, 0.08, 0.6), 0.0, 0.08)

# --- סביבון: גוף מרובע עם פאזה, פירמידה למטה, ידית למעלה, טבעת סגולה ---
root = bpy.data.objects.new("sev", None); sc.collection.objects.link(root)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.62)); body = bpy.context.object; body.scale = (0.5, 0.5, 0.55)
bpy.ops.object.transform_apply(scale=True)
bv = body.modifiers.new("bv", "BEVEL"); bv.width = 0.05; bv.segments = 4
body.data.materials.append(BR)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.354, radius2=0.0, depth=0.42, location=(0, 0, 0.13), rotation=(math.pi, 0, math.pi / 4))
tip = bpy.context.object; tip.modifiers.new("bv", "BEVEL").width = 0.02; tip.data.materials.append(BR)
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.42, location=(0, 0, 1.1)); h = bpy.context.object; h.data.materials.append(BR)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(0, 0, 1.33)); k = bpy.context.object; k.data.materials.append(BR)
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.025, location=(0, 0, 0.92)); t = bpy.context.object; t.data.materials.append(PURPLE)
# פאנל שקוע עדין בכל פאה (בלי אותיות) – אבן סגולה קטנה
for i in range(4):
    ang = i * math.pi / 2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0.235 * math.cos(ang), 0.235 * math.sin(ang), 0.62))
    g = bpy.context.object; g.scale = (1, 1, 1); g.data.materials.append(PURPLE); g.parent = root
for o in (body, tip, h, k, t): o.parent = root
for o in root.children:
    for p in o.data.polygons: p.use_smooth = o is not body
# --- רצפה ורקע ---
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.08)); fl = bpy.context.object
fm = mat("floor", (0.08, 0.03, 0.14), 0.3, 0.25); fl.data.materials.append(fm)
nt = fm.node_tree; n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 40
r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 0.15; r.inputs["To Max"].default_value = 0.45
nt.links.new(n.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs["Result"], nt.nodes["Principled BSDF"].inputs["Roughness"])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.01, 0.06, 1)
# נקודות בוקה מאחור (נורות במה)
for i in range(22):
    x = random.uniform(-3, 3); z = random.uniform(0.5, 4.5)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(0.04, 0.08), location=(x * 2, 11 + random.uniform(0, 3), z * 1.4))
    s = bpy.context.object; c = random.choice([(1.0, 0.75, 0.35), (0.7, 0.3, 1.0), (1.0, 0.85, 0.6)])
    s.data.materials.append(mat(f"bk{i}", c, emit=c, strength=random.uniform(25, 60)))
# --- אורות ---
def light(kind, loc, energy, color, size=1.0):
    L = bpy.data.lights.new(kind + str(loc), kind); L.energy = energy; L.color = color
    if kind == "AREA": L.size = size
    o = bpy.data.objects.new(L.name, L); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
light("AREA", (2.2, -2.5, 3.0), 550, (1.0, 0.85, 0.65), 1.5)
light("AREA", (-2.5, 1.5, 2.2), 380, (0.6, 0.3, 1.0), 2.0)
light("SPOT", (0, 1.2, 4.5), 900, (1.0, 0.9, 0.7))
# --- אנימציה: סיבוב עם האטה קלה ונדנוד ---
for f in range(1, a.frames + 1):
    tt = (f - 1) / 25.0
    root.rotation_euler = (0.10 * math.sin(tt * 9), 0.10 * math.cos(tt * 9), tt * 2 * math.pi * 2.2)
    root.keyframe_insert("rotation_euler", frame=f)
# --- מצלמה 50 מ"מ, f/2.8, דחיפה איטית + רעד יד ---
cam = bpy.data.cameras.new("cam"); cam.lens = 50; cam.dof.use_dof = True; cam.dof.aperture_fstop = 1.8
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
tgt = bpy.data.objects.new("tgt", None); tgt.location = (0, 0, 0.62); sc.collection.objects.link(tgt); cam.dof.focus_object = tgt
tr = co.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
for f in range(1, a.frames + 1):
    u = (f - 1) / max(1, a.frames - 1); e = 1 - (1 - u) ** 2
    co.location = (0.02 * math.sin(f * 0.7), -3.3 + 0.5 * e + 0.015 * math.cos(f * 1.1), 1.35 - 0.12 * e)
    co.keyframe_insert("location", frame=f)
sc.render.image_settings.file_format = "PNG"; sc.render.filepath = os.path.join(a.out, "f_")
bpy.ops.render.render(animation=True)
