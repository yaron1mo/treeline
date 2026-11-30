"""Apply the round 6 south fix (fix_south.ROWS) to the 8 round 4 walk frames, shifted with the body bob.
Writes work/r6/south/<nn>.png and work/r6/ops-south.json (workbench patch_pixels, frames 1-8)."""
import json, sys
sys.path.insert(0, 'work/r6')
import numpy as np
from PIL import Image
from fix_south import ROWS, P
import os
os.makedirs('work/r6/south', exist_ok=True)
DY = [0, -1, 0, 1, 2, 1, 0, -1]
def hexc(p): return '#%02x%02x%02x%s' % (p[0], p[1], p[2], 'ff' if p[3] else '00')
def rgba(c): return (0,0,0,0) if c is None else tuple(int(c[k:k+2],16) for k in (1,3,5))+(255,)
ops = []
base = np.array(Image.open('ready/south-walk-01.png').convert('RGBA')).astype(int)
for i in range(8):
    src = Image.open(f'ready/south-walk-{i+1:02d}.png').convert('RGBA')
    a = np.array(src).astype(int); dy = DY[i]
    cover = set()
    pix = []
    for y, x0, s in ROWS:
        for j, ch in enumerate(s):
            x, yy = x0 + j, y + dy
            cover.add((x, y))
            old = tuple(a[yy, x]); new = rgba(P[ch])
            if old != new: pix.append([x, yy, hexc(old) if old[3] else '#00000000', hexc(new) if new[3] else '#00000000'])
            a[yy, x] = new
    # report pixels in the arm box that differ from base (shifted) and are not covered
    left = [(x, y) for y in range(46, 57) for x in range(24, 53)
            if (x, y) not in cover and 0 <= y+dy < 80 and tuple(base[y, x]) != tuple(np.array(src)[y+dy, x])]
    print(i+1, 'dy', dy, 'changed', len(pix), 'uncovered diffs', len(left), left[:12])
    Image.fromarray(a.astype('uint8')).save(f'work/r6/south/{i+1:02d}.png')
    ops.append({'operation': 'patch_pixels', 'layer': 'image', 'frames': [i+1],
                'reason': f'r6 south frame {i+1}: bent left arm, pink hand, gun-metal rifle', 'pixels': pix})
json.dump(ops, open('work/r6/ops-south.json', 'w'))
