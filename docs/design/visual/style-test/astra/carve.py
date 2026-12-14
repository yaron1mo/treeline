"""Two-view orthographic visual hull. X right, Y forward, Z up. Units are pixels.
Only the photographed contours determine the sections. The two drawings are
not calibrated photographs, so each piece has a small depth and seam allowance.
"""
from studio import *
from shell import turn,project,zbuf
from skimage.measure import marching_cubes
import trimesh
import json
def lens(angle):return turn(x=50)@turn(z=angle)
# Name, front/oblique painted region, depth centre and maximum half-thickness,
# overlap tolerance in px, pivot in world space, parent. Masks trace actual layers.
spec={
'head':('28,23 51,24 52,35 48,39 50,45 48,49 44,53 39,54 33,52 31,48 29,44 30,37 28,34',
        '27,24 55,22 55,40 49,40 49,46 46,51 41,54 33,53 29,50 28,45 26,43 26,33',
        31,11.9,.55,(0,0,31),'coat'),
'farEar':('21,34 29,34 31,36 28,40 27,45 23,48 21,47',
          '21,32 28,32 26,40 25,45 21,46',
          29,2.4,.85,(-10,1,44),'head'),
'ear':('48,35 58,35 58,48 55,48 51,44 50,39 48,38',
       '47,40 52,39 56,42 56,52 50,52 48,48',
       26,3.8,.65,(10,1,44),'head'),
'muzzle':('35,48 37,47 43,47 45,48 44,51 42,52 36,51',
          '30,47 33,47 37,49 36,52 34,53 30,51',
          37,3.6,.6,(0,10,39),'head'),
'coat':('30,47 36,46 47,47 50,52 49,63 45,66 38,66 30,63 28,56',
        '33,48 46,48 50,52 51,60 48,65 42,66 33,65 31,61 32,55',
        13,8.6,1,(0,-1,15),None),
'pack':('45,59 50,58 52,60 51,64 46,66 44,64',
        '47,59 51,57 54,60 53,65 48,66',
        8,4.1,.65,(8,-2,15),'coat'),
'farBoot':('31,61 38,61 39,66 38,72 33,71 31,67',
           '31,60 38,60 40,65 39,70 32,70 30,66',
           3.2,4.7,.75,(-4,-2,14),'coat'),
'boot':('40,62 46,61 48,67 46,75 40,75',
        '40,62 46,62 48,67 46,75 39,75',
        6,5.1,.65,(4,1,14),'coat'),
'sleeveL':('24,48 29,46 32,47 32,53 30,58 25,58 22,54',
           '29,51 34,50 35,57 30,63 26,63 26,59',
           19,5.4,1.15,(-8,0,27),'coat'),
'sleeveR':('39,57 43,51 47,48 50,48 52,53 49,58 42,62 38,61',
           '40,58 44,53 48,51 51,54 50,59 43,62 40,62',
           18,6.2,1,(8,0,27),'coat'),
'handL':('27,54 29,52 32,53 32,56 30,58 27,57',
         '24,62 27,59 30,60 30,63 26,66 24,65',
         25,3.7,1,(-9,9,26),'sleeveL'),
'handR':('34,60 39,58 41,61 39,64 35,64 33,62',
         '36,59 38,57 41,58 42,62 38,62 36,61',
         23,4.0,.85,(0,12,25),'sleeveR'),
'weapon':(None,None,25,10,.5,(-2,13,26),'coat'),
'helmet':(None,None,35,13.8,.65,(0,0,45),'head')}
def inputs(src='M4'):
    data=[]
    for i,view in enumerate(views):
        p=Path(src)/'layers'/view
        base=rgba(p/'body.png')
        ms={};paint={}
        for name,s in spec.items():
            a=base if s[i] else rgba(p/(name+'.png'))
            m=mask(a)
            if s[i]:
                clip=poly([tuple(map(int,point.split(','))) for point in s[i].split()])
                m=m&clip
            # Reconnect small holes behind the fingers and at the ear roots.
            m=ndi.binary_fill_holes(ndi.binary_closing(m,iterations=1 if name!='weapon' else 2))
            ids,n=ndi.label(m,np.ones((3,3)))
            m=ids==(np.bincount(ids.ravel())[1:].argmax()+1)
            ms[name]=m
            paint[name]=np.array(a)[:,:,:3]
        data.append((ms,paint))
    return data
