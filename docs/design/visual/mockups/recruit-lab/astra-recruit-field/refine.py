"""In-place sculpt on a copy of the selected Astra asset. Blender background script."""
import bpy, math, random
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
out=Path(__file__).resolve().parent
b=bpy
sc=b.context.scene
random.seed(725)
b.context.preferences.filepaths.save_version=0
def mat(name,h):
 def cv(x):
  v=int(x,16)/255
  return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
 rgb=tuple(cv(h[i:i+2]) for i in [0,2,4])
 m=b.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.92
 return m
def surf(name,v,f,materials,idx=None,smooth=True):
 me=b.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=b.data.objects.new(name,me);sc.collection.objects.link(o)
 for m in materials:me.materials.append(m)
 for i,p in enumerate(me.polygons):
  p.use_smooth=smooth
  if idx:p.material_index=idx[i]
 return o
def oval(n,p,r,m,rot=(0,0,0)):
 b.ops.mesh.primitive_uv_sphere_add(segments=26,ring_count=14,location=p);o=b.context.object;o.name=n;o.scale=r;o.rotation_euler=rot;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def box(n,p,dim,m,width=.25):
 b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.name=n;o.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);mod=o.modifiers.new('Radiused corners','BEVEL');mod.width=width;mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def span(n,a,z,w,h,m):
 a,z=Vector(a),Vector(z);o=box(n,(a+z)/2,(w,h,(z-a).length),m,min(h,w)*.22);o.rotation_euler=(z-a).to_track_quat('Z','Y').to_euler();return o
def cord(n,points,r,m,radii=None):
 cu=b.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=4;cu.bevel_depth=r;cu.bevel_resolution=2;cu.use_fill_caps=True
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for i,(p,v) in enumerate(zip(sp.bezier_points,points)):
  p.co=v;p.handle_left_type=p.handle_right_type='AUTO';p.radius=radii[i] if radii else 1
 o=b.data.objects.new(n,cu);sc.collection.objects.link(o);cu.materials.append(m);return o
def relief(n,cross,m):
 # horizontal elliptical sections for a single continuous facial or fabric mass
 v=[];N=40
 for x,y,z,w,d in cross:
  for i in range(N):
   a=2*pi*i/N;v.append((x+w*cos(a),y+d*sin(a),z))
 f=[tuple(reversed(range(N)))]+[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(cross)-1) for i in range(N)]+[tuple(range(len(v)-N,len(v)))]
 o=surf(n,v,f,[m]);mod=o.modifiers.new('Form smoothing','SUBSURF');mod.levels=1;return o
M=b.data.materials
skin=mat('Weathered ivory hide','a78268'); light=mat('High planes of muzzle','ba9070');rust=mat('Ear margin','ad6958');inner=mat('Creased ear interior','804b41');darkskin=mat('Fold under jaw','714e43');bristle=mat('Coarse flax stubble','977e64');pink=mat('Dusty rose nose','c57f71');rosedark=mat('Nostril shadow','673e3b');socket=mat('Deep orbital crease','44392c');milky=mat('Pupil-free dull ivory','c9c4aa');canvas=mat('Dry ochre canvas','8a7658');strap=mat('Matte loden webbing','61513a');seam=mat('Exposed seam','a59170');leather=mat('Faded glove leather','59493c');oxide=mat('Dull metal corner','867c68')
# Preserve the actual painted shell and projecting UV from the winning model.
for o in list(sc.objects):
 if any(o.name.startswith(n) for n in ('Boar head','Heavy folded ear','Dark inner ear','Cheek','Eye white','Eye pupil','Protruding muzzle','Nostril','Hoof glove','Rifle','Magazine','Barrel','Bent sleeve','Crossbelt','Ammunition pouch')):
  b.data.objects.remove(o,do_unlink=True)
# Give more room to the face, neck and torso without changing the dome's silhouette.
for o in sc.objects:
 if o.name.startswith(('M1 •','Patina fleck')):o.location.z+=4;o.location.y+=1.2
 if o.name.startswith(('Tunic','Collar','Sleeve')):o.location.z+=1.5
 if o.name.startswith('Trouser knee'):o.scale.z*=1.08
