from pathlib import Path
import bpy, math, random
from mathutils import Vector
random.seed(19)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
# worn, low frequency material colors
def mat(name,c,rough=1,noise=0.15):
 m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
 n=m.node_tree.nodes; l=m.node_tree.links; bs=n.get('Principled BSDF'); bs.inputs['Roughness'].default_value=rough
 if noise:
  tex=n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=19; tex.inputs['Detail'].default_value=3; tex.inputs['Roughness'].default_value=.8
  ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.16; ramp.color_ramp.elements[0].color=(*(x*(1-noise) for x in c),1); ramp.color_ramp.elements[1].position=.84; ramp.color_ramp.elements[1].color=(*(min(1,x*(1+noise)) for x in c),1)
  l.new(tex.outputs['Fac'],ramp.inputs[0]); l.new(ramp.outputs[0],bs.inputs['Base Color'])
 else: bs.inputs['Base Color'].default_value=(*c,1)
 return m
helmet=mat('helmet | chipped olive steel',(.16,.18,.12),noise=.5); rim=mat('helmet rim',(.13,.14,.10)); chip=mat('worn helmet scrapes',(.38,.35,.25)); skin=mat('dusty rose skin',(.56,.28,.24)); ear=mat('ear inner',(.43,.16,.15)); muzzle=mat('snout',(.77,.37,.34)); nostril=mat('nostrils',(.30,.12,.12),noise=0); eye=mat('eyes',(.055,.045,.032),noise=0); ivory=mat('eye glints',(.79,.73,.60),noise=0); coat=mat('muddy brown uniform',(.32,.23,.14)); dark=mat('dark straps',(.12,.10,.075)); leather=mat('warm leather',(.38,.25,.15)); boot=mat('boot leather',(.25,.16,.10)); metal=mat('gun metal',(.18,.19,.17)); edge=mat('gun highlights',(.34,.34,.28)); tan=mat('bandage and cloth',(.56,.43,.29))
def uv(name, loc, scale, material, seg=12, rings=8):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); return o
def cube(name,loc,scale,material,bevel=.04):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material)
 if bevel:
  mod=o.modifiers.new('soft worn edges','BEVEL'); mod.width=bevel; mod.segments=1; o.modifiers.new('weighted corners','WEIGHTED_NORMAL')
 return o
def bar(name,a,b,r,material,vertices=8):
 d=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2; bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=d.length,location=mid); o=bpy.context.object; o.name=name; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(material); return o
def ellbar(name,a,b,r,material):
 o=uv(name,(Vector(a)+Vector(b))/2,(r,r,(Vector(b)-Vector(a)).length/2+r*.35),material); o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('Z','Y').to_euler(); return o
# stubby legs and boots
for x in [-.27,.27]:
 ellbar('short trouser leg',(x,0,.47),(x,0,.78),.18,coat)
 uv('boot',(x,-.10,.29),(.20,.25,.18),boot)
 bar('boot cuff',(x,-.01,.43),(x,-.01,.48),.18,tan)
# body and pack
uv('backpack',(0,.21,1.05),(.48,.25,.46),dark)
uv('short thick torso',(0,0,1.04),(.48,.31,.45),coat)
cube('belt',(0,-.015,.91),(.84,.59,.12),dark,.03)
cube('belt buckle',(0,-.32,.92),(.17,.05,.13),tan,.01)
# head, cheeks; forward is negative Y
uv('head',(0,-.005,1.64),(.55,.41,.49),skin,16,10)
uv('left cheek',(-.34,-.29,1.50),(.22,.15,.18),skin)
uv('right cheek',(.34,-.29,1.50),(.22,.15,.18),skin)
# face features on front
for x in [-.27,.27]:
 uv('deep set eye',(x,-.385,1.67),(.050,.022,.035),eye)
 uv('eye glint',(x-.018,-.416,1.69),(.015,.008,.010),ivory,8,6)
