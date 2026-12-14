import bpy as b, math, numpy as np
from pathlib import Path
from PIL import Image
from mathutils import Vector
out=Path(__file__).resolve().parent
root=out.parent
sc=b.context.scene
def read(n):return np.array(Image.open(root/n).convert('RGBA'))
src=[read('contest/astra/'+n+'.png') for n in ('front','diagonal')]
ref=[read('recruit-v2/ref%d.png'%i) for i in range(2)]
P=[]
for a in (0,np.pi/4):
 P.extend([(np.cos(a),np.sin(a),0),(.8660254*np.sin(a),-.8660254*np.cos(a),-.5)])
P=np.array(P);offset=np.array([40,63,40,63]); inv=np.linalg.solve(P.T@P+np.eye(3)*.07,P.T)
def profile(im):
 a=im[:,:,3]>127; rows=np.where(a.any(axis=1))[0]
 def side(which):
  vals=np.interp(np.arange(80),rows,[np.where(a[y])[0][which]+.5 for y in rows])
  return np.convolve(np.pad(vals,2,mode='edge'),[.10,.20,.4,.20,.10],'valid')
 return rows[0],rows[-1],side(0),side(-1)
profiles=[(profile(s),profile(r)) for s,r in zip(src,ref)]
def warp(v):
 xy=v@P.T+offset; delta=np.zeros_like(xy)
 for i,(p,q) in enumerate(profiles):
  x,y=xy[:,i*2:i*2+2].T
  ty=q[0]+(y-p[0])*(q[1]-q[0])/(p[1]-p[0])
  l,r=[np.interp(y-.5,np.arange(80),p[j]) for j in (2,3)]
  L,R=[np.interp(ty-.5,np.arange(80),q[j]) for j in (2,3)]
  tx=(L+R)/2+(x-(l+r)/2)*np.clip((R-L)/np.maximum(r-l,2),.75,1.35)
  delta[:,2*i]=np.clip(tx-x,-5,5)
  delta[:,2*i+1]=ty-y
 return v+delta@inv.T
# Retain geometry, materials and UVs, moving vertices in shared world space.
for o in list(sc.objects):
 if o.type!='MESH' or o.hide_render: continue
 if o.name.startswith('Eye pupil'):
  b.data.objects.remove(o,do_unlink=True);continue
 if o.name.startswith('Eye white'):o.scale.z*=.43;o.location.z+=.45
 if o.name.startswith(('Sleeve','Bent sleeve')):o.scale.x*=1.13;o.scale.y*=1.10
 b.context.view_layer.update()
 M=np.array(o.matrix_world);mi=np.linalg.inv(M)
 local=np.array([v.co[:] for v in o.data.vertices]);world=local@M[:3,:3].T+M[:3,3]
 after=warp(world)
 shift=after-world
 if o.name.startswith(('Sole','Field boot','Toe cap','Trouser knee','Puttee','Eye white','Nostril','Protruding muzzle','Cheek','Boar head','Rifle','Barrel','Magazine','Hoof glove')):
  after=world+.38*shift+.62*shift.mean(axis=0)
 if o.name.startswith(('Nostril','Protruding muzzle')):
  after+=np.array([.65,-4.8,-.4])
 if o.name.startswith('Eye white'):after+=np.array([0,-1.15,.0])
 if o.name.startswith(('Barrel','Rifle receiver','Rifle stock','Magazine')):
  after[:,0]+=.09*(after[:,1]+7)

 coords=(after-M[:3,3])@mi[:3,:3].T
 o.data.vertices.foreach_set('co',coords.astype('f').ravel());o.data.update()
