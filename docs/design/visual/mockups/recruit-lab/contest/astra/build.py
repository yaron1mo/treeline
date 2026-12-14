import bpy, math, random, os
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
os.chdir(Path(__file__).parent)
b=bpy
b.ops.wm.read_factory_settings(use_empty=True)
random.seed(24)
def lin(x):
 x=int(x,16)/255
 return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92
def mat(name,h):
 m=b.data.materials.new(name);m.diffuse_color=tuple(lin(h[i:i+2]) for i in [0,2,4])+(1,);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.94;p.inputs['Specular IOR Level'].default_value=.16
 return m
olive=mat('Weathered olive enamel','615c42'); rim=mat('Rolled rim • dark oxide','3e3929'); wear=mat('Exposed patina','a58465'); pale=mat('Burnished edge','b3a68a');pink=mat('Sunburnt ear leather','a66050'); inner=mat('Warm ear fold','774337'); face=mat('Sandy bristles','bb987a'); nose=mat('Rose snout','dc8178');nost=mat('Nostril','7c4340');eye=mat('Deep umber','251f1a');white=mat('Pale eye','ddc8a9');cloth=mat('Olive brown wool','62513c'); folds=mat('Undershirt','40392b'); hide=mat('Oiled webbing','75553d');boot=mat('Leather boot','58422f');sole=mat('Soles','322a23');metal=mat('Parkerized steel','47443f');dark=mat('Weapon shadow','2b2926');stock=mat('Walnut stock','664736')
def finish(o,n,m):
 o.name=n;o.data.materials.append(m);return o
def ell(n,p,s,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=p);o=b.context.object;o.scale=s;finish(o,n,m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def rod(n,a,c,w,h,m):
 a,c=Vector(a),Vector(c);o=ell(n,(a+c)/2,(w,h,(c-a).length/2+w*.28),m);o.rotation_euler=(c-a).to_track_quat('Z','Y').to_euler();return o
def box(n,p,s,m,bevel=.35):
 b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.dimensions=s;b.ops.object.transform_apply(location=False,rotation=False,scale=True);finish(o,n,m)
 mod=o.modifiers.new('Soft worn corners','BEVEL');mod.width=bevel;mod.segments=2;return o
def bar(n,a,c,w,h,m):
 a,c=Vector(a),Vector(c);o=box(n,(a+c)/2,(w,h,(c-a).length),m);o.rotation_euler=(c-a).to_track_quat('Z','Y').to_euler();return o
for sign,k in [(-1,1.9),(1,-1.7)]:
 x=sign*5
 ell('Trouser knee',(x,k,15),(4.2,4.2,10.5),cloth);ell('Puttee',(x,k,8),(3.8,3.8,5),hide);ell('Field boot',(x,k-1,4),(3.7,4.6,4.3),boot);ell('Toe cap',(x,k-2.6,3),(3.55,3.25,2.4),hide);ell('Sole',(x,k-1.6,1),(3.7,4.6,1.15),sole)
ell('Tunic',(0,1,29),(10,6.4,16),cloth);ell('Collar',(0,0,42),(8,5,4),folds);ell('Belt',(0,.8,23),(10,6.55,2),hide)
for x in [-7,6]:box('Ammunition pouch',(x,-3.3,23.5),(4.2,3.3,5.1),hide)
rod('Crossbelt',(-7,-3.4,39),(6,-4.8,23),1.26,1,hide)
ell('Boar head',(0,0,55),(11.8,8.5,12),face)
for s in [-1,1]:
 o=ell('Heavy folded ear',(s*12,-.1,62.2),(3.7,4.7,10.9),pink);o.rotation_euler=(.30,-s*.44,0)
 o=ell('Dark inner ear',(s*13.9,-2.5,60),(1.85,2.8,7.3),inner);o.rotation_euler=(.30,-s*.39,0)
 ell('Cheek',(s*5.2,-5.7,51.8),(4.9,3.6,4.1),face)
 ell('Eye white',(s*5.45,-8.4,57),(2.3,1.6,2.05),white);ell('Eye pupil',(s*5.03,-9.64,56.9),(.92,.9,1.35),eye)
ell('Protruding muzzle',(0,-8,52),(5.4,3.25,4.1),nose)
for s in [-1,1]:ell('Nostril',(s*1.72,-10.65,52.6),(.98,.70,.9),nost)
# Hand-shaped helmet profile with a flared skirt and rolled edge.
rings=[(62.5,13.2,11.45),(63.1,14.05,12.05),(64.6,14.25,11.9),(66.2,13.65,11.45),(71.5,13.05,10.7),(76,11.45,9.1),(79.6,8.6,7),(82,5.3,4.7),(83.3,1.8,1.65),(83.4,.15,.15)]
N=96
def surf(t,a):
 j=min(int(t),len(rings)-2);u=t-j
 z,rx,ry=[rings[j][i]*(1-u)+rings[j+1][i]*u for i in range(3)]
 warp=(1-t/10)*(.34*cos(3*a+.4)+.26*sin(2*a))
 return Vector((rx*cos(a)+.045*t,ry*sin(a)+.2,z+warp))
verts=[surf(j,2*pi*i/N) for j in range(len(rings)) for i in range(N)]
fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(rings)-1) for i in range(N)]
mesh=b.data.meshes.new('Spun helmet');mesh.from_pydata(verts,[],fs);o=b.data.objects.new('M1 • steel shell',mesh);b.context.collection.objects.link(o);o.data.materials.append(olive);o.data.materials.append(rim)
for f in mesh.polygons:f.use_smooth=True;f.material_index=int(f.index//N<1)
# Stippled patches closely follow curvature of shell.
for n in range(192):
 a=random.choice([-.88,-2.2,2.9,.26,1.13])+random.gauss(0,.15);t=random.choice([1.5,4.5,6.3])+random.gauss(0,.55); da=random.uniform(.018,.12);dt=random.uniform(.035,.25)
 q=[]
 for k in range(7):
  u=2*pi*k/7;v=surf(max(.1,min(7.9,t+dt*sin(u)*random.uniform(.6,1.3))),a+da*cos(u));v+=Vector((v.x*.08,v.y*.09,(v.z-62)*.07)).normalized()*.055;q.append(v)
 me=b.data.meshes.new('Chipped paint');me.from_pydata(q,[],[tuple(range(7))]);ob=b.data.objects.new('Patina fleck',me);b.context.collection.objects.link(ob);ob.data.materials.append(random.choice([wear,wear,pale,rim]))
for a,c,d in [((-8,0,38),(-13,-3.3,31),(-8.1,-8.6,38)),((8,0,38),(9.3,-4.7,30),(-3,-13.1,36))]:
 rod('Sleeve',a,c,4,4.1,cloth);rod('Bent sleeve',c,d,3.3,3.6,hide);ell('Hoof glove',d,(2.55,2.7,2.8),pink)
bar('Rifle stock',(-10.2,-4.8,43.2),(-6.3,-10,40.5),3.7,3.6,stock);bar('Rifle receiver',(-6.3,-10,40.5),(-3.3,-17,40),3.45,3.8,metal);bar('Barrel',(-3.3,-17,40),(.2,-27,43),2.05,2.1,dark);bar('Magazine',(-3.3,-11,35),(-2.8,-11,30),1.65,2.9,metal)
# Local color variation and fine cast, leather, and wool grain.
for material,scale,strength in [(olive,4,.28),(cloth,5,.36),(hide,7,.32),(boot,5,.34),(pink,4,.24),(face,6,.22),(metal,5,.18)]:
 nt=material.node_tree;n=nt.nodes;links=nt.links;p=n.get('Principled BSDF')
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3.0
 ramp=n.new('ShaderNodeValToRGB');base=material.diffuse_color[:3]
 for e,v in zip(ramp.color_ramp.elements,[.4,1.4]):e.color=tuple(c*v for c in base)+(1,)
 links.new(tex.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],p.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=.22
 links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],p.inputs['Normal'])
