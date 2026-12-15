size, row = 240, 173
body = Model()
body.points['pivot'] = (0, 3, 27)
body.box(0,0,15,51,116,18)
for s in (-1,1):
    x=24*s
    body.box(x,0,9,11,114,18)
    body.box(x,0,21,13,120,7)
    for y in range(-45,46,18):
        body.rod((x-6,y,9),(x+6,y,9),9)
        body.box(x,y,26,12,16,5)
    body.rod((s*18,-44,27),(s*18,16,27),3)
    body.box(s*12,43,26,20,19,6)
body.rod((0,3,23),(0,3,27),18)
body.rod((-25,-53,28),(25,-53,28),5)
turret = Model()
base=[(-22,-25),(22,-25),(24,9),(10,24),(-10,24),(-24,9)]
top=[(-19,-24),(19,-24),(19,7),(9,17),(-9,17),(-19,7)]
turret.slab(base,top,-2,16)
turret.rod((7,0,14),(7,0,17),6)
turret.points['hatch']=(7,0,17)
for s in (-1,1):
    turret.box(s*19,-6,16,3,34,6)
    turret.box(s*12,-21,16,14,9,7)
turret.box(0,-12,20,38,3,3)
turret.rod((0,13,6),(0,29,6),5)
turret.rod((0,24,6),(0,105,6),2.6)
turret.rod((0,100,6),(0,106,6),3.3)
