size = 72
body = Model()
body.box(0,0,1,13,22,8)
body.box(0,-2,7,10,14,5)
body.rod((0,10,2),(0,14,2),4)
rotors=[]
for x in (-13,13):
    for y in (-12,12):
        body.rod((0,0,0),(x,y,0),2.6)
        body.rod((x,y,-3),(x,y,5),4)
        key='hub'+str(len(rotors))
        body.points[key]=(x,y,6)
        rotors.append((key,'xy',10,2,2,15 if x*y>0 else 75))