# Map the approved chipped enamel onto the dome with a fixed object-space projection.
helmet=b.data.objects.get('M1 • steel shell');uv=helmet.data.uv_layers.new(name='Paint projection')
for loop in helmet.data.loops:
 v=helmet.data.vertices[loop.vertex_index].co
 uv.data[loop.index].uv=((40+v.x)/80,1-(67-.8660254*v.y-.5*v.z)/80)
image=b.data.images.load(str(Path.cwd()/'helmet-paint.png'));image.pack()
nodes=olive.node_tree.nodes;links=olive.node_tree.links;tex=nodes.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Closest';tex.extension='EXTEND'
links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
for ob in list(b.data.objects):
 if ob.name.startswith('Patina fleck'):ob.hide_render=True
scene=b.context.scene;scene.render.engine='CYCLES';scene.cycles.use_denoising=False;b.context.preferences.filepaths.save_version=0;scene.cycles.samples=32;scene.render.use_freestyle=True;style=b.data.linestyles.new('Ink edge');b.context.view_layer.freestyle_settings.linesets[0].linestyle=style;style.color=(.023,.017,.013);style.alpha=.88;scene.render.filter_size=.65;scene.render.film_transparent=True;scene.view_settings.view_transform='Standard'
sc=scene.world=b.data.worlds.new('Studio fill');sc.use_nodes=True;sc.node_tree.nodes['Background'].inputs[0].default_value=(.72,.72,.72,1);sc.node_tree.nodes['Background'].inputs[1].default_value=.41
b.ops.object.light_add(type='SUN');l=b.context.object;l.rotation_euler=(.47,-.58,-.2);l.data.energy=2.75;l.data.angle=.3
b.ops.object.camera_add();cam=b.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=80;cam.data.clip_end=1000
def pose(deg,el=60):
 a=math.radians(deg);e=math.radians(el);vec=Vector((cos(e)*sin(a),-cos(e)*cos(a),sin(e)));up=Vector((-sin(e)*sin(a),sin(e)*cos(a),cos(e)));target=up*23;cam.location=target+vec*220;cam.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
def render(name,size):
 style.thickness=.78*size/80;scene.render.resolution_x=size;scene.render.resolution_y=size;scene.render.resolution_percentage=100;scene.render.filepath=str(Path.cwd()/(name+'.png'));b.ops.render.render(write_still=True)
pose(0);style.thickness=.78;scene.render.resolution_x=scene.render.resolution_y=80;scene.render.resolution_percentage=100
b.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'model.blend'))
for name,deg in [('front',0),('mid',22.5),('diagonal',45),('studio',22.5)]:
 pose(deg);render(name,480 if name=='studio' else 80)
