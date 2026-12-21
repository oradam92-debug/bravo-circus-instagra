import bpy, math, sys, bmesh
from mathutils import Vector
OUT=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
FONT=bpy.data.fonts.load('/tmp/claude-0/cg/suez.ttf')

def gold(name, rough=0.22, col=(1.0,0.72,0.32)):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=1.0
    b.inputs['Roughness'].default_value=rough
    return m
def satin(name,col):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=0.0
    b.inputs['Roughness'].default_value=0.5
    try: b.inputs['Sheen Weight'].default_value=0.0
    except: pass
    try: b.inputs['Coat Weight'].default_value=0.25
    except: pass
    return m
GOLD=gold('gold',0.1,(1.0,0.6,0.2)); GOLD2=gold('gold_dark',0.3,(0.85,0.55,0.2)); PURP=satin('purple',(0.09,0.004,0.22))

def text(body,size,ext,bev,y,mat,bend=0):
    cu=bpy.data.curves.new('t','FONT'); cu.body=body[::-1]; cu.font=FONT; cu.size=size
    cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=4
    o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); o.location.y=y
    o.data.materials.append(mat)
    if bend:
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        bpy.ops.object.convert(target='MESH')
        md=o.modifiers.new('b','SIMPLE_DEFORM'); md.deform_method='BEND'; md.deform_axis='Z'; md.angle=math.radians(bend)
        # bend needs object rotated so X spans; simple deform bends around Z using X length
    return o

# title arched
t=text('קרקס החלומות',1.0,0.3,0.045,0.0,GOLD,bend=-28)
# ribbon (purple band) with slogan
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-1.15,-0.05))
rb=bpy.context.object; rb.scale=(4.6,0.42,1); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=40); bpy.ops.object.mode_set(mode='OBJECT')
sol=rb.modifiers.new('s','SOLIDIFY'); sol.thickness=0.04
md=rb.modifiers.new('b','SIMPLE_DEFORM'); md.deform_method='BEND'; md.deform_axis='Z'; md.angle=math.radians(22)
rb.data.materials.append(PURP)

bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-1.15,-0.09))
rb2=bpy.context.object; rb2.scale=(4.75,0.52,1); bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=40); bpy.ops.object.mode_set(mode='OBJECT')
so2=rb2.modifiers.new('s','SOLIDIFY'); so2.thickness=0.04
m3=rb2.modifiers.new('b','SIMPLE_DEFORM'); m3.deform_method='BEND'; m3.deform_axis='Z'; m3.angle=math.radians(22)
rb2.data.materials.append(GOLD)
s=text('שחלום עולה על כל דמיון',0.30,0.04,0.008,-1.17,GOLD,bend=22); s.location.z=0.03
# compass star medallion above
def star(r1,r2,n,depth,z,loc):
    me=bpy.data.meshes.new('star'); bm=bmesh.new()
    top=bm.verts.new((0,0,depth)); rim=[]
    for i in range(n*2):
        a=math.pi/2+i*math.pi/n; r=r1 if i%2==0 else r2
        rim.append(bm.verts.new((r*math.cos(a),r*math.sin(a),0)))
    for i in range(len(rim)):
        bm.faces.new((top,rim[i],rim[(i+1)%len(rim)]))
    bm.faces.new(rim[::-1]); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('star',me); sc.collection.objects.link(o); o.location=loc; o.data.materials.append(GOLD)
    return o
star(0.55,0.14,8,0.22,0,(0,1.0,0.05)); 
st2=star(0.36,0.12,4,0.18,0,(0,1.0,0.08)); st2.rotation_euler.z=math.pi/4
bpy.ops.mesh.primitive_torus_add(major_radius=0.62,minor_radius=0.045,location=(0,1.0,0.02)); bpy.context.object.data.materials.append(GOLD)
bpy.ops.mesh.primitive_cylinder_add(radius=0.6,depth=0.04,location=(0,1.0,-0.02)); bpy.context.object.data.materials.append(PURP)

# camera
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=6.2
co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=(0,-0.05,10); sc.camera=co
# lights: key, rim, fill + reflection softboxes
def area(loc,rot,energy,size,color=(1,0.93,0.82)):
    l=bpy.data.lights.new('a','AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
area((-4,5,6),(math.radians(-35),math.radians(-30),0),1800,4)
area((5,-3,5),(math.radians(30),math.radians(40),0),900,3,(1,0.8,0.6))
area((0,-2,8),(math.radians(15),0,0),150,6,(1,0.85,0.7))
# world: gradient for metal reflections
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'],sep.inputs[0]); nt.links.new(sep.outputs['Z'],ramp.inputs['Fac'])
ramp.color_ramp.elements[0].color=(0.01,0.005,0.02,1); ramp.color_ramp.elements[1].color=(0.05,0.03,0.06,1)
e=ramp.color_ramp.elements.new(0.55); e.color=(0.03,0.01,0.05,1)
nt.links.new(ramp.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=1.2

# reflection board above camera: horizontal gold-light gradient (what the gold faces mirror)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,25))
bd=bpy.context.object
mb=bpy.data.materials.new('board'); mb.use_nodes=True; nt2=mb.node_tree; nt2.nodes.clear()
outn=nt2.nodes.new('ShaderNodeOutputMaterial'); em=nt2.nodes.new('ShaderNodeEmission')
tc2=nt2.nodes.new('ShaderNodeTexCoord'); sp2=nt2.nodes.new('ShaderNodeSeparateXYZ'); rp2=nt2.nodes.new('ShaderNodeValToRGB')
nt2.links.new(tc2.outputs['Generated'],sp2.inputs[0]); nt2.links.new(sp2.outputs['Y'],rp2.inputs['Fac'])
el=rp2.color_ramp.elements
el[0].position=0.0; el[0].color=(0.02,0.01,0.0,1); el[1].position=1.0; el[1].color=(0.05,0.03,0.01,1)
for p,c in [(0.40,(0.15,0.07,0.01)),(0.47,(1.6,1.1,0.55)),(0.5,(0.5,0.25,0.05)),(0.53,(0.08,0.03,0.0)),(0.58,(1.2,0.8,0.35)),(0.65,(0.2,0.1,0.02))]:
    n=el.new(p); n.color=(*c,1)
nt2.links.new(rp2.outputs['Color'],em.inputs['Color']); em.inputs['Strength'].default_value=3.0
nt2.links.new(em.outputs[0],outn.inputs['Surface']); bd.data.materials.append(mb)
bd.visible_camera=False

sc.render.engine='CYCLES'; sc.cycles.samples=int(sys.argv[-2]); sc.cycles.use_denoising=True
sc.render.film_transparent=True; sc.render.resolution_x=2400; sc.render.resolution_y=1500
sc.view_settings.view_transform='Standard'
sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
print('done')
