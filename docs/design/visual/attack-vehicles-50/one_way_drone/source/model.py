size = 112
body = Model()
wing=[(-31,-24),(31,-24),(31,-14),(4,26),(-4,26),(-31,-14)]
body.slab(wing,wing,-1,3)
body.oval(0,4,0,6,30,5)
body.rod((0,-28,0),(0,10,0),4)
for s in (-1,1):
    body.box(30*s,-19,2,2,12,11)
body.points['prop']=(0,-29,0)
rotors=[('prop','xz',12,2.4,2,10)]
