"""Rigid hierarchy with hip, neck and shoulder keys for the 3D death."""
from bake import *
from impact import build,wound
def transforms(t):
    # heel contact, hip buckles, shoulder contact, settle
    i=min(t,11)
    hip=[0,2,6,9,14,23,37,55,78,70,76,75][i]
    neck=[0,24,29,25,20,16,10,4,0,9,3,4][i]
    height=[15,15,15,14.7,14,13,11,8,6,8,7,7][i]
    amt=hip/75
    pivot=np.array([0,-1,15])
    new=np.array([-6.1*amt,-1-4*amt,height])
    out={}
    def joint(name,parent,Q,origin=None):
        R,B=out[parent]
        p=np.array(spec[name][-2] if origin is None else origin)
        out[name]=(R@Q,B+R@(p-Q@p))
    root=turn(hip,-amt*9,amt*19)
    out['coat']=(root,new-root@pivot)
    joint('head','coat',turn(neck-amt*12,-6*amt,-28*amt),(0,0,32))
    for k in ['farEar','ear','helmet','muzzle']:
        joint(k,'head',turn(y=(1 if k=='farEar' else -1)*amt*14 if 'ear' in k.lower() else 0))
    joint('pack','coat',turn())
    for k,a in [('boot',1),('farBoot',-1)]:
        Q=turn(hip*.68+a*amt*9,-a*amt*24,-a*amt*13)
        out[k]=(Q,new-Q@pivot)
    # Sweep each hand toward its own landing point. Preserve shoulder-to-grip length.
    from scipy.spatial.transform import Rotation
    for side,origin,grip,goal in [('L',[-8,1,26],[-6,9,25],[-21,-8,3]),
                                     ('R',[8,1,26],[-2,14,24],[18,-5,2])]:
        origin=np.array(origin)
        start=grip-origin
        shoulder=root@origin+out['coat'][1]
        dest=np.array(goal)-shoulder
        axis=np.cross(start,dest)
        angle=np.arctan2(np.linalg.norm(axis),np.dot(start,dest))
        rot=Rotation.from_rotvec(axis/np.linalg.norm(axis)*angle)
        blend=min(1,max(0,(i-1)/7))
        if i==9:blend=.84
        if side=='L':blend=min(1,blend*1.25)
        R=Rotation.from_rotvec(rot.as_rotvec()*blend).as_matrix()
        out['sleeve'+side]=(R,shoulder-R@origin)
    joint('handL','sleeveL',turn())
    joint('handR','sleeveR',turn())
    joint('weapon','coat',turn())
    return out
def fall(cloud,t,show=False):
    if t<1:return blank()
    rig=transforms(t)
    hide=['weapon','helmet','ear']
    a=render(cloud,45,hide=hide,rig=rig)
    r,b=rig['head']
    x,y,d=lens(45)@(r@[0,2,44]+b)*.93+[40,71,0]
    x,y=round(x),round(y)
    if show:
        print(t,x,y,a.getbbox())
        return a
    return move(wound(a,x-2,y-14),-round(min(4,t*.54)),0)
if __name__=='__main__':
    cloud=meshcloud()
    build(Path('M2'),lambda t:fall(cloud,t))
