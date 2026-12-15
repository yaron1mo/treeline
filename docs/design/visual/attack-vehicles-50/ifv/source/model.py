size, row = 176, 140
body = Model()
body.points['pivot']=(0,-6,26)
body.slab([(-25,-54),(25,-54),(25,55),(-25,55)],[(-23,-53),(23,-53),(23,33),(-23,33)],6,20)
for s in (-1,1):
    x=23*s
    body.box(x,0,8,8,104,16)
    body.box(x,0,17,9,108,3)
    for y in range(-43,44,17):
        body.rod((x-5,y,8),(x+5,y,8),8)
    body.box(s*10,-36,27,17,25,2)
    body.rod((s*21,-35,26),(s*21,23,26),3)
body.rod((0,-6,25),(0,-6,27),13)
turret = Model()
turret.rod((0,0,-1),(0,0,10),15)
turret.rod((0,0,10),(0,0,13),12)
turret.rod((4,-2,13),(4,-2,15),5)
turret.points['hatch']=(4,-2,15)
turret.box(0,-12,8,24,8,10)
turret.rod((0,9,6),(0,21,6),4)
turret.rod((0,19,6),(0,57,6),2)
