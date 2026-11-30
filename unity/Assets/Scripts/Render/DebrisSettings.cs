using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace Treeline.Render
{
    internal sealed class DebrisSettings
    {
        internal struct Part
        {
            public float Mass, Up, Spin, Drag, Bounce, Friction;
        }

        internal readonly Dictionary<string, Part> Parts = new Dictionary<string, Part>();
        internal float Gravity = 30f, BlastSpeed = 14f, ZScale = 1f;
        internal int MaxParts = 120;

        internal static DebrisSettings Load()
        {
            var result = new DebrisSettings();
            string path = Path.Combine(Application.dataPath, "Data");
            try
            {
                foreach (string line in ReadLines(path, "debris"))
                {
                    string[] c = line.Split(',');
                    if (c.Length < 7 || c[0] == "part" || c[0].Length == 0) continue;
                    result.Parts[c[0]] = new Part { Mass = Number(c[1]), Up = Number(c[2]),
                        Spin = Number(c[3]), Drag = Number(c[4]), Bounce = Number(c[5]), Friction = Number(c[6]) };
                }
                foreach (string line in ReadLines(path, "battle_rules"))
                {
                    string[] c = line.Split(',');
                    if (c.Length < 2) continue;
                    switch (c[0])
                    {
                        case "debris_gravity_mps2": result.Gravity = Number(c[1]); break;
                        case "debris_blast_speed_mps": result.BlastSpeed = Number(c[1]); break;
                        case "debris_z_scale": result.ZScale = Number(c[1]); break;
                        case "debris_max_parts": result.MaxParts = Math.Max(1, (int)Number(c[1])); break;
                    }
                }
            }
            catch (Exception e) { Debug.LogError("Debris data: " + e.Message); }
            return result;
        }

        static string[] ReadLines(string path, string name)
        {
            string file = Path.Combine(path, name + ".csv");
            if (File.Exists(file)) return File.ReadAllLines(file);
            TextAsset asset = Resources.Load<TextAsset>("Debris/" + name);
            if (asset == null) throw new FileNotFoundException("Missing debris data: " + name);
            return asset.text.Replace("\r", "").Split('\n');
        }

        static float Number(string value) => float.Parse(value, CultureInfo.InvariantCulture);
    }
}
