"""A hollow steel shell. Coordinates are in sprite pixels, +Y forward, +Z up."""
from studio import *
from scipy.spatial.transform import Rotation
def turn(x=0,y=0,z=0): return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def camera(yaw=45): return turn(-40)@turn(z=yaw)
def shell():
    # Sections traced from the brim and crown. Last five sections return up the inside.
    rings=[(.1,.1,10),(4,5,9.7),(7.5,8,8.5),(10,10.8,6.6),
           (12,12.7,4.2),(13,14,1.5),(13.5,14.4,-1.7),(14.6,15.2,-2.4),
           (14.7,15.2,-3.6),(14.2,15,-4.1),(12.8,13.8,-3.8),(12,13,-1),
           (11,11.8,2),(8.5,9,5),(5,5,7),(.1,.1,7.6)]
    a=np.linspace(0,np.pi*2,120,endpoint=False)
    c=np.cos(a);s=np.sin(a)
    xyz=[]; faces=[];colors=[]
    for j,(rx,ry,z) in enumerate(rings):
        for k in range(len(a)):
            u,v=c[k],s[k]
            xyz.append([u*rx,v*ry,z+min(1,(10-z)/10)*(-1.7*v-.6*v*v)])
            if not j: continue
            l=(k-1)%len(a)+120*j
            r=k+120*j
            faces.extend([[l-120,r-120,r],[r,l,l-120]])
            colors.extend([j,j])
    return np.array(xyz),np.array(faces),np.array(colors)
def samples(vertices,faces,material,rate=3):
    # Regular barycentric sample grid per triangle size, rendered with a depth test.
    tri=vertices[faces]
    n=np.ceil(np.linalg.norm(tri-np.roll(tri,1,1),axis=2).max(1)*rate).astype(int).clip(1)
    positions=[]; normals=[]; ids=[]
    for count in np.unique(n):
        t=tri[n==count]
        u,v=np.triu_indices(count+1)
        w=np.array([u,v-u,count-v],float).T/count
        positions.append((w@t).reshape(-1,3))
        normal=np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0])
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-8)
        normals.append(normal.repeat(len(w),axis=0))
        ids.append(material[n==count].repeat(len(w),axis=0))
    return np.concatenate(positions),np.concatenate(normals),np.concatenate(ids)
def zbuf(pos,wh,offset):
    w,h=wh
    u,v,d=pos.T
    x=np.rint(u+offset[0]).astype(int);y=np.rint(v+offset[1]).astype(int)
    ok=np.flatnonzero((x>=0)&(y>=0)&(x<w)&(y<h))
    idx=y[ok]*w+x[ok]
    depth=np.full(w*h,-np.inf)
    np.maximum.at(depth,idx,d[ok])
    best=ok[depth[idx]==d[ok]]
    return y[best],x[best],best
def project(pos,mat):
    return (pos[:,None,:]*mat[None,:,:]).sum(-1)
def helmet(rot,scale=1):
    p,n,j=cloud
    pos=project(p,rot)*scale
    size=36*scale
    v,u,k=zbuf(pos,(size,size),(size//2,size//2))
    t=project(n[k],rot)
    l=-.52*t[:,0]-.65*t[:,1]+.55*t[:,2]
    x,y,z=p[k].T
    # Painted scrapes and exposed undercoat, fixed on the metal during a turn.
    scar=(x>6)&(y>0)&(abs(z-.34*x+1.6+np.sin(2*y))<2.8)
    nick=(abs(x-1.6*z-1)<.7)&(y>0)
    colors=np.clip(14+np.floor(2.6*l),12,18).astype(int)
    colors[scar]=np.where(l[scar]>.5,22,20)
    colors[nick]=17
    colors[j[k]==7]=np.where(l[j[k]==7]>.25,17,13)
    colors[j[k]==8]=np.where(l[j[k]==8]>.3,15,12)
    colors[(j[k]>=9)&(j[k]<=10)]=np.where(l[(j[k]>=9)&(j[k]<=10)]>.15,9,2)
    inner=j[k]>10
    colors[inner]=np.where(l[inner]>.15,7,1)
    colors[inner&(j[k]==13)]=3
    colors[inner&(j[k]>=14)]=0
    # Webbing inside the upturned shell and a worn ochre rim.
    band=inner&(np.abs(y+.28*x+1.6)<1.17)&(abs(x)<11.6)
    colors[band]=np.where(l[band]>.2,20,19)
    colors[band&(x<-4)&(x>-6)]=9
    colors[inner&(abs(y+6)<.7)&(abs(x)<3)]=8
    colors[(j[k]==10)&(x<0)&(y>0)]=15
    colors[(j[k]==9)&(x<-3)&(x>-7)]=17
    colors[(j[k]==8)&(x>5)&(x<7)&(y>1)]=23
    colors[(j[k]<7)&(x>2)&(x<4)&(z>5)&(y<0)]=16
    a=np.zeros((size,size,4),np.uint8)
    a[v,u]=np.array(P)[colors]
    return ink(Image.fromarray(a),True)
cloud=samples(*shell(),rate=2)
if __name__=='__main__':
    out=field(36*6,36,detail=False)
    for i in range(6): put(out,helmet(camera()@turn(x=60*i)),36*i,0)
    out.resize((1080,180),0).save('../shell-check.png')
