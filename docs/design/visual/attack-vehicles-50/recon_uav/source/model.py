size = 96
body = Model()
body.oval(0,9,0,7,22,6)
body.rod((0,-30,0),(0,6,0),3)
wing=[(-34,-3),(-32,-12),(32,-12),(34,-3),(7,7),(-7,7)]
body.slab(wing,wing,1,2.5)
tail=[(-13,-31),(13,-31),(13,-25),(0,-21),(-13,-25)]
body.slab(tail,tail,1,2)
body.box(0,-28,5,2,8,9)
body.rod((0,26,0),(0,32,0),4)
body.points['prop']=(0,33,0)
rotors = [('prop','xz',10,2,2,10)]
