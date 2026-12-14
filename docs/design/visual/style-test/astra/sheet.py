"""Sample the generator's own grid. Work in straight alpha before snapping to ink."""
from layers import *
def sample():
    im=rgba('M4/source/redraw.png')
    for i,(l,t,r,b) in enumerate([(173,186,620,855),(942,210,1388,855)]):
        h=[54,52][i]
        tiles=np.array(im.crop((l,t,r,b)).resize((36*9,h*9),0)).reshape(h,9,36,9,4)
        mode=np.median(tiles[:,2:-2,:,2:-2,:],axis=(1,3)).astype('uint8')
        out=put(blank(),Image.fromarray(mode),22-i*2,75-h)
        a=np.array(out)
        red,green,blue=a[:,:,:3].astype(float).transpose(2,0,1)
        olive=(red-green<22)&(green-blue>8)&(Y<45)
        a[olive,:3]=np.clip(a[olive,:3]*[1.13,1.25,1.02],0,255)
        out=quant(Image.fromarray(a),range(37))
        out.save('M4/source/cell%d.png'%i)
if __name__=='__main__':sample()
def build4():
    from impact import build
    path=Path('M4')
    fall=rgba('M4/source/fall.png')
    for j in range(4):
        x=j%2*627;y=j//2*627
        a=fall.crop((x,y,x+627,y+627))
        a=a.crop(Image.fromarray(mask(a)).getbbox())
        box=rgba('M1/source/fall%d.png'%j).getbbox()
        l,t,r,b=box
        a=put(blank(),a.resize((r-l,b-t),Image.Resampling.BOX),l,t)
        quant(a,range(37)).save(path/('source/fall%d.png'%j))
    for i,view in enumerate(views):
        im=rgba('M4/source/cell%d.png'%i)
        bare=rgba('M4/source/bare.png').crop([(173,186,620,855),(942,210,1388,855)][i])
        h=[54,52][i]
        bare=put(blank(),quant(bare.resize((36,h),0),range(37)),22-2*i,75-h)
        if i==0:
            helm=poly([(24,18),(55,18),(55,35),(50,35),(49,38),(51,44),(46,44),(33,44),(28,43),(30,36),(24,35)])
            prop=poly([(28,46),(32,46),(37,55),(38,59),(38,62),(35,61),(32,56),(31,53),(29,51)])
            stamp(im,37,49,'..v..../.q0uq0./.rrtsr.')
            stamp(im,28,47,'.080/.980/..89')
            stamp(im,32,51,'98./.98/.78')
            stamp(im,35,56,'98/.8/.7/.9')
            stamp(im,44,47,'..y/.zy/.y.')
        else:
            helm=poly([(25,20),(55,20),(55,42),(52,41),(49,39),(46,40),(46,47),(40,47),(35,46),(30,45),(26,44),(25,40)])
            prop=poly([(20,65),(22,61),(25,61),(33,54),(41,52),(43,53),(42,56),(37,57),(36,59),(34,61),(30,62),(26,61),(25,64),(21,66)])
            prop[66,22]=True
            stamp(im,31,49,'uqutqu/.qutqu/.sttt.')
            stamp(im,37,48,'zzx/..0')
            stamp(im,30,45,'z1')
            stamp(im,30,56,'..a98/.980./98...')
            stamp(im,26,60,'a8/87')
        for alt in (0,1):
            dest=path/'B' if alt else path
            a=im.copy()
            if alt:
                if i==0:
                    stamp(a,33,45,'00x1000001x000/0zzz00000zzz01/..yy2...1yy2')
                    stamp(a,36,47,'.u.s./..s../.s...')
                    stamp(a,50,37,'..q./.sq0/..0-/...0')
                    stamp(a,26,40,'ts/q2/20')
                    stamp(a,35,36,'..me1/.mc1/kc1')
                    stamp(a,42,49,'..y/.iz/.yi')
                    stamp(a,36,51,'..c./.ed./.f../.d..')
                else:
                    stamp(a,36,47,'1xx1/0zzz/1yy.')
                    stamp(a,30,45,'zz/1x')
                    stamp(a,49,44,'..s./.sq./..20/...0')
                    stamp(a,31,47,'...s/..s./.s..')
                    stamp(a,34,32,'..me1/.mc1/kc1')
                    stamp(a,33,52,'.c./.e./.f./.d.')
            export(dest,view,finish(ink(a),bare,helm,prop))
    for p in (path,path/'B'):plate(p)
    build(path)
if __name__=='__main__':build4()
