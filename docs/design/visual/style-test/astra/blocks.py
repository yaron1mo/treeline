"""Convert the registered sculpt to editable solid voxels. One colour per cell."""
from bake import *
from collapse import fall,build
from scipy.spatial import cKDTree
import struct
pitch=1.07
def index(col):
    return cKDTree(palette[:37].astype(float)).query(col)[1].astype(np.uint8)
def paint(name,xyz,n,alt=False):
    local=xyz-adjust.get(name,[0,0,0])
    c=texture(name,local,n)
    x,y,z=local.T
    if name=='head':
        # Carry the brow around the curved surface where the two projections disagree.
        c[:]=[155,105,73]
        c[(z>48)]=[182,136,97]
        c[(z<37)]=[109,74,55]
        c[(y>6)&(z>39)&(z<46)]=[39,33,39]
        c[(y>7)&(z>43.6)&(z<45.2)&(abs(x)>3.5)&(abs(x)<7.8)]=[255,250,227]
        c[(y>9)&(z<41.8)&(z>38.4)&(abs(x)>4)&(abs(x)<6.4)]=[231,206,149]
    if name=='muzzle':
        c[:]=[208,110,86]
        c[(z>41)&(y>13)]=[245,148,114]
        c[(z>42.5)&(z<44.1)&(abs(x)>1)&(abs(x)<3.3)&(y>12)]=[65,35,33]
    if name=='helmet':
        c[:]=[88,90,62]
        c[(n[:,2]>.5)]=[108,109,71]
        c[(z<54)&(y>6)]=[65,66,44]
        c[(z<54)&(y>5)&(x>3)&(x<8)&(z>51)]=[166,137,99]
        c[(x<-4)&(x>-9)&(z>58)&(z<66)&(y>3)]=[168,162,112]
        c[(x<-5)&(z>60)&(z<65)&(y>5)&(x>-7)]=[230,210,165]
        c[(x>5)&(z<58)&(z>51)&(y>3)&(z+x>61)]=[129,89,58]
        c[(z<49)]=[59,60,44]
        c[(z>58)&(y>7)&(abs(x+.67*(z-60)-1)<.7)&(z<62)]=[216,182,135]
    if name in ('ear','farEar'):
        c[:]=[174,80,61]
        c[(z>42)&(y>1)]=[220,119,95]
        c[(z<39)]=[116,52,49]
    if name=='coat':
        c[:]=[133,97,65]
        c[(z<19)&(z>16)]=[54,44,37]
        c[(z<19)&(z>16)&(abs(x)<2)]=[219,182,117]
        c[(abs(x)<1.2)&(z>19)]=[79,56,40]
    if name in ('boot','farBoot'):
        c[(z<7)]=[63,46,36]
        c[z<4]=[36,30,27]
        c[(z>7)&(z<9)]=[181,144,99]
    if name.startswith('sleeve'):
        c[:]=[164,124,83]
        c[(z>24)&(z<26)]=[128,93,61]
        c[(y>6)]=[96,66,44]
    if name.startswith('hand'):c[:]=[217,123,97]
    if name=='weapon':
        c[:]=[48,49,51]
        c[(n[:,2]>.41)&(y<19)]=[104,101,94]
        c[(y>13)&(y<16)]=[121,79,55]
        c[(y>17)&(n[:,2]<.4)]=[26,25,29]
    if alt:
        if name in ('helmet','sleeveL','sleeveR','coat'):
            c=c*[.83,.9,.95]
            c[((x+z*2)//3%6<1)&(y>5)]=[91,70,53]
        if name=='head':
            c[(y>6)&(z>41.3)&(z<44.6)&(abs(x)>2)&(abs(x)<7.8)]=[255,255,255]
        if name=='muzzle':c[(x-z*.49+20>0)&(x-z*.49+20<1)]=[139,65,56]
        if name.endswith('ar'):c=c*[1.15,1.22,1.21]
    return index(c)
def cells(src,alt=False):
    data={}
    for name,m in src.items():
        loc=np.unique(np.rint(np.vstack((m.vertices,m.triangles_center))/pitch).astype(int),axis=0)
        base=loc.min(0)-3
        loc-=base
        volume=np.zeros(loc.max(0)+4,bool)
        volume[tuple(loc.T)]=1
        volume=ndi.binary_fill_holes(volume)
        pts=np.argwhere(volume)
        ns=-np.stack(np.gradient(ndi.gaussian_filter(volume.astype(float),1.25)),-1)[volume]
        ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),.00001)
        xyz=(pts+base)*pitch
        indices=paint(name,xyz,ns,alt)
        data[name]=(pts+base,indices,ns)
    detail(data,alt)
    return data
