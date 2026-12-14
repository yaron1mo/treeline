"""One 24-frame shot. The drawing, rigid objects and debris have independent tracks."""
from shell import *
import random
from math import sin,cos,pi
def centre(bg,p,x,y): put(bg,p,x-p.width//2,y-p.height//2)
def ellipse(im,x,y,w,h,fill):
    if w<0 or h<0:return
    if w==0 and h==0:
        ImageDraw.Draw(im).point((round(x),round(y)),fill)
        return
    ImageDraw.Draw(im).ellipse((round(x-w),round(y-h),round(x+w),round(y+h)),fill)
def line(im,a,b,c,width=1):ImageDraw.Draw(im).line([tuple(map(round,a)),tuple(map(round,b))],fill=c,width=width)
def cast(bg,x,y,w,h,amount=85):
    shadow=blank()
    ellipse(shadow,x,y,w,h,(29,22,25,int(amount)))
    put(bg,shadow)
def stain(bg,x,y,t):
    # The leak comes after contact. Broken edge, wet lip and thin satellite spots.
    if t<0:return
    rng=random.Random(471)
    s=min(1,(t+1)/7)
    for i in range(45):
        a=rng.random()*2*pi
        r=rng.random()**.7
        u=x+cos(a)*r*(10+10*s); v=y+sin(a)*r*(7+8*s)
        w=(1-r)*9*s
        ellipse(bg,u,v,w+1,w*.65+1,P[37])
        if i%2:ellipse(bg,u,v,w,w*.65,P[39 if i%3 else 38])
    for i in range(21):
        u=x+rng.randint(-17,16); v=y+rng.randint(-11,11)
        if i/25<s:
            ellipse(bg,u,v,i%3,1,P[38])
            if i%3: line(bg,(u-1,v-1),(u,v-1),P[40+i%2])
def terrain():
    bg=field(80,80)
    rng=random.Random(964)
    for _ in range(115):
        x=rng.randrange(80); y=rng.randrange(80)
        c=rng.choice(['#a3a181','#747960','#888967','#7a7f61','#949577'])
        line(bg,(x,y),(x+rng.randrange(1,5),y-rng.randrange(2)),c)
    for x,y in [(8,16),(15,12),(69,68),(9,72),(25,23),(73,11),(31,3),(8,49),(67,49),(6,58)]:
        line(bg,(x-1,y),(x+3,y),'#676d55')
        for k in range(5):
            line(bg,(x+k//2,y),(x+k-2,y-rng.randrange(1,5)),rng.choice(['#626844','#777f52','#beb477']))
    return bg
# Pixel lettering for the torn skull. '-' is loss of silhouette, '.' keeps the drawing.
torn=[
'.......------------------',
'......0------------------',
'.....0y0---0-------------',
'.....0zy100g0-----0------',
'....01ihg01j0---0j0------',
'...00gyf00g00--0kg0------',
'...0hkgdc000101g0--------',
'..0zihd01010hgz0---------',
'..0yhd010011gy0----------',
'...1g0100000f10--0-------',
'...1f000g1dhzy1010-------',
'....1d0hgiiy1gg10--------',
'....31gy0yi1dhjf0--------',
'.....11f0c10f01f10-------',
'......3101dg0..010-------',
'........11f1...1---------',
'.........110...0---------']
def wound(im,x,y):
    # Bone, shadow, grey green marrow, a glint of wet surface.
    cmap=dict(zip('0cdefghijkyz13',[0,37,38,38,39,40,41,42,43,41,34,35,1,3]))
    for j,row in enumerate(torn):
        for i,k in enumerate(row):
            if k!='.' and x+i<80 and y+j<80:
                im.putpixel((x+i,y+j),P[cmap[k]] if k!='-' else (0,0,0,0))
    return im
def keys(src):
    out=[]
    for i,(x,y) in enumerate([(46,14),(51,19),(54,26),(53,26)]):
        a=quant(rgba(src/('source/fall%d.png'%i)),range(37))
        a=wound(a,x,y)
        # Clear any disconnected islands, leave the bottom half of the jaw.
        lab,n=ndi.label(mask(a),np.ones((3,3)))
        a=cut(a,lab==np.bincount(lab.ravel())[1:].argmax()+1)
        out.append(ink(a))
    return out
def loose():
    a=rgba(anchor/'death/diagonal-fall-05.png')
    a=quant(cut(a,poly([(0,20),(29,20),(29,53),(10,62),(0,62)])),range(37))
    a=a.crop(a.getbbox())
    return a
def buck(im,theta,pivot,dx=0,dy=0):
    return move(im.rotate(theta,center=pivot,resample=0),dx,dy)
def pose(path,t,poses):
    a=rgba(path/'layers/diagonal/body.png')
    if t<=0:return a
    if t==1:
        m=poly([(0,0),(79,0),(79,50),(45,51),(33,53),(0,51)])
        skull=wound(cut(a,m),38,22)
        return combine(cut(a,~m),buck(skull,-13,(40,50),3,-2))
    # weight stays over the planted foot until the knee folds
    i,x,y,theta=[(0,-4,8,-2),(0,-3,8,-4),(0,-2,8,-7),
                 (1,-4,9,5),(1,-4,9,-4),(2,-7,9,-9),
                 (3,-9,12,-21),(2,-9,9,-19),(3,-9,10,-20)][min(8,t-2)]
    a=buck(poses[i],theta,(41,62),x,y)
    if t==8:
        # The planted heel stays inside the frame.
        a=cut(a,np.indices((80,80))[0]<76)
    return a
def shell_track(t):
    if t<=0:return None
    # Move up-field while the shell describes a parabola in height.
    # After contact, speed falls sharply and the rim rocks to rest.
    x=39+2.03*min(t,9)+.74*min(5,max(0,t-9))
    y=67-4.25*min(t,9)-.88*min(7,max(0,t-9))
    z=26+1.95*t-(26+1.95*9)*t*t/81
    spin=21*t
    if t>=9:
        b=t-9;z=1.1*b*(4-b);spin=189+min(4,b)*10
    if t>=13:
        b=t-13;z=max(0,.98*b*(2-b));spin=229-27*min(2,b)
    if t>=15:spin=180-12*cos((t-15)*1.6)*.64**(t-15)
    return x,y,z,camera(45+min(t,14)*6)@turn(x=spin,y=sin(t*.38)*min(26,max(0,17-t)*4))
def gun_track(t):
    x=32-2.12*min(6,t)-.78*min(4,max(0,t-6))
    y=65-1.42*min(6,t)-.32*max(0,min(4,t-6))
    z=8+1.7*t-.50556*t*t if t<6 else max(0,1.1*(t-6)*(3-(t-6)))
    angle=12-10*min(t,6)+5*max(0,min(3,t-6))
    return x,y,z,angle
def ballistic(bg,t,front):
    # Projected particle motion. Longer, faster streaks on the exit side.
    rng=random.Random(153)
    for i in range(72):
        dx=rng.uniform(-2.2,5.9);dy=rng.uniform(-3.2,1.25)
        if i<32: dx=rng.uniform(1,5);dy=-dx*.57+rng.uniform(-1.3,1.8)
        large=i%8==0 or i in (15,35,55)
        bright=i%5==1
        lift=rng.uniform(.15,4.7)
        start=rng.uniform(0,1.7)
        b=t-start
        if b<0 or (i%2==0)!=front:continue
        impact=(lift+(lift*lift+4*.48*23)**.5)/.96
        f=min(impact,b)
        h=max(0,23+lift*f-.48*f*f)
        after=max(0,b-impact)
        if large:h+=max(0,1.3*after-.48*after**2)
        u=40+dx*(f+.17*min(after,3));v=63+dy*(f+.22*min(after,3))
        if not (1<u<79 and 1<v<79):continue
        tint=34 if bright else 39+i%3
        if large and h>0:cast(bg,u,v,2,1,50)
        v-=h
        if h<=0:
            ellipse(bg,u,v,2 if large else 1,1 if large else 0,P[38])
            ellipse(bg,u,v-1,1 if large else 0,0,P[tint])
        elif large:
            ellipse(bg,u,v,2,2,P[0]);ellipse(bg,u-.4,v-.4,1.45,1.23,P[tint])
            line(bg,(u-1,v),(u+sin(b*2),v-1),P[35 if bright else 42])
        elif b<4:
            delta=(4-b)*.48
            line(bg,(u-dx*delta,v-(dy-lift+b)*delta),(u,v),P[tint])
        else:ellipse(bg,u,v,i%2,0,P[tint])
def dust(bg,t,x,y):
    if not 0<=t<5:return
    im=blank()
    rng=random.Random(x*99+y)
    for i in range(26):
        a=rng.uniform(0,pi*2); r=rng.uniform(1.1,3.8)*t
        ellipse(im,x+cos(a)*(8+r),y+sin(a)*(4+r*.4)-1.2*t,2-t*.36,1-t*.2,(227,202,155,158-30*t))
    put(bg,im)
def build(path,bodyfn=None):
    poses=keys(path if (path/'source/fall0.png').exists() else Path('M1'))
    bg=terrain()
    rifle=loose()
    ready=rgba(path/'diagonal.png')
    # The two unpainted 3D falls lose the near ear as a separate piece.
    torn_ear=path.name in ('M2','M3')
    if torn_ear:
        ear=cut(rgba(path/'layers/diagonal/body.png'),poly([(47,40),(54,42),(54,51),(50,53),(46,50),(45,45)]))
        ear=ink(ear.crop(ear.getbbox()),True)
    frames=[]
    for frame in range(24):
        t=frame-3
        im=bg.copy()
        # Wind in the two grass tips gives the held pose three distinct ticks.
        if t<0:
            line(im,(11,16),(11+t,12),'#d0c28a')
            line(im,(68,68),(70+t,65),'#b2ac76')
        p=pose(path,t,poses) if bodyfn is None else bodyfn(t)
        if t>=8:stain(im,57,55,t-8)
        if t>0:
            x,y,z,r=shell_track(t)
            if bodyfn is not None:x=40-.84*(x-39)
            cast(im,x+2+z*.08,y+2,13+z*.07,7+z*.08,max(20,125-3*z))
            gx,gy,gz,angle=gun_track(t)
            cast(im,gx,gy+1,11,3,118-5*gz)
            ballistic(im,t,False)
        cast(im,40,68,12,5,80)
        if t>=5:cast(im,46,61,15,7,min(110,(t-4)*24))
        if t>=8:
            silhouette=mask(p)
            a=blank()
            a.paste((26,20,19,116),(2,2,82,82),Image.fromarray(silhouette))
            put(im,a)
        if t<=0:
            put(im,ready)
        else:
            dust(im,t-8,43,62)
            put(im,p)
            if t==1:
                gear=move(rgba(path/'layers/diagonal/weapon.png'),-2,0)
                put(im,gear)
            else:
                dust(im,t-6,19,57)
                centre(im,rifle.rotate(angle,expand=True),gx,gy-gz)
            dust(im,t-9,58 if bodyfn is None else 24,30)
            centre(im,helmet(r),x,y-6-z)
            if torn_ear:
                et=min(9,t)
                ex=49+2.42*et+.5*min(3,t-et)
                ey=47-5.0*et+.53*et*et
                ey-=max(0,(t-9)*(12-t))
                cast(im,ex,46+max(0,9-et),4,2,112-6*(9-et))
                centre(im,ear.rotate(-31*min(t,12),expand=True),ex,ey)
            ballistic(im,t,True)
            # A broad fan on the exit side, narrow at the origin.
            for j,(du,dv) in enumerate([(6,-8),(10,-8),(11,-4),(12,-1),(10,2),(4,-10),(9,-6),(11,-2)]):
                if t<=3:
                    start=(46+du*(t-1),36+dv*(t-1))
                    end=(46+du*t,36+dv*t)
                    line(im,start,end,P[38+j%3],2 if j%3==0 else 1)
                    ellipse(im,*end,1,1,P[42 if j%2 else 35])
            if t>0:
                tt=min(10,t)
                ex=46+2.55*tt
                ey=38-3*tt+.51*tt*tt
                if t>=10: ey-=max(0,(t-10)*(13-t))
                chip=stamp(blank((7,6)),0,0,'..00.../.0zy00./0zyixy0/0y0x10./.0.10../...0...')
                centre(im,chip.rotate(45*min(t,14),expand=True),ex,ey)

        if t==0:
            # One sharp diagonal to the impact point, visible for a single tick.
            line(im,(1,65),(36,43),'#efd996')
            line(im,(22,52),(36,43),'#fffdea')
            for k in [(-8,-2),(3,6),(0,-7),(7,-5),(8,0)]:
                line(im,(36,43),(36+k[0],43+k[1]),P[35])
            ellipse(im,36,43,3,2,P[36])
        if t==1:
            for a,b in [((54,30),(72,20)),((50,33),(64,30)),((48,34),(61,15))]:line(im,a,b,P[42])
        frames.append(im.convert('RGB'))
    sheet=Image.new('RGB',(480,320))
    for k,f in enumerate(frames):sheet.paste(f,(k%6*80,k//6*80))
    sheet.save(path/'beats.png')
    frames[-1].save(path/'corpse.png')
    for s,filename in [(4,'death.gif'),(2,'death-phone.gif')]:
        out=[f.resize((80*s,80*s),0) for f in frames]
        out[0].save(path/filename,save_all=True,append_images=out[1:],duration=80,loop=0,disposal=2,optimize=False)
if __name__=='__main__':
    import sys
    build(Path(sys.argv[1]))
