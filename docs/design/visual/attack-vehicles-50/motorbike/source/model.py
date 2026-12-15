size, row = 96, 76
body=Model()
for y in (-16,16):
    body.rod((-3,y,8),(3,y,8),8)
body.box(0,0,12,10,31,11)
body.box(0,7,18,11,14,7)
body.rod((-12,-15,21),(12,-15,21),5)
body.oval(0,0,25,10,10,12)
body.oval(0,5,36,13,13,11)
body.oval(0,16,31,6,5,5)
body.rod((-13,13,22),(13,13,22),1.5)
body.rod((0,13,20),(0,20,20),5)
for s in (-1,1):
    body.rod((s*7,-2,26),(s*11,12,22),4)
    body.oval(s*8,2,14,4,8,7)
    body.oval(s*11,9,32,4,5,5)
    body.box(s*8,-11,15,7,12,9)
