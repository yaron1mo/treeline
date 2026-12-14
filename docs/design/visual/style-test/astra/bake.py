"""Orthographic sprite and contact sheet renderer for the registered mesh."""
from carve import *
from shell import samples
from functools import lru_cache
def meshes(folder='M2'):
    scene=trimesh.load_scene(folder+'/recruit.glb',process=False)
    return {name:scene.geometry[name] for name in spec}
@lru_cache(None)
def meshcloud(rate=0,folder='M2'):
    out={}
    for name,m in meshes(folder).items():
        if rate:
            xyz,n,ids=samples(m.vertices,m.faces,np.arange(len(m.faces)),rate)
            n=m.face_normals[ids]
        else:
            xyz=np.vstack([m.vertices,m.triangles_center])
            n=np.vstack([m.vertex_normals,m.face_normals])
        out[name]=(xyz,n,None)
    return out
def render(cloud,angle=0,scale=1,hide=(),rig=None,clay=False,first=False):
    mat=lens(angle)
    pts=[]; ids=[]; norms=[]; org=[];rgb=[]
    for j,(name,(xyz,n,c)) in enumerate(cloud.items(),1):
        if name in hide: continue
        org.append(xyz-adjust.get(name,[0,0,0]))
        if rig:
            rot,pos=rig[name]
            xyz=xyz@rot.T+pos
            n=n@rot.T
        pts.append(xyz)
        norms.append(n)
        ids.append(np.full(len(xyz),j))
        if c is not None:rgb.append(c)
    p=np.concatenate(pts)@mat.T*.93
    size=80*scale
    v,u,k=zbuf(p*scale,(size,size),(40*scale,71*scale))
    face=np.concatenate(norms)[k]@mat.T
    dot=face@np.array([-.57,-.62,.54])
    source=np.concatenate(org)[k]
    idx=np.concatenate(ids)[k]
    col=np.zeros((len(k),3))
    if rgb: col=np.concatenate(rgb)[k].astype(float)
    else:
        for i,name in enumerate(cloud,1):
            m=idx==i
            if m.any():
                col[m]=texture(name,source[m],face[m],angle)
                if rig and name=='coat':
                    x,y,z=source[m].T
                    suit=col[m]
                    suit[(z>15)&(z<18)]=[63,44,31]
                    suit[(z>16)&(z<18)&(abs(x)<2)]=[219,182,117]
                    suit[(z>20)&(z<25)&(abs(x)<1.1)]=[87,67,48]
                    col[m]=suit
                if rig and name in ('boot','farBoot'):
                    x,y,z=source[m].T
                    leg=col[m]
                    leg[z<7]=[69,47,37]
                    leg[z<4.2]=[31,24,26]
                    leg[(z<6)&(z>5)]=[102,76,51]
                    col[m]=leg
                if rig and name in ('head','muzzle'):
                    # The drawings do not show the underside. Carry jaw skin
                    # around it, then use a face-on projection below the brim.
                    x,y,z=source[m].T
                    ix=np.rint(x+40).astype(int).clip(28,51)
                    iy=np.rint(49-(z-40)*.83).astype(int).clip(25,51)
                    base=photos[0][1]['head'][iy,ix].astype(float)
                    base[(z<37)|(y<7)|(abs(x)>8)]=[147,104,75]
                    base[(z<38)&(z>35)&(y>9)&(abs(x)<6)]=[61,37,29]
                    base[(z<36)&(z>34)&(y>9)&(abs(x)<4)]=[100,70,51]
                    if name=='muzzle':
                        ix=np.rint(x*.79+40).astype(int).clip(36,44)
                        iy=np.rint(49-(z-41)*.8).astype(int).clip(47,51)
                        base=photos[0][1]['head'][iy,ix].astype(float)
                    col[m]=base
                if name in ['head','muzzle','helmet'] and rig is None:
                    # Align painted features to a single screen sample. Suppress subpixel
                    # colour changes where the two reconstructed surfaces meet.
                    j=int(angle>=23)
                    px=np.rint((u[m]/scale-40)/.93+40).astype(int).clip(0,79)
                    py=np.rint((v[m]/scale-71)/.93+72-(1 if j else 0)).astype(int).clip(0,79)
                    if name=='helmet':col[m]=maps[name][j][py,px]
                    else:
                        px=np.clip(px+2*int(j),0,79)
                        py=np.clip(py+int(j),0,79)
                        col[m]=photos[j][1]['head'][py,px]
                        outside=~photos[j][0]['head'][py,px]&~photos[j][0]['muzzle'][py,px]
                        if not first:col[np.flatnonzero(m)[outside]]=maps['head'][j][py[outside],px[outside]]
                        holes=col[m].sum(1)==0
                        col[np.flatnonzero(m)[holes]]=P[4][:3]
    if clay:
        col=(.72+.35*dot[:,None])*[184,165,129]
    else:
        weapon=idx==list(spec).index('weapon')+1
        col[weapon]=col[weapon]*[.90,1.0,1.05]+16
        # Projected colour supplies the brush marks. Re-light in screen space.
        col=col*(.99+(.35 if rig else .17)*dot[:,None])+np.maximum(dot[:,None]-.68,0)*29
    a=np.zeros((size,size,4),np.uint8)
    a[v,u,:3]=np.clip(col,0,255)
    a[v,u,3]=255
    part=np.zeros((size,size),int)
    part[v,u]=idx
    if scale>1:
        holes=ndi.binary_closing(part>0)&(part==0)
        near=ndi.distance_transform_edt(part==0,return_distances=False,return_indices=True)
        a[holes]=a[tuple(near[:,holes])]
        return Image.fromarray(a)
    for i,name in enumerate(cloud,1):
        if name in ('helmet','sleeveR','sleeveL','handL','handR','ear','farEar','pack','boot'):
            near=part==i
            seam=near&~ndi.binary_erosion(near)
            a[seam,:3]=(a[seam,:3]*.58).astype(int)
    return ink(quant(Image.fromarray(a),range(37)),True)
