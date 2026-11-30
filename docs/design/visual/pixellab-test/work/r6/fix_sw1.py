"""SW walk frame 1 fix (after cleanup): top-most mid-grey pixel of each rifle column -> light grey
(the light top edge the other 7 frames have); stray light grey on the helmet (46,43) -> helmet colour."""
import json
import numpy as np
from PIL import Image
f = 'ready3/south-west-walk-01.png'
a = np.array(Image.open(f).convert('RGBA'))
GL, GM = (0xa2,0xa8,0xad), (0x6d,0x73,0x7a)
h = lambda p: '#%02x%02x%02x%02x' % tuple(p)
pix = []
for x in range(24, 36):
    for y in range(45, 54):
        if tuple(a[y, x, :3]) == GM and a[y, x, 3]:
            pix.append([x, y, h(a[y, x]), '#a2a8adff']); break
nb = [tuple(a[43 + dy, 46 + dx]) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy)]
vals, cnt = np.unique(np.array(nb), axis=0, return_counts=True)
pix.append([46, 43, h(a[43, 46]), h(vals[cnt.argmax()])])
ops = [{'operation': 'patch_pixels', 'layer': 'image', 'frames': [1], 'reason': 'r6 SW walk frame 1: rifle light top edge, stray grey on helmet', 'pixels': pix}]
json.dump(ops, open('work/r6/ops-sw1.json', 'w'), separators=(',', ':'))
print(json.dumps(ops, separators=(',', ':')))
for x, y, _, n in pix: a[y, x] = [int(n[i:i+2], 16) for i in (1, 3, 5, 7)]
Image.fromarray(a).save('work/r6/sw1-fixed-local.png')