relief('Pig head • long sloping skull',[(0,-1,45,4.4,4.2),(0,-2.5,47,7.5,6.3),(0,-3.3,51,9.3,7.4),(.1,-2,56,11.3,8.7),(0,-.8,61,11.6,8.8),(.2,.3,65,10.6,8.1),(0,1.3,68.5,7.1,5.3)],skin)
relief('Descending nasal bridge',[(0,-10.7,51.3,4,3.8),(0,-11,53.8,5.1,4.1),(0,-9,57,4.35,4.8),(0,-7.2,60.9,3.75,3.4),(0,-5.7,63.4,3.5,2.4)],light)
for s in (-1,1):
 oval('High cheekbone',(s*7.75,-7.0,54.1),(3.8,3.15,4.55),skin,(.15,s*.38,0))
 # Eyes sit on angled planes under a projecting brow. No pupil geometry or painted dot.
 def q(x,y,z):return (s*x,y+.30*(x-5),z+(0.28 if s==1 else 0))
 outline=[(2.5,-11.3,59.2),(4.1,-11.45,59.8),(6.1,-11.6,60.8),(8.15,-11.3,61.35),(7.1,-11.4,60.1),(5.5,-11.5,59.5),(3.8,-11.45,59.18)]
 verts=[q(5.15,-12.1,60.0)]+[q(*p) for p in outline]
 surf('Clouded narrow eye',verts,[(0,i+1,(i+1)%len(outline)+1) for i in range(len(outline))],[milky])
 cord('Pinched upper lid',[q(*t) for t in [(2.3,-11.55,59.35),(3.9,-11.58,59.85),(6,-11.75,60.95),(8.4,-11.3,61.4)]],.37,socket,[.28,.9,1,.25])
 cord('Bony brow',[q(*t) for t in [(1.9,-10.75,60.15),(4.1,-11,60.96),(6.5,-10.95,62.05),(8.8,-9.9,62.26)]],.94,skin,[.31,1,1,.19])
 cord('Lower lid',[q(*t) for t in [(2.55,-11.3,59.12),(4.7,-11.45,59.24),(6.5,-11.42,59.81),(8.15,-11.35,61.22)]],.30,darkskin,[.18,.75,1,.12])
 for h in range(2):
  cord('Wrinkled cheek',[q(5.6,-10.3,57.8-h*.66),q(7.5,-10.05,58.4-h*.68),q(9.15,-8.7,59.3-h*.71)],.19,darkskin,[.13,.85,.12])
# Slanted pig nose with inset, oval nostrils, lips, whisker roots.
oval('Nasal disc',(0,-14.5,53.0),(5.35,2.65,3.05),pink,(-.29,.055,-.04))
for s in (-1,1):
 oval('Nostril opening',(s*2.15,-16.88,53.88),(.85,.31,.53),rosedark,(-.55,s*.23,0))
 cord('Jowl fold',[(s*2,-15,50.9),(s*4.15,-13.7,50.1),(s*6.7,-10.1,50.0),(s*8.15,-8.2,51.4)],.33,darkskin,[.35,1,.63,.1])
 for j in range(9):
  x=5.0+random.random()*3;y=-10.2+.65*(x-5)+random.uniform(-.35,.35);z=51.2+random.random()*1.7
  cord('Short cheek bristle',[(s*x,y,z),(s*(x+.48),y-.28,z+.47)],.073,bristle,[.8,.12])
