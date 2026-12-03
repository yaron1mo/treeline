using System;
using System.Collections.Generic;
using System.Globalization;

namespace Treeline.Render.Voxel
{
    // Coordinates and sizes are in voxels. Rotation is in degrees, in X, Y, Z order.
    public sealed class RecipeShape
    {
        public string shape, part, material;
        public float[] position, size, rotation;
        public float shell;
        public bool openBottom;
    }

    public struct RecipeVoxel
    {
        public int X, Y, Z;
        public string Part, Material;
    }

    public static class VoxelRecipe
    {
        public static List<RecipeShape> Parse(string json)
        {
            var root = new JsonReader(json).Read() as Dictionary<string, object>;
            if (root == null || !root.ContainsKey("shapes")) throw new FormatException("Recipe needs shapes.");
            var items = root["shapes"] as List<object>;
            if (items == null) throw new FormatException("Shapes must be an array.");
            var shapes = new List<RecipeShape>();
            foreach (object item in items)
            {
                var d = item as Dictionary<string, object>;
                if (d == null) throw new FormatException("Shape must be an object.");
                var s = new RecipeShape { shape = Str(d, "shape"), part = Str(d, "part"), material = Str(d, "material"),
                    position = Vec(d, "position", null), size = Vec(d, "size", null), rotation = Vec(d, "rotation", new float[3]),
                    shell = d.ContainsKey("shell") ? Convert.ToSingle(d["shell"], CultureInfo.InvariantCulture) : 0,
                    openBottom = d.ContainsKey("openBottom") && Convert.ToBoolean(d["openBottom"]) };
                if (s.shell < 0 || s.size[0] <= 0 || s.size[1] <= 0 || s.size[2] <= 0) throw new FormatException("Invalid shape size or shell.");
                if (s.shape != "sphere" && s.shape != "ellipsoid" && s.shape != "capsule" && s.shape != "box" && s.shape != "cylinder") throw new FormatException("Unknown shape: " + s.shape);
                shapes.Add(s);
            }
            return shapes;
        }
        static string Str(Dictionary<string, object> d, string key)
        {
            object value;
            if (!d.TryGetValue(key, out value) || !(value is string) || ((string)value).Length == 0) throw new FormatException("Missing " + key);
            return (string)value;
        }
        static float[] Vec(Dictionary<string, object> d, string key, float[] fallback)
        {
            object value;
            if (!d.TryGetValue(key, out value)) { if (fallback != null) return fallback; throw new FormatException("Missing " + key); }
            var a = value as List<object>;
            if (a == null || a.Count != 3) throw new FormatException(key + " needs 3 values.");
            return new[] { Convert.ToSingle(a[0], CultureInfo.InvariantCulture), Convert.ToSingle(a[1], CultureInfo.InvariantCulture), Convert.ToSingle(a[2], CultureInfo.InvariantCulture) };
        }
        public static List<RecipeVoxel> Rasterize(IList<RecipeShape> shapes)
        {
            var voxels = new Dictionary<string, RecipeVoxel>();
            foreach (var s in shapes)
            {
                float radius = (float)Math.Sqrt(s.size[0] * s.size[0] + s.size[1] * s.size[1] + s.size[2] * s.size[2]) * 0.5f;
                for (int x = (int)Math.Floor(s.position[0] - radius); x <= (int)Math.Ceiling(s.position[0] + radius); x++)
                for (int y = (int)Math.Floor(s.position[1] - radius); y <= (int)Math.Ceiling(s.position[1] + radius); y++)
                for (int z = (int)Math.Floor(s.position[2] - radius); z <= (int)Math.Ceiling(s.position[2] + radius); z++)
                {
                    float a = x + 0.5f - s.position[0], b = y + 0.5f - s.position[1], c = z + 0.5f - s.position[2];
                    Rotate(ref a, ref b, ref c, s.rotation);
                    if (!Contains(s.shape, a, b, c, s.size)) continue;
                    if (s.shell > 0)
                    {
                        var inner = new[] { s.size[0] - 2*s.shell, s.size[1] - 2*s.shell, s.size[2] - 2*s.shell };
                        if (s.openBottom) { inner[1] = s.size[1] - s.shell; b += s.shell * 0.5f; }
                        if (inner[0] > 0 && inner[1] > 0 && inner[2] > 0 && Contains(s.shape, a, b, c, inner)) continue;
                    }
                    string key = x + "," + y + "," + z;
                    voxels[key] = new RecipeVoxel { X = x, Y = y, Z = z, Part = s.part, Material = s.material };
                }
            }
            return new List<RecipeVoxel>(voxels.Values);
        }
        static bool Contains(string shape, float x, float y, float z, float[] size)
        {
            float rx = size[0] * 0.5f, ry = size[1] * 0.5f, rz = size[2] * 0.5f;
            if (shape == "box") return Math.Abs(x) <= rx && Math.Abs(y) <= ry && Math.Abs(z) <= rz;
            if (shape == "cylinder") return Math.Abs(y) <= ry && x*x/(rx*rx) + z*z/(rz*rz) <= 1;
            if (shape == "capsule") { float cap = Math.Min(ry, Math.Min(rx, rz)); y = Math.Max(0, Math.Abs(y) - (ry-cap)); return x*x/(rx*rx) + y*y/(cap*cap) + z*z/(rz*rz) <= 1; }
            return x*x/(rx*rx) + y*y/(ry*ry) + z*z/(rz*rz) <= 1;
        }
        static void Rotate(ref float x, ref float y, ref float z, float[] r)
        {
            // Apply the inverse rotation in reverse order.
            for (int axis = 2; axis >= 0; axis--)
            {
                double angle = -r[axis] * Math.PI / 180; float c = (float)Math.Cos(angle), s = (float)Math.Sin(angle), a;
                if (axis == 0) { a = y*c-z*s; z = y*s+z*c; y = a; }
                else if (axis == 1) { a = x*c+z*s; z = -x*s+z*c; x = a; }
                else { a = x*c-y*s; y = x*s+y*c; x = a; }
            }
        }

