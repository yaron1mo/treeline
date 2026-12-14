import bpy, math, os, random
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
out=Path(__file__).parent
b=bpy
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
random.seed(215)
def mat(name,hexcol,camo=False):
 m=b.data.materials.new(name);m.use_nodes=True
 rgb=tuple((int(hexcol[i:i+2],16)/255)**2.2 for i in (0,2,4))
 m.diffuse_color=(*rgb,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.88
 if camo:
  n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=4.4;n.inputs['Detail'].default_value=2.2
  ramp=m.node_tree.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp;r.interpolation='CONSTANT'
  for el,k,col in [(r.elements[0],0,'453c30'),(r.elements[1],.38,hexcol),(r.elements.new(.55),.55,'686048'),(r.elements.new(.64),.64,'85634b')]:
   el.position=k;el.color=(*[(int(col[i:i+2],16)/255)**2.2 for i in (0,2,4)],1)
  m.node_tree.links.new(n.outputs['Fac'],ramp.inputs[0]);m.node_tree.links.new(ramp.outputs[0],p.inputs['Base Color'])
 return m
cloth=mat('Faded field cloth','786348',True);steel=mat('Chipped olive paint','645e43',True);skin=mat('Dusty rose','bd8171');ear=mat('Folded ear interior','8d5149');rub=mat('Rubber and shadow','302a25');web=mat('Old leather','584435');trim=mat('Edge wear','a79778');kit=mat('Canvas','89745a');bone=mat('Clouded eye','d5ceab');metal=mat('Parkerized metal','484647');pink=mat('Snout','cb877a')
def finish(obj,name,m):
 obj.name=name;obj.data.materials.append(m);return obj
def oval(name,c,r,m,rot=(0,0,0)):
 b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=c);o=b.context.object;o.scale=r;o.rotation_euler=rot
 for f in o.data.polygons:f.use_smooth=True
 return finish(o,name,m)