def detail(data,alt):
    # Paint the exposed voxels through two orthographic projections.
    # Each brush changes the actual stored colour of a cube, never the final image.
    charts=[
    [('head muzzle',32,46,'..0111111111111/.00111111111100/.10zzz1111zzzz1/.0213.vvvvv.321/..y..uvwwwvu.y./..i.utqtvtqtu../....utqutuqtu../....uttttttt.../.....1rrrss....'),
     ('helmet',28,31,'...hih../..hhhg./..ggg../.ggf.../..f....'),
     ('helmet',39,28,'.eeg/.ge./.dg.'),
     ('helmet',43,40,'...k/.on3/.nk./mk..'),
     ('weapon',30,53,'..90/.898/.787/.078/..89/..07/...98/....8/....79/.....7/.....8/.....0'),
     ('sleeveR',43,53,'..om/.nnk/mkl./kk..'),
     ('ear',52,41,'..vu/.ut./.t../..s.'),
     ('farEar',24,40,'.vu/vut/ut./.s.')],
    [('head muzzle',28,45,'0011111111111/.111111100001/.1utuvt10zzx1/.ttuvvut2yx../.tqutqut2.y../.sqttrts1iy../.tsuttsr3i.../...rrrs1.....'),
     ('helmet',32,32,'...gh/.ehg./.hg../.g...'),
     ('helmet',40,37,'..n.../.nmml./mmkkk./.lkk../...j..'),
     ('helmet',34,42,'.ccdddeh/..dddoon/...nnnlk'),
     ('weapon',21,54,'.......98/......980/.....890./....890../...890.../..780..../.780...../.80......'),
     ('sleeveR',38,55,'..nm./.onmk/nmkk./kk...'),
     ('ear',47,44,'..vut./.vut../.ut.../..t...')]]
    for j in [1,0]:
        strokes=charts[j]
        for names,x0,y0,art in strokes:
            for name in names.split():
                q,idx,ns=data[name]
                x,y,d=(q*pitch*.95*.93@lens(j*45).T).T
                x=np.rint(x+40).astype(int);y=np.rint(y+71+[0,-2][j]).astype(int)
                visible=(ns@lens(j*45)[2])>.18
                if name in ('head','muzzle','weapon'):
                    # Resolve the address of the closest exposed face for each brush hit.
                    coords=samples_for_blocks({name:data[name]})[name][0]
                    py,px,ids=zbuf(coords@lens(j*45).T*.93,(80,80),(40,71-2*j))
                    cell=np.rint(coords[ids]/(pitch*.95)*.99999).astype(int)
                    chosen=cKDTree(q).query(cell)[1]
                    x[chosen]=px
                    y[chosen]=py
                    visible[chosen]=True
                for v,line in enumerate(art.split('/')):
                    for u,k in enumerate(line):
                        if k!='.':
                            chosen=(x==u+x0)&(y==v+y0)&visible
                            if alt and k=='z':idx[chosen]=36
                            else:idx[chosen]=int(k,36)
    if alt:
        for name in ('ear','farEar'):
            q,idx,ns=data[name]
            idx[(q[:,2]==39)&(abs(q[:,0])>=14)]=2
def samples_for_blocks(data,sub=2):
    # All exposed cube faces, with broad normal smoothing to reduce flicker.
    axis=np.linspace(-.5+.5/sub,.5-.5/sub,sub)
    a,b=np.meshgrid(axis,axis)
    result={}
    for name,(pts,indices,normal) in data.items():
        xyz=[]; norms=[]; colours=[]
        origin=pts.min(0)-2
        q=pts-origin
        grid=np.zeros(q.max(0)+3,bool)
        grid[tuple(q.T)]=1
        for direction in np.vstack((np.eye(3,dtype=int),-np.eye(3,dtype=int))):
            i=np.argmax(abs(direction))
            visible=~grid[tuple((q+direction).T)]
            corners=np.broadcast_to(direction*.5,(sub*sub,3)).copy()
            corners[:,(i+1)%3]=a.ravel()
            corners[:,(i+2)%3]=b.ravel()
            xyz.append((pts[visible,None,:]+corners[None,:,:]).reshape(-1,3)*pitch*.95)
            norms.append((normal[visible]*.54+direction*.46).repeat(sub**2,axis=0))
            colours.append(palette[indices[visible]].repeat(sub**2,axis=0))
        result[name]=tuple(np.concatenate(x) for x in (xyz,norms,colours))
    return result
def ints(*x):return struct.pack('<'+'i'*len(x),*x)
def string(s):
    b=s.encode()
    return ints(len(b))+b
def meta(**d):return ints(len(d))+b''.join(string(k)+string(v) for k,v in d.items())
def chunk(tag,content=b'',children=b''):
    return tag.encode()+ints(len(content),len(children))+content+children
def vox(data,path):
    # VOX v150, all parts in the same 80 cube. Convert forward Y to the editor's -Y.
    parts=b'';nodes=b''
    for j,(name,(points,ids,_)) in enumerate(data.items()):
        pos=points*[1,-1,1]+[40,40,4]
        assert pos.min()>=0 and pos.max()<80
        parts+=chunk('SIZE',ints(80,80,80))
        parts+=chunk('XYZI',ints(len(points))+np.column_stack((pos,ids+1)).astype('u1').tobytes())
        nodes+=chunk('nTRN',ints(2*j+2)+meta(_name=name)+ints(2*j+3,-1,0,1)+meta(_t='0 0 36'))
        nodes+=chunk('nSHP',ints(2*j+3,0,1,j,0))
    graph=chunk('nTRN',ints(0,0,1,-1,-1,1,0))
    graph+=chunk('nGRP',ints(1,0,len(data),*range(2,2*len(data)+2,2)))+nodes
    graph+=chunk('LAYR',ints(0,0,-1))
    lut=np.zeros((256,4),np.uint8);lut[:len(P)]=P
    path.write_bytes(b'VOX '+ints(150)+chunk('MAIN',children=parts+graph+chunk('RGBA',lut.tobytes())))
if __name__=='__main__':
    src=meshes()
    path=Path('M3')
    primary=cells(src)
    vox(primary,path/'recruit.vox')
    cloud=samples_for_blocks(primary)
    ready(path,cloud)
    screenshot(path,samples_for_blocks(primary,4))
    alt=cells(src,True)
    ready(path/'B',samples_for_blocks(alt))
    vox(alt,path/'B/recruit.vox')
    build(path,lambda t:fall(cloud,t))
