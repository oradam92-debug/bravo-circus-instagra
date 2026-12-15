"""3D render of the chosen Bravo logo (logo 2: Noto Serif Hebrew Black, gold 'קרקס' + red 'בראבו').
usage: python3 render_logo.py font.ttf out.png [samples] [gold]
Transparent PNG. Hebrew is typed in visual (left-to-right) order because Blender text is LTR.
"""
import sys, math, bpy, bmesh
font_p, out_p = sys.argv[1], sys.argv[2]
samples = int(sys.argv[3]) if len(sys.argv) > 3 else 96
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
font = bpy.data.fonts.load(font_p)

GOLD_STOPS = [(0, (255, 243, 200)), (.25, (240, 205, 120)), (.47, (196, 146, 58)), (.53, (122, 80, 26)), (.7, (214, 168, 80)), (.88, (252, 230, 160)), (1, (170, 120, 45))]
RED_STOPS = [(0, (214, 40, 58)), (.3, (186, 16, 40)), (.5, (150, 8, 30)), (.56, (112, 4, 22)), (.8, (166, 12, 36)), (.95, (200, 34, 52)), (1, (120, 6, 24))]
def srgb2lin(c):
    c = c/255; return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4

def mat_face(name, stops, lo, hi, gloss=0.25):
    """Front face: the logo's own vertical gradient (as in logo 2) + a little gloss so it catches the light."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    b = t.nodes['Principled BSDF']
    tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ')
    mr = t.nodes.new('ShaderNodeMapRange'); rp = t.nodes.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = hi; mr.inputs['From Max'].default_value = lo   # top of letter = 0
    t.links.new(tc.outputs['Object'], sp.inputs[0]); t.links.new(sp.outputs['Y'], mr.inputs['Value'])
    t.links.new(mr.outputs['Result'], rp.inputs['Fac'])
    el = rp.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*[srgb2lin(c) for c in stops[0][1]], 1)
    el[1].position, el[1].color = stops[-1][0], (*[srgb2lin(c) for c in stops[-1][1]], 1)
    for pos, c in stops[1:-1]:
        ne = el.new(pos); ne.color = (*[srgb2lin(x) for x in c], 1)
    t.links.new(rp.outputs['Color'], b.inputs['Base Color'])
    t.links.new(rp.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.55
    b.inputs['Metallic'].default_value = 0.35; b.inputs['Roughness'].default_value = gloss
    return m
def mat_metal(name, base, rough=0.22):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = rough
    return m
GOLD = mat_face('gold_face', GOLD_STOPS, -0.42, 0.42)
RED = mat_face('red_face', RED_STOPS, -0.42, 0.42, gloss=0.15)
SIDE = mat_metal('gold_side', (0.75, 0.45, 0.14), 0.28)
RIM = mat_metal('gold_rim', (0.95, 0.68, 0.28), 0.18)

def text_obj(body, x, size, face_mat, side_mat, y=0.0, depth=0.11, bevel=0.022):
    bpy.ops.object.text_add(location=(x, y, 0))
    o = bpy.context.object; o.data.body = body; o.data.font = font
    o.data.size = size; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'
    o.data.extrude = depth*size; o.data.bevel_depth = bevel*size; o.data.bevel_resolution = 4
    bpy.ops.object.convert(target='MESH')
    o.data.materials.append(face_mat); o.data.materials.append(side_mat)
    for p in o.data.polygons:            # front faces keep the face colour, bevel + sides get the gold side
        p.material_index = 0 if p.normal.z > 0.92 else 1
    return o

# visual order: left word = בראבו (red), right word = קרקס (gold)
ALL_GOLD = len(sys.argv) > 4 and sys.argv[4] == 'gold'     # owner: 'קרקס בראבו' in the same gold as 'קרקס החלומות'
red = text_obj('ובארב', -1.20, 1.0, mat_face('gold_face2', GOLD_STOPS, -0.42, 0.42) if ALL_GOLD else RED, SIDE if ALL_GOLD else RIM)
gold = text_obj('סקרק', 1.12, 1.0, GOLD, SIDE)
pres = text_obj('גיצמ', 0.0, 0.30, mat_face('pres_face', GOLD_STOPS, -0.13, 0.13), SIDE, y=-0.86, depth=0.08)

# camera: slightly below, looking a touch up (the light of the gate is below the logo)
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 85
cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -2.0, 14.5); cam.rotation_euler = (math.radians(-8), 0, 0)
cam.rotation_euler = (math.radians(8), 0, 0)
cam.location = (0, -2.35, 15.5)

def area(name, loc, rot, size, energy, color):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o)
area('key', (-4, 5, 7), (math.radians(-35), math.radians(-25), 0), 6, 1600, (1, 0.96, 0.9))
area('gate', (0, -6, 3), (math.radians(65), 0, 0), 10, 1400, (1, 0.72, 0.38))   # warm light from the gate below
area('rim', (0, 4, -2), (math.radians(-120), 0, 0), 8, 900, (1, 0.85, 0.6))
# reflection panel above the camera: a banded gradient the flat gold faces mirror (classic polished-gold bands)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.4, 17.5))
pl = bpy.context.object; pl.scale = (40, 14, 1); pl.rotation_euler = (math.radians(180), 0, 0)
pl.visible_camera = False; pl.visible_shadow = False
pm = bpy.data.materials.new('panel'); pm.use_nodes = True; pt = pm.node_tree
for n in list(pt.nodes): pt.nodes.remove(n)
o = pt.nodes.new('ShaderNodeOutputMaterial'); e = pt.nodes.new('ShaderNodeEmission')
tc2 = pt.nodes.new('ShaderNodeTexCoord'); sp = pt.nodes.new('ShaderNodeSeparateXYZ'); rp = pt.nodes.new('ShaderNodeValToRGB')
pt.links.new(tc2.outputs['Generated'], sp.inputs[0]); pt.links.new(sp.outputs['Y'], rp.inputs['Fac'])
el = rp.color_ramp.elements
el[0].position = 0.0; el[0].color = (0.15, 0.08, 0.03, 1); el[1].position = 1.0; el[1].color = (0.15, 0.08, 0.03, 1)
for pos, c in [(0.455, (1.6, 1.35, 0.95)), (0.49, (2.6, 2.3, 1.7)), (0.505, (0.35, 0.2, 0.08)), (0.525, (1.2, 0.85, 0.45)), (0.555, (2.2, 1.7, 1.0))]:
    ne = el.new(pos); ne.color = (*c, 1)
pt.links.new(rp.outputs['Color'], e.inputs['Color']); e.inputs['Strength'].default_value = 1.0
pt.links.new(e.outputs['Emission'], o.inputs['Surface']); pl.data.materials.append(pm)

# world: warm stage bounce below, deep blue above (gives the metal something to reflect)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (1.0, 0.62, 0.25, 1)
ramp.color_ramp.elements[1].position = 0.62; ramp.color_ramp.elements[1].color = (0.06, 0.07, 0.25, 1)
nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.9

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 2600, 980
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.filepath = out_p
bpy.ops.render.render(write_still=True)
print('rendered', out_p)
