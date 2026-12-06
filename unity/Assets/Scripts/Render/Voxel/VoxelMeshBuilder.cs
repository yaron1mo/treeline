using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Treeline.Render.Voxel
{
    /// <summary>Build a cube mesh from the current voxel pieces.</summary>
    public static class VoxelMeshBuilder
    {
        static readonly Vector3Int[] Normals = { Vector3Int.right, Vector3Int.left, Vector3Int.up, Vector3Int.down, new Vector3Int(0,0,1), new Vector3Int(0,0,-1) };
        static readonly Vector3Int[] U = { Vector3Int.up, Vector3Int.up, Vector3Int.right, Vector3Int.right, Vector3Int.right, Vector3Int.right };
        static readonly Vector3Int[] V = { new Vector3Int(0,0,1), new Vector3Int(0,0,1), new Vector3Int(0,0,1), new Vector3Int(0,0,1), Vector3Int.up, Vector3Int.up };
        struct Face
        {
            public uint Color;
            public byte A, B, C, D;
            public float OffsetZ;
            public bool Uniform => A == B && A == C && A == D;
        }

        public static Mesh Build(VoxelUnit unit, float walkPhase = 0)
        {
            if (unit == null) throw new ArgumentNullException(nameof(unit));
            return Build(unit.MeshPieces(walkPhase));
        }

        public static Mesh Build(VoxelMeshPiece[] pieces)
        {
            var vertices = new List<Vector3>();
            var colors = new List<Color32>();
            var triangles = new List<int>();
            foreach (var piece in pieces)
            {
                var occupied = new Dictionary<Vector3Int, VoxelMeshCell>();
                foreach (var cell in piece.Cells) occupied[new Vector3Int(cell.X, cell.Y, cell.Z)] = cell;
                for (int face = 0; face < 6; face++)
                {
                    var n = Normals[face]; var u = U[face]; var v = V[face];
                    var faces = new Dictionary<Vector3Int, Face>();
                    foreach (var cell in occupied)
                    {
                        var pos = cell.Key;
                        if (occupied.ContainsKey(pos + n)) continue;
                        faces.Add(pos, new Face { Color = cell.Value.Color, OffsetZ = cell.Value.OffsetZ,
                            A = Occlusion(occupied, pos, n, -u, -v), B = Occlusion(occupied, pos, n, u, -v),
                            C = Occlusion(occupied, pos, n, u, v), D = Occlusion(occupied, pos, n, -u, v) });
                    }
                    foreach (var entry in occupied)
                    {
                        Vector3Int origin = entry.Key;
                        Face first;
                        if (!faces.TryGetValue(origin, out first)) continue;
                        int width = 1, height = 1;
                        if (first.Uniform)
                        {
                            Face next;
                            while (faces.TryGetValue(origin + u * width, out next) && Match(first, next)) width++;
                            bool valid = true;
                            while (valid)
                            {
                                for (int x = 0; x < width; x++)
                                    if (!faces.TryGetValue(origin + u * x + v * height, out next) || !Match(first, next)) { valid = false; break; }
                                if (valid) height++;
                            }
                        }
                        for (int y = 0; y < height; y++) for (int x = 0; x < width; x++) faces.Remove(origin + u * x + v * y);
                        AddQuad(vertices, colors, triangles, piece, origin, n, u, v, width, height, first);
                    }
                }
            }
            var mesh = new Mesh { name = "Voxel unit", indexFormat = vertices.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            mesh.SetVertices(vertices); mesh.SetColors(colors); mesh.SetTriangles(triangles, 0); mesh.RecalculateBounds();
            return mesh;
        }

        static bool Match(Face a, Face b) { return b.Uniform && a.Color == b.Color && a.A == b.A && a.OffsetZ == b.OffsetZ; }
        static byte Occlusion(Dictionary<Vector3Int,VoxelMeshCell> cells, Vector3Int p, Vector3Int n, Vector3Int u, Vector3Int v)
        {
            bool a = cells.ContainsKey(p+n+u), b = cells.ContainsKey(p+n+v), c = cells.ContainsKey(p+n+u+v);
            return (byte)(a && b ? 3 : (a ? 1 : 0) + (b ? 1 : 0) + (c ? 1 : 0));
        }
        static Vector3 Rotate(float[] r, Vector3 p)
        {
            return new Vector3(r[0]*p.x+r[1]*p.y+r[2]*p.z, r[3]*p.x+r[4]*p.y+r[5]*p.z, r[6]*p.x+r[7]*p.y+r[8]*p.z);
        }
        static void AddQuad(List<Vector3> vertices, List<Color32> colors, List<int> triangles, VoxelMeshPiece piece,
            Vector3Int origin, Vector3Int n, Vector3Int u, Vector3Int v, int width, int height, Face face)
        {
            Vector3 center = (Vector3)origin + (Vector3)n * 0.5f + (Vector3)u * ((width-1)*0.5f) + (Vector3)v * ((height-1)*0.5f) + new Vector3(0, 0, face.OffsetZ);
            Vector3 du = (Vector3)u * (width*0.5f), dv = (Vector3)v * (height*0.5f);
            Vector3[] corners = { center-du-dv, center+du-dv, center+du+dv, center-du+dv };
            byte[] ao = { face.A, face.B, face.C, face.D };
            Vector3 worldNormal = Rotate(piece.Rotation, n);
            float light = 0.68f + 0.25f*Mathf.Max(0, worldNormal.y) + 0.12f*Mathf.Max(0, -worldNormal.x);
            int start = vertices.Count;
            for (int i = 0; i < 4; i++)
            {
                vertices.Add(Rotate(piece.Rotation, corners[i]) + new Vector3(piece.X, piece.Y, piece.Z));
                float shade = light * (1 - ao[i]*0.08f);
                colors.Add(new Color32((byte)Mathf.Clamp((face.Color & 255)*shade, 0, 255),
                    (byte)Mathf.Clamp(((face.Color >> 8) & 255)*shade, 0, 255),
                    (byte)Mathf.Clamp(((face.Color >> 16) & 255)*shade, 0, 255), 255));
            }
            bool reverse = Vector3.Dot(Vector3.Cross(u, v), n) < 0;
            int[] order = reverse ? new[] { 0, 2, 1, 0, 3, 2 } : new[] { 0, 1, 2, 0, 2, 3 };
            foreach (int i in order) triangles.Add(start+i);
        }
    }
}