# Curved pinnae: closed lenticular section with concave front, thick tragus,
# notched asymmetric hem and a longitudinal cartilage branch.
for s in (-1,1):
 coords=[(10,65),(11.3,67.1),(13.5,66),(16,63.3),(17.2,60.0),(18.1,56.6),(18.4,53.8),(17.5,53.15),(17.25,54.35),(16.65,52.4),(15.5,51.55),(14.1,51.9),(13.55,53.45),(12.8,53.05),(12.55,55.25),(11.8,56.95),(11.05,59.6),(10.1,61.5)]
 if s<0:coords=[(x-.65*max(0,(61-z)/8),z-.95*max(0,(61-z)/8)) for x,z in coords];coords[7]=(17.0,52.8);coords[8]=(16.15,54.8)
 def ep(x,z,d):return(s*x,-1.7-(65-z)*.365+(.17 if s>0 else -.10)*(x-13)+d,z)
 v=[];N=len(coords)
 for k,d in [(1,0),(.78,-1.3),(.48,-.48),(.14,-.27)]:
  for x,z in coords:v.append(ep(13.45+(x-13.45)*k,59.2+(z-59.2)*k,d))
 for x,z in coords:v.append(ep(13.45+(x-13.45)*.7,59.2+(z-59.2)*.7,1.95))
 f=[];ids=[]
 for j in range(3):
  for i in range(N):f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i));ids.append(0 if j==0 else 1)
 f.append(tuple(range(3*N,4*N)));ids.append(1)
 for i in range(N):f.append((i,4*N+i,4*N+(i+1)%N,(i+1)%N));ids.append(0)
 f.append(tuple(reversed(range(4*N,5*N))));ids.append(0)
 surf('Folded nicked pinna',v,f,[rust,inner],ids)
 cord('Raised ear cartilage',[ep(10.9,64,-.8),ep(12.45,62,-1.2),ep(13.8,59,-1.07),ep(15.05,55.5,-.88),ep(15.2,53.7,-.5)],.53,rust,[.36,1,.88,.48,.12])
 cord('Fork of ear cartilage',[ep(13.8,59,-1.07),ep(15,59,-.98),ep(16.2,58,-1.0)],.31,rust,[.8,.7,.1])
# Shoulder straps and sewn-through seams sit proud of the tunic.
for s in (-1,1):
 cord('Shoulder suspender',[(s*6,2.1,43.3),(s*6.2,-2.8,42.4),(s*5.7,-5.7,37.4),(s*4.25,-5.6,24)],1.05,strap,[.85,1,.95,.76])
 for j in range(2):
  x=s*(4.4+j*3.55)
  box('Bellows pouch',(x,-5.9+(j*.48),25.7+j*.55),(3.35,2.15,5.7),M['Oiled webbing'],.42)
  box('Frayed canvas flap',(x,-6.8+j*.48,27.7+j*.55),(3.55,.76,1.9),canvas,.33)
  span('Closure tab',(x,-7.16+j*.48,27.55+j*.55),(x,-7.18+j*.48,25.9+j*.55),.63,.32,strap)
 box('Strap slider',(s*5.62,-6.33,36.1),(2.65,.55,1.2),oxide,.22)
 # Seat the gaiter bands on the original boot and knee meshes.
 y=1.9 if s<0 else -1.7
 for j in range(3):
  z=5.8+j*1.52
  cord('Puttee overlap',[(s*5-3,y-.1,z+.8),(s*5-1.6,y-3.45,z+.3),(s*5+1.6,y-3.55,z-.15),(s*5+3.15,y-.15,z-.54)],.40,canvas,[.15,.85,.85,.15])
 for j in range(2):
  z=14.1+j*1.48
  cord('Trouser knee pleat',[(s*5-3.3,y-1.8,z+.72),(s*5-.5,y-4.1,z+.2),(s*5+2.7,y-2.8,z-.60)],.45,strap,[.15,1,.15])
# Fabric colour breakup in broad clusters, independent of fine fabric relief.
nt=M['Olive brown wool'].node_tree;p=nt.nodes.get('Principled BSDF')
n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=3.45;n.inputs['Detail'].default_value=1.6
r=nt.nodes.new('ShaderNodeValToRGB');cr=r.color_ramp;cr.interpolation='CONSTANT'
for e,pos,m in [(cr.elements[0],0,M['Undershirt']),(cr.elements[1],.39,strap),(cr.elements.new(.53),.53,M['Olive brown wool']),(cr.elements.new(.62),.62,canvas)]:
 e.position=pos;e.color=m.diffuse_color
