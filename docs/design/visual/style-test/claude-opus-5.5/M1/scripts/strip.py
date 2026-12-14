"""Frame strip over field green. usage: strip.py framesdir out scale cols"""
import sys,glob
from PIL import Image
fs=sorted(glob.glob(sys.argv[1]+'/*.png')); sc=int(sys.argv[3]); cols=int(sys.argv[4])
rows=(len(fs)+cols-1)//cols
S=Image.new('RGBA',(cols*80,rows*80),(98,116,72,255))
for i,f in enumerate(fs): S.alpha_composite(Image.open(f).convert('RGBA'),(80*(i%cols),80*(i//cols)))
S.resize((S.width*sc,S.height*sc),Image.NEAREST).save(sys.argv[2])
