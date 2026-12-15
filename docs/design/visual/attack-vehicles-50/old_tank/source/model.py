size, row = 224, 159
body = Model()
body.points['pivot'] = (0, 6, 24)
body.box(0, 0, 14, 41, 106, 16)
for s in (-1, 1):
    x = s*22
    body.box(x, 0, 9, 9, 104, 18)
    body.box(x, 0, 20, 11, 108, 4)
    for y in range(-40, 41, 20):
        body.rod((x-5,y,9), (x+5,y,9), 8)
    body.box(x, 2, 24, 9, 75, 4)
    body.rod((x,-30,27), (x,26,27), 2)
body.rod((-23,-45,27), (23,-45,27), 5)
body.rod((0,41,22), (0,41,26), 9)
body.rod((0,6,21), (0,6,24), 17)
turret = Model()
turret.oval(0,0,2,20,23,12)
turret.rod((7,1,13),(7,1,16),6)
turret.points['hatch'] = (7,1,16)
for y in (-12, -6):
    for x in (-16,16):
        turret.rod((x,y,4),(x,y,15),1)
    turret.rod((-16,y,15),(16,y,15),1)
turret.rod((0,16,6),(0,26,6),5)
turret.rod((0,24,6),(0,97,6),2.5)
turret.rod((0,92,6),(0,98,6),3.3)
