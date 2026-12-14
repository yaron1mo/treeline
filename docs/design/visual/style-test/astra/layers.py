"""Hand masks, palette ramps and pixel corrections for the first two edits."""
from studio import *
Y,X=np.indices((80,80))
caps=[
 [(22,14),(56,14),(56,34),(50,34),(47,37),(46,41),(43,43),(32,43),(29,41),(29,38),(29,35),(25,34)],
 [(24,12),(54,12),(53,31),(52,31),(49,31),(47,33),(45,34),(41,36),(29,36),(26,35),(26,27)]]
items=[
 [(30,47),(32,46),(36,52),(38,55),(39,58),(39,59),(38,59),(38,61),(36,61),(35,59),(32,55),(31,52),(28,50)],
 [(20,57),(22,53),(25,53),(29,50),(35,45),(42,45),(40,49),(37,50),(36,53),(35,56),(33,56),(33,54),(30,54),(28,53),(24,58),(20,58)]]
def finish(im,base,h,w):
    # Rebuild covered regions only. Inpaint any residual gaps between the two silhouettes.
    m=mask(im)
    h=h&m
    w=w&m&~h
    a=np.array(im)
    b=np.array(base)
    a[h|w]=b[h|w]
    holes=(h|w)&(a[:,:,3]==0)
    missing=ndi.binary_fill_holes(a[:,:,3]>0)&holes
    ij=ndi.distance_transform_edt(a[:,:,3]==0,return_distances=False,return_indices=True)
    a[missing]=a[tuple(ij[:,missing])]
    body=Image.fromarray(a)
    out={'body':body,'weapon':cut(im,w),'helmet':cut(im,h)}
    assert np.array_equal(combine(*out.values()),im)
    return out
def enhance(i,mud=False):
    load=lambda s: rgba(Path('M1/source')/(s+str(i)+'.png'))
    art=load('mud' if mud else 'detail')
    h=poly(caps[i]); w=poly(items[i])
    # Shift fabric and skin apart in hue. Keep dirt patches warm.
    a=np.array(art)
    r,g,b=a[:,:,:3].astype(float).transpose(2,0,1)
    fabric=h&(r-g<25)&(g>44)
    a[fabric,:3]=np.clip(a[fabric,:3]*[1.13,1.20,1.02],0,255)
    cloth=(Y>[51,45][i])&~w&(r>55)&(r-g<53)
    a[cloth,:3]=np.clip(a[cloth,:3]*[1.14,1.2,1.10],0,255)
    art=quant(Image.fromarray(a),range(37))
    bare=quant(load('bare'),range(37))
    if not i:
        stamp(art,32,44,'100000111100001/.0zz000000zz0../..2x3....3x2../..y.vwwwvu.y../..zuvqvvsquz../..iytqutuqry../...1utssst1.../....111111....')
        stamp(art,31,26,'..ihh/.hhg./.hg../.g...');stamp(art,44,28,'..g/.n3/n3.')
        stamp(art,36,37,'..dddccc/.ddcccc/ccccc')
        stamp(art,44,39,'..h3/.i2/h2')
        stamp(art,49,35,'..vu/.t..')
        stamp(art,25,36,'.wvu/vut./ut..')
        stamp(art,29,48,'.980./b980./.8900/..890/...89/....8')
        stamp(art,34,54,'980./.870/.890/..a8/..79/.018/..01')
        stamp(art,29,52,'tu0/vt1/ss2/.q.')
        stamp(art,42,55,'nol/.mk')
        stamp(art,41,66,'mnnl/kkkj')
        stamp(art,44,70,'lkk')
    else:
        stamp(art,29,37,'10000000100002/.yz000000zzx1./.1x3.vvv22x1./..1vwwvvut2../..utqvuqtu.y./..ttqusqsszy./..1sttttsyi../...11rr111...')
        stamp(art,31,19,'..hhhg/.ihg../hhg.../hg....')
        stamp(art,44,29,'..k/mm3/32.')
        stamp(art,37,33,'..efg/.ddde/cccd')
        stamp(art,47,34,'..wu/.vu./.st.')
        stamp(art,32,46,'.....980/...0a870/..098778/.097780./a87800../8780....')
        stamp(art,23,51,'....098/..00987/..0987./.0970../0870...')
        stamp(art,29,54,'870./.80./.780/.070')
        stamp(art,37,50,'.vu./wvu0/.tr0/.q1.')
        stamp(art,42,52,'nmk/.lk')
        stamp(art,40,58,'nnnl/ommk')
    if i==0:
        stamp(bare,32,41,'mmnnnmm/mklmmml/43kk344')
        stamp(art,32,44,'0000000000000000/10zzx00000xzz012/.1ay3vwwwv3ya1../..2.uvwwwvu.2.../..yutqtvtqtuY.../..iytqrstqryi.../...2sttttts2..../....1000001.....')
        stamp(art,31,50,'98/79/18/.7')
        stamp(art,36,56,'98/.80/.79/.07')
        stamp(art,38,28,'cd/.e')
        stamp(art,36,22,'.h./ihg')
        stamp(art,47,38,'c21/c3./4..')
    else:
        stamp(art,29,37,'000000001000002/0y1000000zzx012/.12wvvv32yx3243/.0vwwvut233l5k2/.utqvuqst2.zl32/.utqusqst3zyk31/.1sttttsryi4311/..11rrq111111..')
        stamp(art,32,49,'..b9/.a9/99')
        stamp(art,29,54,'871/.78/.07')
        stamp(art,52,32,'21./32./.3.')
    if mud:
        if i==0:
            stamp(art,36,46,'..r../.r.../s....')
            stamp(art,33,45,'0zzx/..0.')
            stamp(art,50,37,'..r./..qs/...0')
            stamp(art,28,30,'gh3/gc./c..')
        else:
            stamp(art,33,39,'..r./.r../s...')
            stamp(art,49,37,'..r./.rq./..0.')
            stamp(art,34,22,'.dc/cc.')
    # Deliberate dark outside contour.
    art=ink(art)
    dy=75-art.getbbox()[3]
    return {k:move(im,0,dy) for k,im in finish(art,bare,h,w).items()}
if __name__=='__main__':
    for mud in [False,True]:
        path=Path('M1/B' if mud else 'M1')
        for i,v in enumerate(views): export(path,v,enhance(i,mud))
        plate(path)
