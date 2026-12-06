// Offline preview of the voxel unit (no Unity): renders each hit kind to raw RGBA frames.
// Build: mcs -out:voxel-demo.exe unity/Assets/Scripts/Render/Voxel/VoxelUnit.cs tools/art/VoxelDemo.cs
// Run:   mono voxel-demo.exe <sprite.rgba> <width> <height> <out dir> [yaw]
// tools/art/voxel_demo.py does the PNG -> raw step and the GIF.
using System;
using System.IO;
using Treeline.Render.Voxel;

static class VoxelDemo
{
    static void Main(string[] a)
    {
        byte[] raw = File.ReadAllBytes(a[0]);
        int w = int.Parse(a[1]), h = int.Parse(a[2]);
        string outDir = a[3];
        float yaw = a.Length > 4 ? float.Parse(a[4]) : 20f;
        var px = new uint[w * h];
        for (int i = 0; i < px.Length; i++)
            px[i] = (uint)(raw[i * 4] | raw[i * 4 + 1] << 8 | raw[i * 4 + 2] << 16 | raw[i * 4 + 3] << 24);
        const int W = 220, H = 200, Fps = 20;
        if (a.Length > 6 && a[6] == "turn")
        {
            var unit = new VoxelUnit(File.ReadAllText(a[5]), 7);
            var pixels = new uint[W * H]; var zbuffer = new float[W * H];
            for (int f = 0; f < 72; f++)
            {
                for (int i = 0; i < pixels.Length; i++) { pixels[i] = 0xFF84B2C4; zbuffer[i] = float.NegativeInfinity; }
                unit.Draw(pixels, zbuffer, W, H, f * 5, 45, 3, 0);
                var bytes = new byte[W * H * 4]; Buffer.BlockCopy(pixels, 0, bytes, 0, bytes.Length);
                File.WriteAllBytes(Path.Combine(outDir, "turn_" + f.ToString("D3") + ".raw"), bytes);
            }
            return;
        }
        foreach (HitKind kind in Enum.GetValues(typeof(HitKind)))
        {
            var u = a.Length > 5 ? new VoxelUnit(File.ReadAllText(a[5]), 7 + (int)kind) : new VoxelUnit(px, w, h, 7 + (int)kind);
            var frame = new uint[W * H]; var depth = new float[W * H];
            for (int f = 0; f < 48; f++)
            {
                if (f == 10) u.Hit(kind, 1);
                u.Step(1f / Fps);
                for (int i = 0; i < frame.Length; i++) { frame[i] = 0xFF84B2C4; depth[i] = float.NegativeInfinity; }
                u.Draw(frame, depth, W, H, yaw, 45, a.Length > 5 ? 3 : 2, f * 0.9f);
                var bytes = new byte[W * H * 4];
                Buffer.BlockCopy(frame, 0, bytes, 0, bytes.Length);
                File.WriteAllBytes(Path.Combine(outDir, kind + "_" + f.ToString("D3") + ".raw"), bytes);
            }
        }
        Console.WriteLine("ok");
    }
}
