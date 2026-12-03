"""Render the voxel unit hit kinds to one GIF (no Unity). Usage: python3 tools/art/voxel_demo.py <sprite.png> <out.gif> [yaw]"""
import glob, os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
yaw = sys.argv[3] if len(sys.argv) > 3 else "20"
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tmp = tempfile.mkdtemp()
im = Image.open(src).convert("RGBA")
open(os.path.join(tmp, "s.rgba"), "wb").write(im.tobytes())
source = os.environ.get("VOXEL_SOURCE", os.path.join(root, "unity/Assets/Scripts/Render/Voxel/VoxelUnit.cs"))
demo = os.path.join(root, "tools/art/VoxelDemo.cs")
if shutil.which("mcs") and shutil.which("mono"):
    exe = os.path.join(tmp, "demo.exe")
    subprocess.check_call(["mcs", "-langversion:latest", "-nowarn:0414", "-out:" + exe, source, os.path.join(root, "unity/Assets/Scripts/Render/Voxel/VoxelRecipe.cs"), demo])
    runner = ["mono", exe]
elif shutil.which("dotnet"):
    import xml.sax.saxutils as xml
    project = os.path.join(tmp, "demo.csproj")
    with open(project, "w", encoding="utf-8") as f:
        f.write('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><OutputType>Exe</OutputType>'
                '<TargetFramework>net10.0</TargetFramework><EnableDefaultCompileItems>false</EnableDefaultCompileItems>'
                '</PropertyGroup><ItemGroup><Compile Include="' + xml.escape(source, {'"': '&quot;'}) + '"/>'
                '<Compile Include="' + xml.escape(os.path.join(root, 'unity/Assets/Scripts/Render/Voxel/VoxelRecipe.cs'), {'"': '&quot;'}) + '"/>'
                '<Compile Include="' + xml.escape(demo, {'"': '&quot;'}) + '"/></ItemGroup></Project>')
    subprocess.check_call(["dotnet", "build", project, "--nologo", "-o", os.path.join(tmp, "bin")])
    runner = ["dotnet", os.path.join(tmp, "bin", "demo.dll")]
else:
    raise SystemExit("Install Mono or the .NET 10 SDK to render the GIF.")
subprocess.check_call(runner + [os.path.join(tmp, "s.rgba"), str(im.width), str(im.height), tmp, yaw] + ([sys.argv[4]] if len(sys.argv) > 4 else []) + ([sys.argv[5]] if len(sys.argv) > 5 else []))
if len(sys.argv) > 5 and sys.argv[5] == "turn":
    frames = [Image.frombytes("RGBA", (220, 200), open(os.path.join(tmp, "turn_%03d.raw" % f), "rb").read()).convert("RGB") for f in range(72)]
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=80, loop=0)
    frames[0].save(out.replace(".gif", "-frame0.png"))
    print(out)
    sys.exit(0)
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