def block(name,c,r,m,bevel=.035):
 b.ops.mesh.primitive_cube_add(size=1,location=c);o=b.context.object;o.dimensions=r;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
 mod=o.modifiers.new('Worn corners','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('Face normals','WEIGHTED_NORMAL');return finish(o,name,m)
def rod(name,a,z,w,m,flat=None):
 a,z=Vector(a),Vector(z);o=block(name,(a+z)/2,(w,flat or w,(z-a).length+w*.18),m,w*.22);o.rotation_euler=(z-a).to_track_quat('Z','Y').to_euler();return o
def shell(name,rings,m):
 n=len(rings[0]);verts=sum(rings,[]);faces=[tuple(reversed(range(n)))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]+[tuple(range(len(verts)-n,len(verts)))]
 mesh=b.data.meshes.new(name);mesh.from_pydata(verts,[],faces);o=b.data.objects.new(name,mesh);sc.collection.objects.link(o);return finish(o,name,m)
# Bent legs, wrapped gaiters, staggered heavy boots
for s in (-1,1):
 x=s*.175;y=-.13 if s==1 else .13
 oval('Bunched trouser thigh',(x,y+.035,.53),(.15,.16,.245),cloth,(-.23,0,s*.10))
 oval('Bent knee',(x,y-.058,.37),(.14,.14,.12),kit)
 oval('Gaiter',(x,y,.24),(.113,.12,.17),web)
 for j in range(3):oval('Canvas wrap',(x,y,.16+.064*j),(.119,.125,.043),kit,(.04,s*.09,0))
 block('Heel and tread',(x,y-.06,.074),(.25,.36,.115),rub)
 oval('Scuffed boot',(x,y-.068,.13),(.126,.184,.099),web)
 for j in range(3):rod('Lacing',(x-.07,y-.14+j*.034,.188+j*.008),(x+.067,y-.12+j*.034,.188+j*.008),.014,trim)
oval('Stooped tunic',(0,.04,.89),(.36,.245,.37),cloth,(-.19,0,-.045))
block('Backpack',(0,.25,1.02),(.54,.26,.45),kit,.075)
block('Pack storm flap',(0,.398,1.115),(.51,.058,.176),cloth);block('Pack front pocket',(0,.41,.956),(.36,.086,.14),kit)
for s in (-1,1):
 rod('Pack closure',(s*.15,.443,1.17),(s*.15,.443,.925),.037,web);block('Brass buckle',(s*.15,.466,1.02),(.052,.02,.036),trim)
 rod('Pack straps',(s*.23,-.145,1.18),(s*.157,-.21,.81),.071,web,.04)
 for j in range(2):
  x=s*(.10+j*.123);block('Ammunition pouch',(x,-.205,.82),(.114,.112,.162),kit,.025);block('Pouch flap',(x,-.262,.866),(.12,.03,.067),web,.014)
oval('Head',(0,-.10,1.44),(.322,.27,.25),skin)
oval('Jaw',(0,-.21,1.32),(.264,.21,.128),ear)
for s in (-1,1):
 oval('Cheek',(s*.206,-.25,1.39),(.112,.138,.101),skin)
 oval('Eye socket',(s*.163,-.372,1.55),(.10,.047,.049),rub,(0,-s*.20,0))
 oval('Pale eye slit',(s*.166,-.412,1.564),(.067,.029,.026),bone,(0,-s*.24,0))
 rod('Heavy brow',(s*.074,-.402,1.572),(s*.251,-.341,1.62),.054,web)
 # tapered drooping ears with a folded rim and raised central ridge
 rings=[]
 for z,x,y,w,d in [(1.31,.445,-.165,.019,.021),(1.36,.428,-.15,.049,.043),(1.47,.405,-.13,.072,.062),(1.59,.355,-.095,.079,.077),(1.66,.301,-.065,.047,.04)]:
  rings.append([(s*x+w*cos(i*pi/6),y+d*sin(i*pi/6),z) for i in range(12)])
 shell('Drooping tapered ear',rings,skin);oval('Ear fold',(s*.405,-.188,1.466),(.041,.022,.111),ear,(.10,s*.27,0))
oval('Muzzle bridge',(0,-.337,1.415),(.192,.133,.123),skin)
oval('Flattened snout',(0,-.435,1.44),(.157,.077,.086),pink,(-.48,0,0))
for s in (-1,1):oval('Recessed nostril',(s*.059,-.492,1.486),(.033,.016,.024),web)
# Broken asymmetric helmet profile with a rolled edge, band and chipped patches
N=52
def rim(t):return 1.516+.087*max(0,-sin(t))+.018*cos(3*t)+.014*sin(7*t)
def hr(t,r,h):return (.386*r*cos(t),-.004+.27*r*sin(t),rim(t)+h)
rings=[ [hr(i*2*pi/N,r,h) for i in range(N)] for r,h in [(1.00,0),(1.035,.023),(.986,.056),(.91,.17),(.73,.26),(.45,.32),(.12,.35)]]
shell('Battered helmet shell',rings,steel)
for i in range(N):
 t=i*2*pi/N;z=(i+1)*2*pi/N
 rod('Rolled helmet edge',hr(t,1.014,.012),hr(z,1.014,.012),.019,web)
for t,h in [(-2.2,.12),(-2.16,.145),(-1.01,.066),(-.98,.09),(.3,.15),(2,.08),(-2.75,.09)]:
 r=1.0-h*.6;rod('Scraped paint',hr(t,r,h),hr(t+.12,r-.025,h+.031),.018,trim)
# Diagonal weapon at low ready, both hands attached to distinct grip points
A=Vector((-.225,-.34,1.145));D=Vector((.44,-.64,-.49)).normalized()
def g(t):return A+D*t
rod('Stock',g(-.07),g(.19),.089,web);rod('Receiver',g(.17),g(.38),.107,metal);rod('Fore-end',g(.36),g(.56),.077,web);rod('Barrel',g(.54),g(.77),.044,metal);rod('Muzzle',g(.725),g(.78),.063,rub)
rod('Magazine',g(.32),g(.34)+Vector((.018,.032,-.122)),.072,rub)
for s,t in [(-1,.22),(1,.49)]:
 shoulder=(s*.272,-.06,1.084);elbow=(s*.335,-.238,.916 if s<0 else .84);hand=g(t)+Vector((s*.040,-.04,-.014))
 oval('Shoulder sleeve',shoulder,(.145,.144,.151),cloth)
 rod('Crushed sleeve',shoulder,elbow,.197,cloth)
 rod('Rolled sleeve',elbow,hand,.129,cloth);rod('Wrist cuff',hand+(Vector(elbow)-hand)*.18,hand,.105,web)
 oval('Fingerless glove',hand,(.061,.074,.058),web)
 for j in range(3):oval('Knuckle',hand+Vector((-.023+j*.021,-.039,.028)),(.016,.03,.02),skin)
# Studio rendering and saved asset
camdata=b.data.cameras.new('Ortho');cam=b.data.objects.new('Camera',camdata);sc.collection.objects.link(cam);sc.camera=cam;camdata.type='ORTHO'
def camera(yaw,elev,scale):
 a,e=map(math.radians,(yaw,elev));target=Vector((0,-.08,.96));cam.location=target+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*5;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camdata.ortho_scale=scale
for loc,power,size in [((-3,-4,5),320,3),((2,-3,2),44,2),((2,2,4),330,2)]:
 d=b.data.lights.new('Softbox','AREA');d.energy=power;d.size=size;o=b.data.objects.new('Softbox',d);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Studio');sc.world.color=(.10,.10,.10)
sc.render.engine='CYCLES';sc.cycles.samples=18;sc.cycles.use_denoising=False;sc.render.film_transparent=True
sc.render.resolution_percentage=100;sc.render.resolution_x=sc.render.resolution_y=480
camera(27,18,2.15);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'recruit-v2.blend'))
for name,angle,elev in [('studio',28,18),('front',0,60),('diagonal',48,60),('back',145,22)]:
 camera(angle,elev,2.15);sc.render.filepath=str(out/(name+'.png'));b.ops.render.render(write_still=True)
