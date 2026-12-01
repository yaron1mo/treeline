# Cleanup on the PixelLab output (variant 2, after reduce-colors): 10 pixels, outline gaps and 1 tusk pixel.
from PIL import Image
D='docs/design/visual/candidates/issue-106/'
im=Image.open(D+'variant-2-attempt-1-reduced.png').convert('RGBA'); P=im.load()
OL=(0x26,0x20,0x17,255); T=(0,0,0,0); TUSK=(0xdd,0xc9,0xb9,255)
edits=[((57,59),OL),((57,60),OL),((57,61),OL),((52,60),OL),((52,61),OL),   # outline gaps beside the hanging hand
       ((53,62),OL),((56,62),OL),((53,63),T),((56,63),T),                    # round the hand's lower corners
       ((34,48),TUSK)]                                                       # left tusk: 1 px -> 2 px (palette colour)
for xy,c in edits: P[xy]=c
im.save(D+'straight-ready-01.png')
