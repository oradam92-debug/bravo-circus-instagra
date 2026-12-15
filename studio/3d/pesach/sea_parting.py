import bpy, math, sys, os
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'sea.png'
W = int(argv[1]) if len(argv) > 1 else 720
H = int(argv[2]) if len(argv) > 2 else 900
SAMPLES = int(argv[3]) if len(argv) > 3 else 64
HERE = os.path.dirname(os.path.abspath(__file__))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10
sc.cycles.transmission_bounces = 8
sc.cycles.volume_bounces = 1
sc.render.resolution_x = W
sc.render.resolution_y = H
sc.render.filepath = OUT
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

# world: spring sky gradient
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
nt = world.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.6
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (1.0, 0.72, 0.55, 1)
ramp.color_ramp.elements[1].color = (0.22, 0.55, 0.95, 1)
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.3
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])

def mat_water():
    m = bpy.data.materials.new('water'); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    p = n['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.6, 0.95, 0.97, 1)
    p.inputs['Roughness'].default_value = 0.04
    p.inputs['IOR'].default_value = 1.33
    p.inputs['Transmission Weight'].default_value = 1.0
    vol = n.new('ShaderNodeVolumeAbsorption'); vol.inputs['Color'].default_value = (0.1, 0.62, 0.72, 1); vol.inputs['Density'].default_value = 0.12
    l.new(vol.outputs[0], n['Material Output'].inputs['Volume'])
    return m

def wall(x0, x1):
    cx = (x0 + x1) / 2; w = abs(x1 - x0)
    bpy.ops.mesh.primitive_cube_add(location=(cx, 28, 6.5), scale=(w / 2, 32, 6.5))
    o = bpy.context.active_object
    sub = o.modifiers.new('s', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = 6; sub.render_levels = 6
    t = bpy.data.textures.new('n' + str(x0), 'CLOUDS'); t.noise_scale = 1.6; t.noise_depth = 3
    dsp = o.modifiers.new('d', 'DISPLACE'); dsp.texture = t; dsp.strength = 0.7; dsp.mid_level = 0.5
    t2 = bpy.data.textures.new('f' + str(x0), 'CLOUDS'); t2.noise_scale = 0.35; t2.noise_depth = 2
    d2 = o.modifiers.new('d2', 'DISPLACE'); d2.texture = t2; d2.strength = 0.12
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat_water())
    return o

wall(-16, -2.3)
wall(2.3, 16)

# wet seabed
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 40, 0))
fl = bpy.context.active_object
m = bpy.data.materials.new('sand'); m.use_nodes = True
p = m.node_tree.nodes['Principled BSDF']
p.inputs['Base Color'].default_value = (0.13, 0.10, 0.08, 1); p.inputs['Roughness'].default_value = 0.06
bt = m.node_tree.nodes.new('ShaderNodeTexWave'); bt.inputs['Scale'].default_value = 1.2; bt.inputs['Distortion'].default_value = 6
bp = m.node_tree.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25
m.node_tree.links.new(bt.outputs['Fac'], bp.inputs['Height']); m.node_tree.links.new(bp.outputs['Normal'], p.inputs['Normal'])
fl.data.materials.append(m)

# stage disc (our rose-of-winds floor)
bpy.ops.mesh.primitive_circle_add(radius=2.3, location=(0, 3.4, 0.03), vertices=128, fill_type='NGON')
disc = bpy.context.active_object
dm = bpy.data.materials.new('compass'); dm.use_nodes = True
nn = dm.node_tree.nodes; ll = dm.node_tree.links
img = nn.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(os.path.join(HERE, 'compass.png'))
tcc = nn.new('ShaderNodeTexCoord'); mp = nn.new('ShaderNodeMapping')
mp.inputs['Location'].default_value = (0.5, 0.5, 0); mp.inputs['Scale'].default_value = (0.25, 0.25, 1)
ll.new(tcc.outputs['Object'], mp.inputs['Vector']); ll.new(mp.outputs['Vector'], img.inputs['Vector'])
pd = nn['Principled BSDF']
ll.new(img.outputs['Color'], pd.inputs['Base Color'])
ll.new(img.outputs['Color'], pd.inputs['Emission Color'])
pd.inputs['Emission Strength'].default_value = 1.2
pd.inputs['Roughness'].default_value = 0.25
disc.data.materials.append(dm)
bpy.ops.mesh.primitive_torus_add(major_radius=2.33, minor_radius=0.06, location=(0, 3.4, 0.05))
rim = bpy.context.active_object; rm = bpy.data.materials.new('rim'); rm.use_nodes = True
rp = rm.node_tree.nodes['Principled BSDF']; rp.inputs['Base Color'].default_value = (0.95, 0.72, 0.3, 1); rp.inputs['Metallic'].default_value = 1.0; rp.inputs['Roughness'].default_value = 0.2
rim.data.materials.append(rm)

# lights: low sun from far end of the corridor, warm
bpy.ops.object.light_add(type='SUN', location=(0, 60, 10))
sun = bpy.context.active_object; sun.data.energy = 4.0; sun.data.color = (1.0, 0.88, 0.75); sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(-70), 0, math.radians(180))
bpy.ops.object.light_add(type='AREA', location=(0, 2, 7))
a = bpy.context.active_object; a.data.energy = 900; a.data.size = 5; a.data.color = (1.0, 0.92, 0.8)
a.rotation_euler = (0, 0, 0)

# glow at the end of the corridor
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 70, 3), rotation=(math.radians(90), 0, 0))
g = bpy.context.active_object; gm = bpy.data.materials.new('glow'); gm.use_nodes = True
gp = gm.node_tree.nodes['Principled BSDF']; gp.inputs['Emission Color'].default_value = (1, 0.85, 0.6, 1); gp.inputs['Emission Strength'].default_value = 25
g.data.materials.append(gm)
# camera
bpy.ops.object.camera_add(location=(0, -4.5, 0.9))
cam = bpy.context.active_object; sc.camera = cam
cam.data.lens = 26
tgt = bpy.data.objects.new('t', None); bpy.context.collection.objects.link(tgt); tgt.location = (0, 12, 3.9)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

bpy.ops.render.render(write_still=True)
print('DONE', OUT)
