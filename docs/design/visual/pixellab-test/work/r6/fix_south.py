"""Round 6 south fix: new short bent left arm (screen right) and 2 gun-metal greys on the rifle.
Works on ready/south-walk-01.png (round 4). Writes work/r6/south-key.png and ops (frame 1)."""
import json, sys
from PIL import Image
P = {'A':'#000000','B':'#444132','C':'#6b5343','D':'#5b443a','E':'#262017','H':'#18130e','I':'#383125',
     'J':'#8a6d4c','K':'#78654a','O':'#977b62','P':'#4e352c','Q':'#a58e78','R':'#bda692','S':'#cfb6a5',
     'T':'#ac7a5d','U':'#965e4b','V':'#855849','L':'#827666','M':'#aaa48c',
     'F':'#e78f8b','g':'#a2a8ad','m':'#6d737a','.':None}
# rows: (y, x_start, string); '.' = transparent
ROWS = [
 (46, 25, "AggmmmA"),
 (47, 25, "AgmmIIA"),
 (48, 25, "AmmIIIA"),
 (49, 25, "AmIIIEAAA"),
 (49, 34, "EIPEEEEEECKEAOQQRA"),
 (50, 25, "AAAAgmIIA"),
 (50, 34, "PEEPSPPDIIKEAOOKCA"),
 (51, 26, "AFAgmIIA"),
 (51, 34, "QQIPPCRDIEEAOOKCA."),
 (52, 27, "AAgmmIA"),
 (52, 34, "QQICEEHEEEAOOKCA.."),
 (53, 29, "AgmIA"),
 (53, 34, "AIAAAAAAAOOOKCA."),
 (54, 29, "AAgmI"),
 (54, 34, "FFUOOKOOCOOCCIA."),
 (55, 30, "AgmI"),
 (55, 34, "FUVCCCICCICIIA.."),
 (56, 30, "AgmE"),
 (56, 34, "AAAAAAAAAAAAA..."),
 (57, 30, "AAAA"),
]
def build(src):
    im = Image.open(src).convert('RGBA'); px = im.load()
    for y, x0, s in ROWS:
        for i, ch in enumerate(s):
            c = P[ch]
            px[x0+i, y] = (0,0,0,0) if c is None else tuple(int(c[k:k+2],16) for k in (1,3,5))+(255,)
    return im
if __name__ == '__main__':
    build('ready/south-walk-01.png').save('work/r6/south-key.png')
