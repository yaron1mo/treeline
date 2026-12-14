"""Side-by-side sheet at scale over a field-green background. usage: sheet.py out scale img..."""
import sys
from PIL import Image
out,sc=sys.argv[1],int(sys.argv[2]); fs=sys.argv[3:]
ims=[Image.open(f).convert('RGBA') for f in fs]
W=sum(i.width for i in ims)+4*(len(ims)-1); H=max(i.height for i in ims)
S=Image.new('RGBA',(W,H),(98,116,72,255)); x=0
for i in ims: S.alpha_composite(i,(x,0)); x+=i.width+4
S.resize((W*sc,H*sc),Image.NEAREST).save(out)
