"""Last step for the straight view: the approved straight anchor stands on row 73; move all straight files down 1 px
so the feet are on row 74 (rule 1). Run once, after layers_rifle.py and the look B download."""
from PIL import Image
import glob
for f in glob.glob('look/straight-*.png')+glob.glob('lookB/straight-*.png'):
    im=Image.open(f).convert('RGBA'); c=Image.new('RGBA',(80,80)); c.alpha_composite(im,(0,1)); c.save(f)