uv('broad pink snout',(0,-.438,1.48),(.27,.16,.14),muzzle,12,8)
for x in [-.105,.105]: uv('nostril',(x,-.584,1.49),(.039,.015,.026),nostril,8,6)
bar('mouth',(-.14,-.452,1.35),(.14,-.452,1.35),.018,eye)
# helmet dome, low broad brim. squat ellipsoid
uv('scuffed steel helmet',(0,.015,1.99),(.64,.47,.42),helmet,16,10)
uv('helmet brim',(0,-.045,1.79),(.68,.50,.105),rim,16,8)
uv('helmet upper lip',(0,-.055,1.82),(.66,.49,.075),helmet,16,8)
# ears drooping at helmet sides
for s in [-1,1]:
 o=uv('drooping pig ear',(s*.64,-.02,1.75),(.16,.12,.30),skin,10,8); o.rotation_euler[1]=s*-.28
 o=uv('ear crease',(s*.68,-.125,1.74),(.073,.025,.20),ear,10,8); o.rotation_euler[1]=s*-.25
# distinct chipped painted marks on dome, flattened flecks
for i in range(60):
 theta=random.uniform(0,2*math.pi); phi=random.uniform(.25,1.45)
 x=.64*math.sin(phi)*math.cos(theta); y=.47*math.sin(phi)*math.sin(theta); z=1.99+.42*math.cos(phi)
 if random.random()<.7:
  o=uv('paint scuff',(x,y,z),(.045,.026,.014),chip,6,4); o.rotation_euler[1]=random.random()*3
# arms bent inward
for s in [-1,1]:
 ellbar('sleeve upper',(s*.46,-.03,1.25),(s*.56,-.18,.99),.16,coat)
 ellbar('sleeve forearm',(s*.56,-.18,.99),(s*.24,-.39,.91),.14,leather)
 uv('hand gripping weapon',(s*.20,-.44,.95),(.12,.11,.11),skin)
# gun crossed diagonally in front: stock bottom right to barrel upper left (front view)
bar('rifle stock',(.36,-.46,.75),(.04,-.48,1.10),.105,leather)
bar('rifle receiver',(.08,-.50,1.01),(-.24,-.50,1.35),.095,metal)
bar('rifle long barrel',(-.20,-.50,1.30),(-.48,-.50,1.62),.045,metal)
bar('barrel tip',(-.46,-.50,1.60),(-.52,-.50,1.67),.055,edge)
bar('trigger guard',(.06,-.57,.96),(-.02,-.57,1.05),.022,dark)
# Move the face and body toward the viewer so they remain visible beneath the helmet at the specified high camera angle.
for obj in list(bpy.context.scene.objects):
 if obj.type != 'MESH': continue
 if any(k in obj.name for k in ['helmet', 'paint scuff', 'pig ear', 'ear crease', 'head']): continue
 if any(k in obj.name for k in ['eye', 'snout', 'nostril', 'cheek', 'mouth']): obj.location.y -= .20
 else: obj.location.y -= .38
# lighting camera
world=bpy.context.scene.world; world.color=(.15,.15,.15)
bpy.ops.object.light_add(type='AREA',location=(-3,-4,7)); bpy.context.object.data.energy=280; bpy.context.object.data.size=5
bpy.ops.object.light_add(type='AREA',location=(4,1,4)); bpy.context.object.data.energy=90; bpy.context.object.data.size=4
bpy.ops.object.camera_add(); cam=bpy.context.object; bpy.context.scene.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=3.45
scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE_NEXT'; scene.eevee.taa_render_samples=16
scene.render.film_transparent=True; scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.render.resolution_x=80; scene.render.resolution_y=80; scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'; scene.view_settings.look='Medium High Contrast'; scene.view_settings.exposure=0; scene.view_settings.gamma=1
# point at target adjusted for foot position
center=Vector((0,0,1.10))
def position(deg):
 a=math.radians(deg); cam.location=(6*math.sin(a),-6*math.cos(a),6*math.tan(math.radians(60))+1.10); cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
for name,angle in [('front',0),('mid',22.5),('diagonal',45)]:
 position(angle); scene.render.filepath=str(Path(__file__).with_name(name+'.png')); bpy.ops.render.render(write_still=True)
position(22.5); scene.render.resolution_x=400; scene.render.resolution_y=400; scene.render.filepath=str(Path(__file__).with_name('studio.png')); bpy.ops.render.render(write_still=True)
scene.render.resolution_x=80; scene.render.resolution_y=80; position(0); bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).with_name('model.blend')))