        sealed class JsonReader
        {
            readonly string text; int i;
            public JsonReader(string text) { this.text = text; }
            void Space() { while (i < text.Length && char.IsWhiteSpace(text[i])) i++; }
            char Take() { if (i >= text.Length) throw new FormatException("Unexpected end of JSON."); return text[i++]; }
            public object Read() { object v = Value(); Space(); if (i != text.Length) throw new FormatException("Extra JSON."); return v; }
            object Value()
            {
                Space(); char c = Take();
                if (c == '{') { var d = new Dictionary<string, object>(); Space(); if (i < text.Length && text[i] == '}') { i++; return d; } do { Space(); if (Take() != '"') throw new FormatException("Expected key."); string k = String(); Space(); if (Take() != ':') throw new FormatException("Expected colon."); d.Add(k, Value()); Space(); c = Take(); } while (c == ','); if (c != '}') throw new FormatException("Expected object end."); return d; }
                if (c == '[') { var a = new List<object>(); Space(); if (i < text.Length && text[i] == ']') { i++; return a; } do { a.Add(Value()); Space(); c = Take(); } while (c == ','); if (c != ']') throw new FormatException("Expected array end."); return a; }
                if (c == '"') return String();
                int start = --i; while (i < text.Length && !char.IsWhiteSpace(text[i]) && ",]}".IndexOf(text[i]) < 0) i++;
                string token = text.Substring(start, i-start); if (token == "true") return true; if (token == "false") return false; if (token == "null") return null;
                double n; if (!double.TryParse(token, NumberStyles.Float, CultureInfo.InvariantCulture, out n)) throw new FormatException("Invalid JSON value."); return n;
            }
            string String()
            {
                var s = new System.Text.StringBuilder();
                while (true) { char c = Take(); if (c == '"') return s.ToString(); if (c == '\\') { c = Take(); if (c == 'u') { if (i+4 > text.Length) throw new FormatException("Invalid escape."); c = (char)int.Parse(text.Substring(i,4), NumberStyles.HexNumber); i += 4; } else if (c == 'n') c = '\n'; else if (c == 'r') c = '\r'; else if (c == 't') c = '\t'; else if (c == 'b') c = '\b'; else if (c == 'f') c = '\f'; else if (c != '"' && c != '\\' && c != '/') throw new FormatException("Invalid escape."); } s.Append(c); }
            }
        }
    }
}
