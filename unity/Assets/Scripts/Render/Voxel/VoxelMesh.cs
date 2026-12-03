using System.Collections.Generic;
using UnityEngine;

namespace Treeline.Render.Voxel
{
    /// <summary>Builds a mesh from the exposed faces of one voxel piece.</summary>
    public static class VoxelMesh
    {
        struct Cell
        {
            public uint Color;
            public bool Present;
        }

        public static Mesh Build(VoxelUnit.PieceData piece)
        {
            var cells = new Dictionary<Vector3Int, uint>();
            Vector3 offset = Vector3.zero;
            if (piece.Voxels.Length > 0)
            {
                var first = piece.Voxels[0];
                offset = new Vector3(first.X - Mathf.Round(first.X), first.Y - Mathf.Round(first.Y), first.Z - Mathf.Round(first.Z));
            }
            foreach (var v in piece.Voxels)
                cells[new Vector3Int(Mathf.RoundToInt(v.X - offset.x), Mathf.RoundToInt(v.Y - offset.y), Mathf.RoundToInt(v.Z - offset.z))] = v.Color;
            var vertices = new List<Vector3>();
            var normals = new List<Vector3>();
            var colors = new List<Color32>();
            var triangles = new List<int>();
            if (cells.Count == 0) return new Mesh();
            var min = new Vector3Int(int.MaxValue, int.MaxValue, int.MaxValue);
            var max = new Vector3Int(int.MinValue, int.MinValue, int.MinValue);
            foreach (var p in cells.Keys) { min = Vector3Int.Min(min, p); max = Vector3Int.Max(max, p); }
            for (int axis = 0; axis < 3; axis++)
            {
                int u = (axis + 1) % 3, v = (axis + 2) % 3;
                int width = max[u] - min[u] + 1, height = max[v] - min[v] + 1;
                foreach (int side in new[] { -1, 1 })
                    for (int slice = min[axis]; slice <= max[axis]; slice++)
                    {
                        var mask = new Cell[width * height];
                        for (int y = 0; y < height; y++) for (int x = 0; x < width; x++)
                        {
                            var p = Vector3Int.zero; p[axis] = slice; p[u] = min[u] + x; p[v] = min[v] + y;
                            var neighbour = p; neighbour[axis] += side;
                            if (cells.TryGetValue(p, out uint color) && !cells.ContainsKey(neighbour))
                                mask[y * width + x] = new Cell { Color = color, Present = true };
                        }
                        for (int y = 0; y < height; y++) for (int x = 0; x < width; x++)
                        {
                            var cell = mask[y * width + x]; if (!cell.Present) continue;
                            int w = 1, h = 1;
                            while (x + w < width && mask[y * width + x + w].Present && mask[y * width + x + w].Color == cell.Color) w++;
                            bool extend = true;
                            while (y + h < height && extend)
                            {
                                for (int k = 0; k < w; k++) if (!mask[(y + h) * width + x + k].Present || mask[(y + h) * width + x + k].Color != cell.Color) { extend = false; break; }
                                if (extend) h++;
                            }
                            for (int dy = 0; dy < h; dy++) for (int dx = 0; dx < w; dx++) mask[(y + dy) * width + x + dx].Present = false;
                            Vector3 origin = offset; origin[axis] += slice + side * 0.5f; origin[u] += min[u] + x - 0.5f; origin[v] += min[v] + y - 0.5f;
                            Vector3 du = Vector3.zero, dv = Vector3.zero, normal = Vector3.zero;
                            du[u] = w; dv[v] = h; normal[axis] = side;
                            int start = vertices.Count;
                            vertices.Add(origin); vertices.Add(origin + du); vertices.Add(origin + du + dv); vertices.Add(origin + dv);
                            for (int k = 0; k < 4; k++) { normals.Add(normal); colors.Add(new Color32((byte)cell.Color, (byte)(cell.Color >> 8), (byte)(cell.Color >> 16), (byte)(cell.Color >> 24))); }
                            if (side > 0) { triangles.Add(start); triangles.Add(start + 1); triangles.Add(start + 2); triangles.Add(start); triangles.Add(start + 2); triangles.Add(start + 3); }
                            else { triangles.Add(start); triangles.Add(start + 2); triangles.Add(start + 1); triangles.Add(start); triangles.Add(start + 3); triangles.Add(start + 2); }
                        }
                    }
            }
            var mesh = new Mesh();
            if (vertices.Count > 65535) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.SetVertices(vertices); mesh.SetNormals(normals); mesh.SetColors(colors); mesh.SetTriangles(triangles, 0); mesh.RecalculateBounds();
            return mesh;
        }
    }
}