# Continuous UV projection with part-specific painted references. Assign only
# corresponding cloth, leather, head and ear regions to avoid painted-on limbs.
groups={'helmet':('M1 •',),'head':('Boar head','Cheek','Protruding muzzle','Eye white','Nostril'),'ear':('Heavy folded ear','Dark inner ear'),'sleeve':('Sleeve','Bent sleeve'),'leg':('Trouser knee','Field boot','Toe cap','Puttee'),'body':('Tunic','Ammunition pouch')}
# Front source colour windows by body part; all image coordinates in sprite pixels.
windows={'head':(32,44,47,54),'ear':(22,34,29,45),'sleeve':(41,52,49,60),'leg':(40,61,46,71),'body':(39,53,48,62),'helmet':(24,20,55,47)}
def texture(o,k):
 # Helmet retains the winning object's existing projected chip positions.
 if k=='helmet' or o.name.startswith(('Protruding muzzle','Nostril','Eye white')):return
 mat=o.data.materials[0].copy();o.data.materials[0]=mat
 nt=mat.node_tree;shader=nt.nodes.get('Principled BSDF')
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=paint;tex.interpolation='Linear';tex.extension='EXTEND'
 uv=o.data.uv_layers.new(name='Surface reference');node=nt.nodes.new('ShaderNodeUVMap');node.uv_map=uv.name;nt.links.new(node.outputs['UV'],tex.inputs['Vector'])
 box=windows[k];M=np.array(o.matrix_world);v=np.array([p.co[:] for p in o.data.vertices])@M[:3,:3].T+M[:3,3];screen=v@P[:2].T+offset[:2]
 if k in ('head','ear'):
  if k=='ear' and v[:,0].mean()>0:screen[:,0]=80-screen[:,0]
  scr=np.clip(screen,box[:2],box[2:])
 else:
  norm=(screen-screen.min(axis=0))/np.maximum(np.ptp(screen,axis=0),.01);scr=box[:2]+norm*(np.array(box[2:])-box[:2])
 uvs=np.column_stack(((scr[:,0]+.5)/80,1-(scr[:,1]+.5)/80))
 uv.data.foreach_set('uv',uvs[[l.vertex_index for l in o.data.loops]].astype('f').ravel())
 fac={'sleeve':.78,'body':.78,'leg':.73,'ear':.66,'head':.55}[k]
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=fac;old=shader.inputs['Base Color']
 if old.is_linked:nt.links.new(old.links[0].from_socket,mix.inputs[1])
 else:mix.inputs[1].default_value=old.default_value
 nt.links.new(tex.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],old)
paint=b.data.images.load(str(root/'recruit-v2/ref0.png'));paint.pack()
for o in sc.objects:
 if o.type=='MESH' and not o.hide_render:
  for k,prefix in groups.items():
   if o.name.startswith(prefix):texture(o,k);break
# Two grouped finger forms on each glove at the actual receiver and fore-end.
for i,(x,y,z) in enumerate([(-7.3,-8.1,34.9),(-4.2,-13,34.0)]):
 for j in range(3):
  b.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=(x+.20*j,y-.52*j,z+.12*j))
  finger=b.context.object;finger.name='Grip • knuckle';finger.scale=(1.03,.54,.56);finger.rotation_euler.y=.27
  finger.data.materials.append(b.data.materials['Sandy bristles'])
  for f in finger.data.polygons:f.use_smooth=True
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.73
cam=sc.camera
def view(angle,elev=60,scale=80,target=None):
 a,e=map(math.radians,(angle,elev));v=Vector((math.cos(e)*math.sin(a),-math.cos(e)*math.cos(a),math.sin(e)));up=Vector((-math.sin(e)*math.sin(a),math.sin(e)*math.cos(a),math.cos(e)))
 center=up*23 if target is None else Vector(target)
 cam.location=center+v*220;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
style=b.context.view_layer.freestyle_settings.linesets[0].linestyle
sc.cycles.samples=10;sc.render.use_freestyle=True;b.context.preferences.filepaths.save_version=0
def render(n,size,w):
 sc.render.resolution_x=sc.render.resolution_y=size;sc.render.resolution_percentage=100;style.thickness=w;sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)
view(25,27,105,(0,-2,40));b.ops.wm.save_as_mainfile(filepath=str(out/'model.blend'),compress=True)
for n,a in [('front',0),('diagonal',45),('mid',22.5)]:view(a);render(n+'-hi',320,2.1)
view(25,27,105,(0,-2,40));render('studio',480,1.3)
