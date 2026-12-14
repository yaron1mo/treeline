"""Bake the poses used as input to the repaint."""
from collapse import *
def guides():
    path=Path('M5/source')
    # Rebuild the first fit used for the painted stills. The keyed fall
    # already uses the revised fit of the boot and pouch from M2.
    save_mesh('M5',first=True)
    still=meshcloud(0,'M5')
    screenshot(Path('M5'),meshcloud(2,'M5'))
    for i,view in enumerate(views):
        a=fixbase(render(still,i*45,first=True))
        assert np.array_equal(a,rgba(path/(view+'.png')))
    cloud=meshcloud()
    for j,t in enumerate([1,2,4,5,6,7,8,9,11]):
        a=render(cloud,45,hide=['weapon','helmet'],rig=transforms(t))
        move(a,-round(min(4,t*.54)),0).save(path/('lean%d.png'%j))
if __name__=='__main__':guides()