nt.links.new(n.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Base Color'])
# Arms and prop are posed as one silhouette; fingertips wrap around the two contact points.
A=Vector((-8.8,-6.8,43.1));D=Vector((.24,-.965,-.02)).normalized()
def g(t):return A+D*t
span('Stock',g(-2.8),g(4.5),2.65,2.95,M['Walnut stock'])
span('Receiver',g(3.9),g(11.9),2.45,2.75,M['Parkerized steel'])
span('Top edge of receiver',g(4.8)+Vector((0,0,1.12)),g(12.1)+Vector((0,0,1.12)),.92,.47,oxide)
span('Handguard',g(10.5),g(15.8),2.4,2.45,M['Walnut stock'])
span('Barrel',g(15),g(24.4),1.2,1.2,M['Weapon shadow'])
span('Muzzle collar',g(23),g(24.6),1.63,1.67,M['Parkerized steel'])
span('Magazine',g(9.0),g(9)+Vector((.65,1.27,-4.9)),1.9,1.6,M['Weapon shadow'])
for s,t,el in [(-1,6.45,(-12.6,-4.1,31.7)),(1,13.4,(10.6,-5.5,31.9))]:
 hand=g(t)+Vector((s*.88,-.08,-1.05))
 a=Vector(el);cuff=a.lerp(hand,.82)
 rodpts=[a,a.lerp(hand,.44)+Vector((0,0,-.55)),cuff,hand]
 cord('Baggy bent sleeve',rodpts,3.0,M['Olive brown wool'],[1.13,1.1,.77,.62])
 for k in (.45,.71):
  center=a.lerp(hand,k)
  cord('Sleeve gathering',[center+Vector((-1.75,-1.65,-.85)),center+Vector((-.5,-2.3,.25)),center+Vector((1.45,-1.55,1.3))],.37,strap,[.15,1,.15])
 oval('Gloved hand',hand,(1.83,1.85,1.65),leather)
 for i in range(3):
  q=g(t+(i-1)*.84)
  cord('Folded finger',[q+Vector((s*1.75,-.24,-.96)),q+Vector((s*1.38,-.88,.18)),q+Vector((s*.87,-.93,.77))],.39,light,[1,.91,.65])
 cord('Thumb',[hand+Vector((s*.95,.30,.15)),hand+Vector((s*.35,.79,1.45)),g(t-.66)+Vector((s*.47,.35,.92))],.52,skin,[1,.9,.42])
# Blend the planes as one sculpt, including orbital support and nasal disc transition.
for s in (-1,1):
 oval('Orbital foundation',(s*5.8,-8.7,60.9), (4.38,2.52,2.05),skin,(.06,-s*.21,s*.08))
 oval('Mouth pad',(s*3.1,-11.72,51.25),(3.8,3.8,2.77),skin,(.12,-s*.15,0))
for o in sc.objects:
 o.select_set(False)
sculpt=[o for o in sc.objects if o.name.startswith(('Pig head','Descending nasal','High cheekbone','Bony brow','Orbital foundation','Mouth pad'))]
for o in sculpt:
 b.context.view_layer.objects.active=o;o.select_set(True)
 if o.type=='CURVE' or o.modifiers:b.ops.object.convert(target='MESH')
 o.select_set(False)
for o in sculpt:o.select_set(True)
b.context.view_layer.objects.active=sculpt[0];b.ops.object.join();head=b.context.object;head.name='Face • joined sculpt'
b.ops.object.transform_apply(location=True,rotation=True,scale=True)
mod=head.modifiers.new('Continuous cheek, nose and brow','REMESH');mod.mode='VOXEL';mod.voxel_size=.23;mod.use_smooth_shade=True
b.ops.object.modifier_apply(modifier=mod.name);sm=head.modifiers.new('Soften tissue transition','SMOOTH');sm.factor=.68;sm.iterations=5
head.data.materials.clear();head.data.materials.append(skin)
# Break the smooth oval of the nasal disc and shape short recessed nostril marks.
disc=b.data.objects.get('Nasal disc')
for v in disc.data.vertices:
 x,y,z=v.co
 v.co.z=z*(.91+.14*abs(x));v.co.x=x*(.94+.10*z);v.co.y=y-.10*(1-x*x)*max(0,z)
for o in sc.objects:
 if o.name.startswith('Nostril opening'):
  o.scale.x*=.88;o.scale.z*=1.33;o.rotation_euler.y+=(.37 if o.location.x<0 else -.37)
cord('Lower lip shadow',[(-4.3,-13.95,50.1),(-1.65,-14.5,49.8),(1.2,-14.2,49.66),(4.1,-13.8,50.15)],.26,darkskin,[.1,1,.78,.08])
# A few short bristles physically follow the cheek surface.
for s in (-1,1):
 for j in range(29):
  x=random.uniform(4.5,9.2);z=random.uniform(50.6,58.4)
  ok,pt,no,_=head.ray_cast(Vector((s*x,-35,z)),Vector((0,1,0)))
  if ok:
   vec=Vector((s*.48,-.18,.85))*random.uniform(.32,.68)
   cord('Bristle along cheek', [pt,pt+vec],.064,bristle,[.8,.05])
# Pinched fabric elbow folds with highlights which survive downsampling.
for s in (-1,1):
 x=10.6 if s==1 else -12.6
 for j in range(3):
  cord('Rolled cuff stitch',[(x-1.6,-7.2,32+j*.58),(x-.25,-8.05,31.8+j*.60),(x+1.55,-7.1,32.15+j*.62)],.22,canvas,[.12,1,.12])

# Dark patina in lower layers, soft edge catches on existing paint chips.
for m,scale,dist in [(skin,24,.10),(rust,16,.12),(inner,18,.1),(pink,28,.065),(canvas,35,.11),(leather,28,.12)]:
 nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2.2
 p=nt.nodes.get('Principled BSDF');r=nt.nodes.new('ShaderNodeValToRGB')
 for e,val in zip(r.color_ramp.elements,[.70,1.16]):e.color=(*[min(1,v*val) for v in m.diffuse_color[:3]],1)
 nt.links.new(noise.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Base Color'])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=dist;bump.inputs['Strength'].default_value=.18;nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],p.inputs['Normal'])
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.50
cam=sc.camera
def view(deg,elev,scale,center=None):
 a,e=map(math.radians,(deg,elev));v=Vector((cos(e)*sin(a),-cos(e)*cos(a),sin(e)));up=Vector((-sin(e)*sin(a),sin(e)*cos(a),cos(e)))
 target=up*(25 if center is None else 0) if center is None else Vector(center)
 cam.location=target+v*220;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
style=b.context.view_layer.freestyle_settings.linesets[0].linestyle
sc.cycles.samples=48
def render(file,size,stroke):
 sc.render.resolution_x=sc.render.resolution_y=size;sc.render.resolution_percentage=100;style.thickness=stroke;sc.render.filepath=str(out/(file+'.png'));b.ops.render.render(write_still=True)
view(20,25,98,(0,-2.4,43))
for screen in b.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.region_3d.view_rotation=cam.rotation_euler.to_quaternion();space.region_3d.view_distance=127;space.region_3d.view_location=(0,0,43);space.region_3d.view_perspective='ORTHO';space.shading.color_type='MATERIAL';space.overlay.show_overlays=False;space.clip_end=1600
b.ops.object.select_all(action='DESELECT')
sc.render.resolution_x=sc.render.resolution_y=640;style.thickness=1.45
b.ops.wm.save_as_mainfile(filepath=str(out/'astra-field.blend'),compress=True)
for name,yaw in [('front',0),('mid',22.5),('diagonal',45)]:
 view(yaw,60,80);render(name+"-source",320,1.9)
view(20,25,98,(0,-2.4,43));render('studio',640,1.45)
view(-22,18,57,(0,-3.5,62));render('portrait',576,1.18)
