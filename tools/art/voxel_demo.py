"""Render the voxel unit hit kinds to one GIF (no Unity). Usage: python3 tools/art/voxel_demo.py <sprite.png> <out.gif> [yaw]"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
yaw = sys.argv[3] if len(sys.argv) > 3 else "20"
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tmp = tempfile.mkdtemp()
im = Image.open(src).convert("RGBA")
open(os.path.join(tmp, "s.rgba"), "wb").write(im.tobytes())
exe = os.path.join(tmp, "demo.exe")
subprocess.check_call(["mcs", "-langversion:latest", "-nowarn:0414", "-out:" + exe,
                       os.path.join(root, "unity/Assets/Scripts/Render/Voxel/VoxelUnit.cs"),
                       os.path.join(root, "tools/art/VoxelDemo.cs")], stdout=subprocess.DEVNULL)
subprocess.check_call(["mono", exe, os.path.join(tmp, "s.rgba"), str(im.width), str(im.height), tmp, yaw])
kinds = ["Rifle", "MachineGun", "SniperHead", "SniperBody", "Explosion"]
W, H = 220, 200
frames = []
for f in range(48):
    sheet = Image.new("RGB", (W * len(kinds), H + 18), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for i, k in enumerate(kinds):
        fr = Image.frombytes("RGBA", (W, H), open(os.path.join(tmp, "%s_%03d.raw" % (k, f)), "rb").read()).convert("RGB")
        sheet.paste(fr, (i * W, 18))
        d.text((i * W + 6, 3), k, fill=(255, 255, 255))
    frames.append(sheet)
frames[0].save(out, save_all=True, append_images=frames[1:], duration=50, loop=0)
frames[30].save(out.replace(".gif", "-frame30.png"))
print(out)
