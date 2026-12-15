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
    for y in range(-48,49,16):
        body.box(s*31,y,17,4,15,16)
    body.box(s*12,43,26,23,22,6)
    body.box(s*12,-46,27,22,20,5)
body.rod((0,3,23),(0,3,27),18)
turret = Model()
base=[(-26,-27),(26,-27),(29,6),(10,26),(-10,26),(-29,6)]
top=[(-23,-25),(23,-25),(23,5),(9,18),(-9,18),(-23,5)]
turret.slab(base,top,-2,16)
turret.rod((7,8,14),(7,8,17),6)
turret.points['hatch']=(7,8,17)
for s in (-1,1):
    for y in (-21,-11,-1):
        turret.box(s*26,y,11,7,9,10)
    for i in range(3):
        turret.box(s*(12+6*i),19-6*i,10,7,7,9)
    for y in (-24,-3):
        turret.box(s*20,y,19,2,2,10)
    turret.box(s*22,-14,24,2,26,2)
for y in range(-26,0,4):
    turret.box(0,y,24,44,1.5,2)
for x in range(-18,20,4):
    turret.box(x,-14,24,1.5,26,2)
turret.rod((0,13,6),(0,29,6),5)
turret.rod((0,24,6),(0,105,6),2.6)
turret.rod((0,100,6),(0,106,6),3.3)