def ready(path,cloud):
    for i,v in enumerate(views):
        dressed=render(cloud,i*45)
        unhat=render(cloud,i*45,hide=['helmet'])
        body=render(cloud,i*45,hide=['helmet','weapon'])
        dy=75-dressed.getbbox()[3]
        def delta(front,back):
            return cut(front,(np.array(front)!=np.array(back)).any(2))
        layers={'body':body,'weapon':delta(unhat,body),'helmet':delta(dressed,unhat)}
        for name in layers:layers[name]=move(layers[name],0,dy)
        assert np.array_equal(combine(*layers.values()),move(dressed,0,dy))
        export(path,v,layers)
    plate(path)
def screenshot(path,cloud,scale=3):
    out=Image.new('RGB',(960,440),'#232522')
    for j,angle in enumerate([0,24,45,45]):
        im=render(cloud,angle,scale=scale,hide=['helmet','weapon'] if j==3 else [],clay=j==1)
        p=im.crop((12*scale,13*scale,68*scale,79*scale)).resize((224,264),0)
        out.paste(p,(j*236+14,60),p)
        label(out,(126+236*j,353),['SOUTH','SURFACE   24°','SOUTH WEST','UNCOVERED'][j],16)
    label(out,(28,32),'ORTHOGRAPHIC    /    40° ELEVATION',16,'#d7c995','lm')
    label(out,(28,406),'RIG    /    14 PIECES      +      TOP LEFT LIGHT',15,'#bbb69a','lm')
    out.save(path/'model.png')
def other_texture():
    photos[:]=inputs('M4/B')
    for name in spec:
        maps[name]=[nearest_paint(name,i) for i in range(2)]
        for a in maps[name]:
            if name in ('coat','pack','farBoot','boot','sleeveR','sleeveL'):
                a[:]=np.clip(a*[.91,.96,.8],0,255)
            if name in ('ear','farEar'):
                a[:]=np.clip(a*[1.06,1.19,1.08],0,255)
            if name=='helmet':
                a[:]=np.clip(a*[.89,.94,1.06],0,255)
if __name__=='__main__':
    ready(Path('M2'),meshcloud())
    screenshot(Path('M2'),meshcloud(2))
    other_texture()
    ready(Path('M2/B'),meshcloud())