photos=inputs()
# Registration of occluded parts. These corrections are used in both
# reconstruction and texture projection. The front camera stays fixed.
def offset(name):
    v,u=np.nonzero(photos[0][0][name])
    d=spec[name][2]
    centre=np.array([u.mean()-40,v.mean()-72,d])@lens(0)
    return (centre@lens(45).T)[:2]+[40,72]-np.array(np.nonzero(photos[1][0][name])).mean(1)[::-1]
shifts={n:offset(n) for n in spec}
def signed(m):
    return ndi.distance_transform_edt(m)-ndi.distance_transform_edt(~m)
def prop_coords(u,v):
    return ((41-u)*21+(v-52)*13)/610, ((u-41)*13+(v-52)*21)/24.7
def prop(step):
    # Reconstruct the long profile from the much less foreshortened plate.
    # Place its axis through the two recorded hand positions.
    m=photos[1][0]['weapon']
    u,v,d=np.meshgrid(np.arange(16,46,step),np.arange(49,70,step),
                      np.arange(-3,3.1,step),indexing='ij')
    width=ndi.map_coordinates(signed(m),[v,u],order=1)
    sdf=np.minimum(width+.3,np.clip(width*.62+.65,.7,1.9)-abs(d))
    sdf=ndi.gaussian_filter(sdf,.44/step)
    verts,faces,_,_=marching_cubes(sdf,0)
    U,V,D=(verts*step+[16,49,-3]).T
    # Fit the long axis to the shoulder/hand line. Preserve the drawn
    # cross-section perpendicular to it, including the little sight.
    L,H=prop_coords(U,V)
    p=np.stack([-7+4.4*L+D, 4+21*L+.44*H, 29-3.6*L-.9*H],1)
    out=trimesh.Trimesh(p,faces)
    out.fix_normals()
    return out
def carve(name,step=.5):
    if name=='weapon':return prop(step)
    s=spec[name];depth,radius,pad=s[2:5]
    silhouettes=[photo[0][name] for photo in photos]
    v,u=np.nonzero(silhouettes[0])
    # Work in the front camera's local frame to save space.
    axes=[np.arange(l,r+.1,step) for l,r in [(u.min()-3,u.max()+3),
          (v.min()-3,v.max()+3),(depth-radius-2,depth+radius+2)]]
    U,V,D=np.meshgrid(*axes,indexing='ij')
    q=np.stack((U-40,V-72,D),-1)
    world=q@lens(0)
    diag=world@lens(45).T
    du,dv=shifts[name]
    uv=[(V,U),(diag[...,1]+72-dv,diag[...,0]+40-du)]
    f,g=[ndi.map_coordinates(signed(m),p,order=1,mode='nearest') for m,p in zip(silhouettes,uv)]
    # Allow more depth in the middle of a painted region. Cut the result
    # against both signed distances so it can never become a flat extrusion.
    local=depth
    if name=='sleeveR':local=depth+(V-55)*.76
    if name=='sleeveL':local=depth+(V-52)*.7
    if name=='boot':local=depth-(V-66)*.35
    if name=='head':local=depth-(V-39)*.12
    if name=='helmet':local=depth-(V-35)*.24
    rim=np.clip((f+.5)/(signed(silhouettes[0]).max()+.1),0,1)
    thick=radius*(.29+.71*rim**.52)-np.abs(D-local)
    sdf=np.minimum(np.minimum(f,g)+pad,thick)
    sdf=ndi.gaussian_filter(sdf,.65/step)
    sdf[:,:,[0,-1]]=-1
    if name=='helmet':
        # Leave a two-pixel shell, open on the underside.
        outer=sdf>0
        wall=ndi.distance_transform_edt(outer)*step
        inside=(wall>2.2)|( (world[...,2]<46)&(f>2)&(g>2) )
        sdf=np.minimum(sdf,np.where(inside,-.6,.6))
        sdf=ndi.gaussian_filter(sdf,.34/step)
    verts,faces,_,_=marching_cubes(sdf,0)
    coords=verts*step+np.array([a[0] for a in axes])-[40,72,0]
    m=trimesh.Trimesh(coords@lens(0),faces,process=True)
    m.fix_normals()
    pieces=m.split(only_watertight=False)
    m=max(pieces,key=lambda p:p.area)
    row,col=m.edges.T
    weights=np.bincount(row)
    for k in range(4):
        centre=np.stack([np.bincount(row,axis[col])/weights for axis in m.vertices.T],1)
        m.vertices+=(centre-m.vertices)*(.52 if k%2==0 else -.42)
    return m
