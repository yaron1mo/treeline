size = 96
body = Model()
body.oval(0,5,0,6,18,5)
body.rod((0,-21,0),(0,6,0),2.6)
wing=[(-34,1),(-33,-7),(33,-7),(34,1),(7,7),(-7,7)]
body.slab(wing,wing,1,2.5)
tail=[(-13,-23),(13,-23),(13,-18),(0,-14),(-13,-18)]
body.slab(tail,tail,1,2)
body.box(0,-20,5,2,6,8)
body.rod((0,21,0),(0,25,0),2)
body.points['prop']=(0,25,0)
rotors = [('prop','xz',10,2,2,10)]
