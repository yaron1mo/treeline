size, row = 120, 94


class Buggy(Model):
    def project(self, yaw, size, row=None):
        if yaw == 90:
            return profile.project(yaw, size, row)
        return super().project(yaw, size, row)


body = Buggy()
body.box(0,0,10,36,55,9)
body.box(0,19,15,34,17,6)
body.box(0,-20,17,36,11,14)
body.rod((-18,-24,26),(18,-24,26),5)
body.rod((-18,-15,33),(18,-15,33),1.5)
for s in (-1,1):
    for y in (-20,21):
        body.rod((s*16,y,10),(s*25,y,10),10)
    body.rod((s*18,-15,33),(s*18,16,15),1.5)
    body.rod((s*18,-15,33),(s*18,-19,10),1.5)
    body.oval(s*10,0,24,9,10,12)
    body.oval(s*10,0,34,10,10,9)
    body.oval(s*10,9,30,5,4,4)
    body.oval(s*14,24,18,4,4,4)

# Stagger the seats in the west view so both faces show at game size.
profile = Model()
profile.box(0,0,11,22,65,10)
profile.box(0,22,15,21,21,7)
profile.oval(6,31,20,4,4,5)
profile.rod((-9,-30,25),(9,-30,25),5)
for s in (-1,1):
    for y in (-25,24):
        profile.rod((s*9,y,10),(s*16,y,10),10)
    profile.rod((s*10,-22,35),(s*10,-24,13),2)
    profile.rod((s*10,-22,35),(s*10,-5,35),2)
    profile.oval(s*5,-s*10-5,22,7,9,10)
    profile.oval(s*5,-s*10-5,32,10,10,10)
    profile.oval(s*5,-s*10+4,28,5,4,4)