def nearest_paint(name,k):
    masks,paint=photos[k]
    valid=masks[name].copy()
    if name=='coat':
        for part in ['handL','handR','sleeveL','sleeveR','pack','head','boot','farBoot']:
            valid&=~masks[part]
    if name=='head':valid&=~masks['muzzle']
    rgb=paint[name]
    if name not in ('head','muzzle','weapon'):
        valid&=rgb[:,:,0]>35
    if name in ('coat','sleeveL','sleeveR','pack','boot','farBoot'):
        valid&=(rgb[:,:,1].astype(float)>.56*rgb[:,:,0]) | (rgb[:,:,0]<92)
    valid&=rgb.sum(2)>0
    return rgb[tuple(ndi.distance_transform_edt(~valid,return_distances=False,return_indices=True))]
maps={n:[nearest_paint(n,i) for i in range(2)] for n in spec}
def texture(name,xyz,normals,view=None):
    projections=[]
    for j in range(2):
        u,v,d=(xyz@lens(45*j).T).T
        du,dv=shifts[name]*j
        ix=np.rint(u+40-du).astype(int).clip(0,79)
        iy=np.rint(v+72-dv).astype(int).clip(0,79)
        if name=='weapon':
            L,H=(np.linalg.inv([[21,.44],[-3.6,-.9]])@(xyz[:,1:]-[4,29]).T)
            ix=np.rint(41-21*L+13/24.7*H).astype(int).clip(0,79)
            iy=np.rint(52+13*L+21/24.7*H).astype(int).clip(0,79)
            return maps[name][1][iy,ix].astype(float)
        projections.append(maps[name][j][iy,ix].astype(float))
    if view is None:
        w=(normals@(lens(45)[2]-lens(0)[2])>0)[:,None]
    else:w=np.clip(view/45,0,1)
    rgb=projections[0]*(1-w)+projections[1]*w
    return rgb
adjust={'handL':[4.4,1,-3.9],'handR':[.4,1.7,-.4],'sleeveL':[2.2,0,-1.7],
        'farBoot':[0,0,-1.8],'boot':[.5,-.4,1.4],'helmet':[0,.4,.1],
        'muzzle':[.9,1,-.9],'pack':[.9,-1,0]}
def save_mesh(folder='M2',first=False):
    scene=trimesh.Scene()
    for name in spec:
        mesh=carve(name)
        mesh.visual.vertex_colors=texture(name,mesh.vertices,mesh.vertex_normals)
        if name=='coat':
            mesh.vertices*=np.array([.89,.81,1])
            mesh.vertices[:,2]+=1.1
        if name=='farBoot':
            mesh.vertices[:,0]-=1.5
            if not first:mesh.vertices[:,2]=2+(mesh.vertices[:,2]-2)*1.51
        if name=='pack':mesh.vertices[:,0]+=1.6 if first else .7
        if name=='boot':mesh.vertices[:,0]+=1.1
        if name=='handR' or name=='handL':
            mesh.vertices[:]=mesh.centroid+(mesh.vertices-mesh.centroid)*.83
        mesh.apply_translation(adjust.get(name,[0,0,0]))
        scene.add_geometry(mesh,node_name=name,geom_name=name)
        print(name,len(mesh.faces),np.round(mesh.bounds,1).tolist(),mesh.is_watertight)
    scene.export(folder+'/recruit.glb')
    Path(folder+'/rig.json').write_text(json.dumps({k:{'parent':v[-1],'pivot':v[-2]} for k,v in spec.items()},indent=2))
if __name__=='__main__':save_mesh()
