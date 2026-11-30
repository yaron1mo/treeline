"""Round 5: pixel fixes on the 2 pixen base frames. Writes south-fixed.png,
south-west-fixed.png and the workbench changes (ops-south.json, ops-sw.json)."""
import json
from PIL import Image
LIGHT, MID = '#a2a8ad', '#6d737a'          # the 2 new gun-metal greys
hx = lambda p: '#%02x%02x%02x' % p[:3]
CLEAR = '#00000000'

def run(src, dst, opsfile, rules):
    im = Image.open(src).convert('RGBA'); a = im.load()
    px = {}
    def put(x, y, new):
        old = a[x, y]; o = hx(old) + ('ff' if old[3] else '00')
        if old[3] == 0: o = '#00000000'
        n = new if len(new) == 9 else new + 'ff'
        if o == n: return
        if (x, y) in px: o = px[(x, y)][2]
        px[(x, y)] = [x, y, o, n]
        a[x, y] = (0, 0, 0, 0) if n.endswith('00') else tuple(int(n[i:i+2], 16) for i in (1, 3, 5)) + (255,)
    rules(a, put)
    im.save(dst)
    ops = [{"operation": "patch_pixels", "layer": "image", "frames": [1], "reason": "round 5 fix", "pixels": [p for p in px.values() if p[2] != p[3]]}]
    json.dump(ops, open(opsfile, 'w'))
    print(dst, len(ops[0]['pixels']), 'px')

def south(a, put):
    # 1. barrel 3 px shorter: erase outside x>=52 below y 55, black cap
    for y in range(55, 62):
        for x in range(52, 58):
            if a[x, y][3]: put(x, y, CLEAR)
    for y in (57, 58):
        if a[51, y][3]: put(51, y, '#000000')
    # 2. sleeves: pink forearms -> camo sleeve; hands stay pink
    sleeve = {'ed9891': '#786348', 'd4766c': '#4a3e2e', 'cb6c65': '#2c251b', 'b45d54': '#2c251b', 'e78f89': '#786348'}
    for y in range(47, 52):
        for x in range(27, 32):
            c = hx(a[x, y])[1:]
            if a[x, y][3] and c in sleeve: put(x, y, sleeve[c])
    for y in range(47, 50):
        for x in range(47, 52):
            c = hx(a[x, y])[1:]
            if a[x, y][3] and c in sleeve: put(x, y, sleeve[c])
    # camo spots on the sleeves
    for x, y, c in [(29, 48, '#957d61'), (30, 49, '#3a3426'), (49, 49, '#957d61')]:
        put(x, y, c)
    # 3. rifle gun-metal
    for y in range(46, 61):
        for x in range(34, 53):
            c = hx(a[x, y])[1:]
            if c in ('969289', 'a49f87', '888377'): put(x, y, LIGHT)
            elif c in ('787365', '676359'): put(x, y, MID)

def sw(a, put):
    # 1. barrel shorter: erase x<=18, black muzzle cap at x=19
    for y in range(50, 70):
        for x in range(0, 19):
            if a[x, y][3]: put(x, y, CLEAR)
    for y in (58, 59, 60):
        if a[19, y][3]: put(19, y, '#000000')
    # 2. front hand under the handguard
    for x, y, c in [(25, 55, '#e58480'), (26, 55, '#e58480'), (27, 55, '#b96c5d'),
                    (25, 56, '#e58480'), (26, 56, '#b96c5d'), (27, 56, '#000000'),
                    (24, 56, '#000000'), (25, 57, '#000000'), (26, 57, '#000000')]:
        put(x, y, c)
    # 3. rifle gun-metal (grey pixels only)
    for y in range(44, 62):
        for x in range(19, 36):
            c = hx(a[x, y])[1:]
            if c in ('949697', '7f8282'): put(x, y, LIGHT)
            elif c in ('6e6f6e', '666767', '575959'): put(x, y, MID)

run('s-pixen1.png', 'south-fixed.png', 'ops-south.json', south)
run('sw-pixen3.png', 'south-west-fixed.png', 'ops-sw.json', sw)
