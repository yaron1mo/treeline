"""Two registered repaint passes. Pixel clusters inside each surface are art directed."""
from layers import *
from impact import build,wound
path=Path('M5')
def paint(i,alt):
    base=path/'source'
    art=quant(rgba(base/(('feral' if alt else 'paint')+str(i)+'.png')),range(37))
    bald=quant(rgba(base/('open%d.png'%(i+2*alt))),range(37))
    if i==0:
        h=poly([(22,18),(56,18),(56,38),(50,39),(49,45),(44,46),(35,46),(29,47),(29,39),(23,39)])
        g=poly([(29,51),(33,51),(39,59),(40,64),(39,68),(36,68),(33,61),(32,56),(29,54)])
        stamp(art,32,47,'0110000000000010/10zzx000000xzz01/.12x3uvwwvu3x21./..3.mvwwvvum.3../..y.utrutsru.y../..i.tq0ut0qt.i../...3sttssstt3.../.....100001.....')
        stamp(art,30,51,'19./098/079/.07/..8')
        stamp(art,33,55,'a981/.798/..87/..07/...8')
        stamp(art,36,60,'a98./.98./.87./.17./.70./.90./.10.')
        stamp(art,29,55,'uv3/tu3/st2/.q.')
        stamp(art,40,60,'nml/.lk')
        stamp(art,43,56,'..n/.no/mk.')
        stamp(art,25,40,'tuu/vts/st./q..')
        stamp(art,51,40,'ut/.ut/.ts')
        stamp(art,40,43,'..no/.nk/ms.')
        if alt:
            stamp(art,33,48,'0zzz000000zzz0/.xyx...s..iyx./......s....z../.....s.....y..')
            stamp(art,37,53,'..1c./.1de./..f../..d..')
            stamp(art,54,42,'...q/..q0/.q0-/.r00/..s.')
            stamp(art,26,44,'rt/q1/1.')
            stamp(art,32,35,'..nd/.nc./dc..')
    else:
        h=poly([(26,17),(54,17),(54,41),(46,40),(44,43),(40,46),(34,46),(29,43),(26,41),(26,38)])
        g=poly([(16,64),(23,57),(29,52),(35,51),(39,52),(37,54),(32,57),(29,58),(29,61),(27,62),(26,60),(21,65),(16,66)])
        stamp(art,28,45,'100...ddd..../1y10000000000/.1xuvvt10zzx1/.1vwwwvt3x21./.0uqtuqt2.z../.1tqutqs3iy../..1stttsyi1../...11rr111...')
        stamp(art,31,52,'...7890/..9801./.a870../9870...')
        stamp(art,25,55,'...098/.00a87/0a9870/98701./780...')
        stamp(art,20,58,'...0087/..09870/.09870./07870../0800.../00.....')
        stamp(art,30,57,'0uv./wvu./vts./tsr./.q..')
        stamp(art,24,59,'...100/..0tu0/.0uvt0/0utr0./0rs0../.00...')
        g|=poly([(19,58),(25,53),(28,54),(26,60),(20,64)])
        g&=~poly([(27,60),(28,60),(28,61),(27,62),(24,63),(24,62)])
        stamp(bald,24,59,'...100/..0tu0/.0uvt0/0utr0./0rs0../.00...')
        stamp(bald,25,56,'..0ml/.0nm3/0nml3/0mlk1/0ll1./.1...') 
        stamp(art,37,61,'kkk3/3122')
        stamp(art,44,63,'onlm/.mlk/.jk2')
        stamp(art,36,56,'..nno/omml./mkl..')
        stamp(art,46,43,'..uv/.uvt/.ts./.s..')
        stamp(art,38,43,'..gh/.on./mk..')
        stamp(art,37,34,'..he/.gc./dc..')
        if alt:
            stamp(art,29,46,'zz1000000xx001/.x1.....zzz01./......s.iyx...')
            stamp(art,31,47,'..s../.s.../r....')
            stamp(art,33,51,'1d./.e./.f./.d.')
            stamp(art,50,45,'..ts/.tsq/..q0/.q0-/.s00')
            stamp(art,32,31,'..nd/.nc./dc..')
    return finish(ink(art),bald,h,g)
def still():
    for alt in (0,1):
        p=path/'B' if alt else path
        for i,v in enumerate(views):export(p,v,paint(i,alt))
        plate(p)
if __name__=='__main__':still()

def tipped(t):
    if t<1:return blank()
    i=[0,1,1,2,3,4,5,6,7,8][min(9,t-1)]
    a=quant(rgba(path/('source/leanpaint%d.png'%i)),range(37))
    x,y=[(39,21),(41,19),(41,18),(43,18),(45,19),(47,20),(51,24),(55,32),(54,29),(55,31)][i]
    wound(a,x,y)
    # A ragged second edge where the temple meets the ear. Wet fringe on the jaw.
    stamp(a,x+8,y+13,'...1..0./..10y10./...zi0../..1i01../.1c1....')
    for u,v,k in [(11,9,38),(10,13,39),(10,14,40),(11,15,37),(10,16,41),(11,17,39),(10,18,38),(10,19,37),(9,20,39)]:
        if i>=3 or v<15:a.putpixel((x+u,y+v),P[k])
    if i>=6:
        stamp(a,33,58,'..lmk3/.knmlk/kj3...')
        stamp(a,37,67,'1111/0777/1001')
        stamp(a,44,55,'..k/.m3/l3.')
    if t==3:a=move(a,1,-1)
    if t==8:a=move(a,0,1)
    lab,_=ndi.label(mask(a),np.ones((3,3)))
    return cut(a,lab==np.bincount(lab.ravel())[1:].argmax()+1)
if __name__=='__main__':build(path,tipped)
