using System;
using System.Collections.Generic;

namespace Treeline.Render.Voxel
{
    /// <summary>How a unit was hit. Each kind breaks the voxel body in its own way.</summary>
    public enum HitKind { Rifle, MachineGun, SniperHead, SniperBody, Explosion }

    /// <summary>Body parts. A hit on one part does not destroy the others (the helmet and the weapon stay whole).</summary>
    public enum Part : byte { Body, Head, Helmet, Weapon, LegLeft, LegRight }

    public struct VoxelMeshCell
    {
        public int X, Y, Z;
        public uint Color;
        public float OffsetZ;
    }

    public sealed class VoxelMeshPiece
    {
        public VoxelMeshCell[] Cells;
        public float[] Rotation;
        public float X, Y, Z;
    }

    /// <summary>
    /// A destructible voxel unit built from one approved sprite (prototype, Yaroslav 2026-12-02).
    /// Pure C# (no UnityEngine): the Unity editor preview and the offline GIF tool use the same code.
    /// Units: 1 voxel = 1 sprite pixel; y is up, z points to the viewer, the feet are at y = 0.
    /// </summary>
    public sealed class VoxelUnit
    {
        public const float Gravity = 294f;            // 9.8 m/s² at 30 voxels per metre (body 54 voxels ≈ 1.8 m)
        const uint Goo = 0xFF608C76, GooDark = 0xFF4A6A5A;   // grey-green zombie goo (ABGR), no red blood

        struct Vox { public float X, Y, Z; public uint Color; public Part Part; public float Nx, Ny, Nz; }

        sealed class Piece
        {
            public readonly List<Vox> V = new List<Vox>();
            public float Px, Py, Pz, Vx, Vy, Vz;          // position of the local origin, velocity
            public float[] R = { 1, 0, 0, 0, 1, 0, 0, 0, 1 };
            public float Ax, Ay, Az, Spin;                // spin axis (unit) and rate (rad/s)
            public bool Hinge, Settled, Walks;           // Hinge: falls around its own origin on the ground
            public float HingeAngle, HingeRate, HingeAx = 1, HingeAz;
            public Piece AttachedTo;                       // moves with the parent until it is released
            public float ReleaseAt = -1;
        }

        struct Particle { public float X, Y, Z, Vx, Vy, Vz; public uint Color; public bool Down; }

        readonly List<Piece> pieces = new List<Piece>();
        readonly List<Particle> particles = new List<Particle>();
        readonly Random rng;
        readonly bool defender;
        Piece body;
        float time, hitTime = -1;
        public bool Dead => hitTime >= 0;

        /// <param name="rgba">Sprite pixels, row 0 at the top, 0xAABBGGRR per pixel.</param>
        public VoxelUnit(uint[] rgba, int width, int height, int seed = 1, bool defender = false)
        {
            this.defender = defender;
            rng = new Random(seed);
            body = new Piece { Walks = true };
            var helmet = new Piece { AttachedTo = body };
            var weapon = new Piece { AttachedTo = body };
            pieces.Add(body); pieces.Add(helmet); pieces.Add(weapon);

            int ground = -1, top = height, cx = width / 2;
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++)
                    if (A(rgba[y * width + x]) > 127) { ground = Math.Max(ground, y); top = Math.Min(top, y); }
            float h = ground - top + 1;

            // Weapon: grey metal pixels in the hands area and the dark outline pixels touching them.
            var isWeapon = new bool[width * height];
            for (int y = top; y <= ground; y++)
                for (int x = 0; x < width; x++)
                {
                    float rel = (ground - y) / h;
                    if (rel < 0.18f || rel > 0.55f) continue;
                    if (IsMetal(rgba[y * width + x])) isWeapon[y * width + x] = true;
                }
            var grown = (bool[])isWeapon.Clone();
            for (int y = 1; y < height - 1; y++)
                for (int x = 1; x < width - 1; x++)
                    if (!isWeapon[y * width + x] && IsDark(rgba[y * width + x]))
                        for (int d = 0; d < 4 && !grown[y * width + x]; d++)
                            if (isWeapon[(y + (d == 0 ? 1 : d == 1 ? -1 : 0)) * width + x + (d == 2 ? 1 : d == 3 ? -1 : 0)]) grown[y * width + x] = true;

            for (int y = top; y <= ground; y++)
            {
                int left = -1, right = -1;
                for (int x = 0; x < width; x++) if (A(rgba[y * width + x]) > 127) { if (left < 0) left = x; right = x; }
                if (left < 0) continue;
                float rel = (ground - y) / h;                    // 0 = feet, 1 = top of the helmet
                bool helmetRow = rel > 0.55f, headRow = rel > 0.42f && rel <= 0.55f, legRow = rel < 0.17f;
                float mid = (left + right) * 0.5f, half = (right - left) * 0.5f + 0.5f;
                // Round cross-section: a dome for the helmet, a fat ellipse for the body.
                float depthK = helmetRow ? 0.95f : headRow ? 0.7f : legRow ? 0.55f : 0.75f;
                if (helmetRow) depthK *= (float)Math.Sqrt(Math.Max(0.15, 1 - Math.Pow((rel - 0.55f) / 0.45f, 2) * 0.55));
                for (int x = left; x <= right; x++)
                {
                    uint c = rgba[y * width + x];
                    if (A(c) < 128) continue;
                    float t = (x - mid) / half;
                    int zHalf = Math.Max(1, (int)Math.Round(Math.Sqrt(Math.Max(0, 1 - t * t)) * half * depthK));
                    bool weaponPx = grown[y * width + x];
                    Part part = weaponPx ? Part.Weapon
                        : helmetRow && !IsPink(c) ? Part.Helmet
                        : helmetRow || headRow ? Part.Head
                        : legRow ? (x < cx ? Part.LegLeft : Part.LegRight)
                        : Part.Body;
                    int zMin = weaponPx ? zHalf - 2 : -zHalf, zMax = zHalf;
                    for (int z = zMin; z <= zMax; z++)
                    {
                        bool front = z == zMax, back = z == zMin;
                        uint col = front ? c : back ? Shade(c, 0.6f) : Inside(part, x - cx, ground - y, z, h);
                        var v = new Vox { X = x - cx, Y = ground - y, Z = weaponPx ? z + 3 : z, Color = col, Part = part };
                        (part == Part.Helmet ? helmet : part == Part.Weapon ? weapon : body).V.Add(v);
                    }
                }
            }
            HollowHelmet(helmet, body);
            foreach (var p in pieces) Normals(p);
        }

        /// <summary>Create a unit from a shape recipe.</summary>
        public VoxelUnit(string recipe, int seed = 1, bool defender = false)
        {
            this.defender = defender;
            rng = new Random(seed);
            body = new Piece { Walks = true };
            var helmet = new Piece { AttachedTo = body };
            var weapon = new Piece { AttachedTo = body };
            pieces.Add(body); pieces.Add(helmet); pieces.Add(weapon);
            var shapes = VoxelRecipe.Parse(recipe);
            var outerShapes = new List<RecipeShape>();
            var boneShapes = new List<RecipeShape>();
            foreach (var shape in shapes) (shape.material == "bone" ? boneShapes : outerShapes).Add(shape);
            var voxels = VoxelRecipe.Rasterize(outerShapes);
            var occupied = new HashSet<long>();
            foreach (var v in voxels)
                if (RecipePart(v.Part) != Part.Helmet && RecipePart(v.Part) != Part.Weapon)
                    occupied.Add(Key(v.X, v.Y, v.Z));
            var bones = new HashSet<long>();
            foreach (var v in VoxelRecipe.Rasterize(boneShapes)) bones.Add(Key(v.X, v.Y, v.Z));
            foreach (var v in voxels)
            {
                Part part = RecipePart(v.Part);
                bool surface = !occupied.Contains(Key(v.X+1,v.Y,v.Z)) || !occupied.Contains(Key(v.X-1,v.Y,v.Z)) ||
                    !occupied.Contains(Key(v.X,v.Y+1,v.Z)) || !occupied.Contains(Key(v.X,v.Y-1,v.Z)) ||
                    !occupied.Contains(Key(v.X,v.Y,v.Z+1)) || !occupied.Contains(Key(v.X,v.Y,v.Z-1));
                bool underSurface = !occupied.Contains(Key(v.X+2,v.Y,v.Z)) || !occupied.Contains(Key(v.X-2,v.Y,v.Z)) ||
                    !occupied.Contains(Key(v.X,v.Y+2,v.Z)) || !occupied.Contains(Key(v.X,v.Y-2,v.Z)) ||
                    !occupied.Contains(Key(v.X,v.Y,v.Z+2)) || !occupied.Contains(Key(v.X,v.Y,v.Z-2));
                bool deep = occupied.Contains(Key(v.X+3,v.Y,v.Z)) && occupied.Contains(Key(v.X-3,v.Y,v.Z)) &&
                    occupied.Contains(Key(v.X,v.Y+3,v.Z)) && occupied.Contains(Key(v.X,v.Y-3,v.Z)) &&
                    occupied.Contains(Key(v.X,v.Y,v.Z+3)) && occupied.Contains(Key(v.X,v.Y,v.Z-3));
                if (!defender && part != Part.Helmet && part != Part.Weapon && !surface && !underSurface && deep &&
                    !bones.Contains(Key(v.X, v.Y, v.Z)) && IsCavity(v.X, v.Y, v.Z)) continue;
                uint color = surface || part == Part.Helmet || part == Part.Weapon || defender
                    ? RecipeColor(v.Material, v.X, v.Y, v.Z)
                    : underSurface && v.Material != "skin" ? RecipeColor("skin", v.X, v.Y, v.Z)
                    : bones.Contains(Key(v.X, v.Y, v.Z)) ? 0xFFB7C4C5 : FleshColor(v.X, v.Y, v.Z);
                var voxel = new Vox { X = v.X, Y = v.Y, Z = v.Z, Part = part, Color = color };
                (part == Part.Helmet ? helmet : part == Part.Weapon ? weapon : body).V.Add(voxel);
            }
            foreach (var piece in pieces) Normals(piece);
        }

        static bool IsCavity(int x, int y, int z)
        {
            unchecked
            {
                int hash = (x >> 1) * 73856093 ^ (y >> 1) * 19349663 ^ (z >> 1) * 83492791;
                hash ^= hash >> 13; hash *= 1274126177;
                return (hash & 63) == 0;
            }
        }

        static Part RecipePart(string name)
        {
            switch (name)
            {
                case "head": case "ear": case "snout": return Part.Head;
                case "helmet": return Part.Helmet;
                case "weapon": return Part.Weapon;
                case "leg_l": return Part.LegLeft;
                case "leg_r": return Part.LegRight;
                default: return Part.Body;
            }
        }

        static uint FleshColor(int x, int y, int z)
        {
            unchecked
            {
                int hash = (x / 2) * 73856093 ^ (y / 2) * 19349663 ^ (z / 2) * 83492791;
                hash ^= hash >> 13; hash *= 1274126177;
                switch (hash & 15)
                {
                    case 0: return 0xFF222D29;
                    case 1: case 2: return 0xFF657D81;
                    case 3: case 4: case 5: return 0xFF607D6D;
                    default: return 0xFF40574B;
                }
            }
        }

        static uint RecipeColor(string material, int x, int y, int z)
        {
            uint color;
            switch (material)
            {
                case "skin": color = 0xFF8790D0; break;
                case "helmet": color = 0xFF687378; break;
                case "vest": color = 0xFF60758B; break;
                case "weapon": color = 0xFF353635; break;
                case "camo": color = 0xFF4B5B70; break;
                case "boot": color = 0xFF343E49; break;
                case "dark": color = 0xFF282D32; break;
                default: throw new FormatException("Unknown material: " + material);
            }
            unchecked
            {
                int hash = (x >> 2) * 73856093 ^ (y >> 2) * 19349663 ^ (z >> 2) * 83492791;
                hash ^= hash >> 13; hash *= 1274126177;
                if (material == "helmet" && (hash & 7) < 2) color = 0xFF94A8BB;
                float shade = material == "camo" ? (hash & 3) == 0 ? 0.70f : (hash & 3) == 1 ? 1.18f : 1f : 0.95f + (hash & 3) * 0.025f;
                return Shade(color, shade);
            }
        }

        // ---------- hits ----------

        /// <summary>Hit the unit. dirX is the shot direction on the field (+1: the shot travels to +x).</summary>
        public void Hit(HitKind kind, float dirX)
        {
            if (Dead || defender) return;
            hitTime = time;
            float s = Math.Sign(dirX == 0 ? 1 : dirX);
            float chest = Height(body) * 0.45f;
            var weapon = pieces[2]; var helmet = pieces[1];
            switch (kind)
            {
                case HitKind.Rifle:
                    Hole(body, -s * 4, chest, 6, 2.0f, 6, s);
                    Fall(body, s, 0.10f);
                    Release(weapon, 0.12f, s * 25, 30, 10, 6);
                    Release(helmet, 0.55f, s * 30, 40, -20, 5);     // slips off when the body hits the ground
                    break;
                case HitKind.MachineGun:
                    for (int i = 0; i < 4; i++) Hole(body, -s * 6 + i * 3 * s, chest - 6 + i * 4, 6, 1.8f, 5, s);
                    Fall(body, s, 0.18f);
                    Release(weapon, 0.10f, s * 40, 50, 20, 9);
                    Release(helmet, 0.45f, s * 40, 60, -30, 7);
                    break;
                case HitKind.SniperHead:
                    // The head comes apart; the helmet stays whole and flies off spinning.
                    float skullMin = float.MaxValue, skullMax = float.MinValue;
                    foreach (var v in body.V)
                        if (v.Part == Part.Head && v.Color == 0xFFB7C4C5)
                        { skullMin = Math.Min(skullMin, v.Y); skullMax = Math.Max(skullMax, v.Y); }
                    float jawTop = skullMin + (skullMax - skullMin) * 0.35f;
                    Burst(body, v => v.Part == Part.Head && !(v.Color == 0xFFB7C4C5 && v.Y <= jawTop), s, 80, 0.22f);
                    Release(helmet, 0.0f, s * 70, 150, -20, 12);
                    Fall(body, -s, 0.35f);                          // stands a moment, then drops forward
                    Release(weapon, 0.30f, -s * 20, 20, 30, 5);
                    break;
                case HitKind.SniperBody:
                    Tunnel(body, chest + 2, Math.Min(6.5f, Height(body) * 0.10f), s);
                    Fall(body, s, 0.05f);
                    Release(weapon, 0.06f, s * 60, 60, 10, 10);
                    Release(helmet, 0.35f, s * 50, 70, -20, 8);
                    break;
                case HitKind.Explosion:
                    Explode(s);
                    Release(helmet, 0.0f, s * 60 + Rnd(-20, 20), 220, Rnd(-20, 20), 14);
                    Release(weapon, 0.0f, -s * 40 + Rnd(-20, 20), 160, Rnd(-20, 20), 11);
                    break;
            }
        }

        void Fall(Piece p, float side, float delay)
        {
            p.Walks = false; p.Hinge = true; p.HingeAx = 0; p.HingeAz = 1; p.HingeRate = 0;
            p.HingeAngle = 0; p.ReleaseAt = time + delay; p.Ax = -side;  // Ax keeps the fall side
        }

        void Release(Piece p, float delay, float vx, float vy, float vz, float spin)
        {
            p.ReleaseAt = time + delay; p.Vx = vx; p.Vy = vy; p.Vz = vz;
            p.Spin = spin; p.Ax = Rnd(-1, 1); p.Ay = Rnd(-0.3f, 0.3f); p.Az = 1; Norm(ref p.Ax, ref p.Ay, ref p.Az);
        }

        /// <summary>A bullet hole: removes a small ball of voxels, sprays goo out of the exit side.</summary>
        void Hole(Piece p, float x, float y, float z, float r, int goo, float s)
        {
            int removed = p.V.RemoveAll(v => Sq(v.X - x) + Sq(v.Y - y) + Sq((v.Z - z) * 0.35f) <= r * r && v.Part != Part.Weapon);
            for (int i = 0; i < goo + removed / 6; i++)
                Spray(x + s * 3, y, Rnd(-3, 3), s * Rnd(30, 70), Rnd(10, 50), Rnd(-15, 15), i % 3 == 0 ? GooDark : Goo);
            Normals(p);
        }

        /// <summary>A sniper round through the body: a wide tunnel along the shot.</summary>
        void Tunnel(Piece p, float y, float r, float s)
        {
            var gone = p.V.FindAll(v => Sq(v.Y - y) + Sq(v.Z) <= r * r && Math.Abs(v.X) < 14 && v.Part == Part.Body);
            p.V.RemoveAll(v => Sq(v.Y - y) + Sq(v.Z) <= r * r && Math.Abs(v.X) < 14 && v.Part == Part.Body);
            for (int i = 0; i < gone.Count; i += 6)
            {
                var v = gone[i];
                Spray(v.X, v.Y, v.Z, s * Rnd(50, 120), Rnd(0, 70), Rnd(-25, 25), i % 2 == 0 ? Goo : v.Color);
            }
            Normals(p);
        }

        /// <summary>Remove the matching voxels and throw them as small chunks.</summary>
        void Burst(Piece p, Predicate<Vox> match, float s, float speed, float keep)
        {
            var gone = p.V.FindAll(match);
            p.V.RemoveAll(match);
            for (int i = 0; i < gone.Count; i++)
            {
                if (rng.NextDouble() > keep) continue;
                var v = gone[i];
                Spray(v.X, v.Y, v.Z, s * Rnd(speed * 0.3f, speed) + v.X * 4, Rnd(30, speed), Rnd(-60, 60) + v.Z * 4,
                    rng.NextDouble() < 0.35 ? Goo : v.Color);
            }
            Normals(p);
        }

        /// <summary>A blast cuts the body along a jagged line: the legs stay, the upper body flies as 1-2 chunks.</summary>
        void Explode(float s)
        {
            float cut = Height(body) * Rnd(0.28f, 0.42f);
            ThrowBone(s);
            Func<Vox, float> edge = v => cut + 3f * (float)Math.Sin(v.X * 0.45f + v.Z * 0.36f) + 2f * (float)Math.Sin(v.X * 1.3f - v.Z * 0.8f) + s * v.X * 0.25f;
            var upper = new Piece(); var upper2 = new Piece();
            bool split = rng.NextDouble() < 0.6;
            var keep = new List<Vox>();
            foreach (var v in body.V)
            {
                float e = edge(v);
                if (Math.Abs(v.Y - e) < 1.6f && rng.NextDouble() < 0.55)
                {
                    if (rng.NextDouble() < 0.22) Spray(v.X, v.Y, v.Z, Rnd(-70, 70), Rnd(40, 150), Rnd(-50, 50), rng.NextDouble() < 0.5 ? Goo : v.Color);
                    continue;
                }
                if (v.Y < e) { keep.Add(v); continue; }
                (split && v.X * s > 2 + 3 * Math.Sin(v.Y * 0.45f + v.Z * 0.6f) ? upper2 : upper).V.Add(v);
            }
            body.V.Clear(); body.V.AddRange(keep);
            Fall(body, s, 0.25f);
            foreach (var u in new[] { upper, upper2 })
            {
                if (u.V.Count == 0) continue;
                Recentre(u);
                u.Vx = s * Rnd(50, 100) + Rnd(-20, 20); u.Vy = Rnd(130, 200); u.Vz = Rnd(-25, 25);
                u.Spin = Rnd(6, 12); u.Ax = Rnd(-1, 1); u.Ay = Rnd(-1, 1); u.Az = 1; Norm(ref u.Ax, ref u.Ay, ref u.Az);
                u.ReleaseAt = 0; Normals(u); pieces.Add(u);
            }
            for (int i = 0; i < 20; i++) Spray(Rnd(-8, 8), cut, Rnd(-6, 6), Rnd(-80, 80), Rnd(60, 170), Rnd(-50, 50), i % 2 == 0 ? Goo : GooDark);
            Normals(body);
        }

        // A leg bone leaves the body as one rigid piece.
        void ThrowBone(float s)
        {
            var bone = new Piece();
            Predicate<Vox> legBone = v => v.Color == 0xFFB7C4C5 && v.Part == Part.LegLeft;
            bone.V.AddRange(body.V.FindAll(legBone));
            if (bone.V.Count == 0) return;
            body.V.RemoveAll(legBone);
            Recentre(bone);
            bone.Vx = s * Rnd(45, 90); bone.Vy = Rnd(120, 180); bone.Vz = Rnd(-30, 30);
            bone.Spin = Rnd(5, 10); bone.Ax = 0; bone.Ay = 0; bone.Az = 1;
            bone.ReleaseAt = 0; Normals(bone); pieces.Add(bone);
        }

        // ---------- simulation ----------

        public void Step(float dt)
        {
            time += dt;
            foreach (var p in pieces)
            {
                if (p.Settled) continue;
                if (p.AttachedTo != null)
                {
                    if (p.ReleaseAt >= 0 && time >= p.ReleaseAt)
                    {
                        // Take over the parent's transform, keep the throw velocity set by Release.
                        var par = p.AttachedTo;
                        p.R = (float[])par.R.Clone(); p.Px = par.Px; p.Py = par.Py; p.Pz = par.Pz;
                        Recentre(p); p.AttachedTo = null;
                    }
                    continue;
                }
                if (p.Hinge)
                {
                    if (time < p.ReleaseAt) continue;
                    // Topple around the feet like a falling plank; a small bounce at the end.
                    p.HingeRate += (9f * (float)Math.Sin(p.HingeAngle + 0.15f)) * dt;
                    p.HingeAngle += p.HingeRate * dt;
                    if (p.HingeAngle >= 1.52f) { p.HingeAngle = 1.52f; p.HingeRate *= -0.18f; if (Math.Abs(p.HingeRate) < 0.3f) p.Settled = true; }
                    p.R = Rot(0, 0, 1, p.Ax * p.HingeAngle);
                    continue;
                }
                if (p.ReleaseAt < 0 || time < p.ReleaseAt) continue;
                p.Vy -= Gravity * dt;
                p.Px += p.Vx * dt; p.Py += p.Vy * dt; p.Pz += p.Vz * dt;
                p.R = Mul(Rot(p.Ax, p.Ay, p.Az, p.Spin * dt), p.R);
                float low = LowestY(p);
                if (low < 0)
                {
                    p.Py -= low;
                    if (p.Vy < 0) p.Vy = -p.Vy * 0.28f;
                    p.Vx *= 0.55f; p.Vz *= 0.55f; p.Spin *= 0.45f;
                    if (Math.Abs(p.Vy) < 18 && Math.Abs(p.Vx) + Math.Abs(p.Vz) < 20) p.Settled = true;
                }
            }
            for (int i = 0; i < particles.Count; i++)
            {
                var q = particles[i];
                if (q.Down) continue;
                q.Vy -= Gravity * dt; q.X += q.Vx * dt; q.Y += q.Vy * dt; q.Z += q.Vz * dt;
                if (q.Y <= 0) { q.Y = 0; q.Down = true; }     // goo stays on the ground
                particles[i] = q;
            }
        }

        // ---------- drawing ----------

        /// <summary>Copy the current pieces for the Unity mesh renderer.</summary>
        public VoxelMeshPiece[] MeshPieces(float walkPhase = 0)
        {
            var result = new VoxelMeshPiece[pieces.Count];
            for (int i = 0; i < pieces.Count; i++)
            {
                var piece = pieces[i];
                var transform = piece.AttachedTo ?? piece;
                var cells = new VoxelMeshCell[piece.V.Count];
                float swing = Dead ? 0 : (float)Math.Sin(walkPhase) * 3f;
                float ox = cells.Length == 0 ? 0 : piece.V[0].X - (float)Math.Round(piece.V[0].X);
                float oy = cells.Length == 0 ? 0 : piece.V[0].Y - (float)Math.Round(piece.V[0].Y);
                float oz = cells.Length == 0 ? 0 : piece.V[0].Z - (float)Math.Round(piece.V[0].Z);
                for (int j = 0; j < cells.Length; j++)
                {
                    var v = piece.V[j];
                    cells[j] = new VoxelMeshCell { X = (int)Math.Round(v.X - ox), Y = (int)Math.Round(v.Y - oy),
                        Z = (int)Math.Round(v.Z - oz), Color = v.Color,
                        OffsetZ = piece == body && body.Walks && (v.Part == Part.LegLeft || v.Part == Part.LegRight)
                            ? (v.Part == Part.LegLeft ? swing : -swing) * (1 - v.Y / 10f) : 0 };
                }
                var r = transform.R;
                result[i] = new VoxelMeshPiece { Cells = cells, Rotation = (float[])transform.R.Clone(),
                    X = transform.Px + r[0] * ox + r[1] * oy + r[2] * oz,
                    Y = transform.Py + r[3] * ox + r[4] * oy + r[5] * oz,
                    Z = transform.Pz + r[6] * ox + r[7] * oy + r[8] * oz };
            }
            return result;
        }

        /// <summary>
        /// Draw into an RGBA buffer (row 0 at the top). yaw in degrees turns the unit; pitch is the game camera
        /// (about 45° from above). scale = screen pixels per voxel. Light from the top-left; a cast shadow on the ground.
        /// </summary>
        public void Draw(uint[] dst, float[] depth, int w, int h, float yawDeg, float pitchDeg = 12, int scale = 2, float walkPhase = 0)
        {
            float a = yawDeg * (float)Math.PI / 180, p = pitchDeg * (float)Math.PI / 180;
            float ca = (float)Math.Cos(a), sa = (float)Math.Sin(a), cp = (float)Math.Cos(p), sp = (float)Math.Sin(p);
            float ox = w * 0.5f, oy = h * 0.78f;
            float swing = Dead ? 0 : (float)Math.Sin(walkPhase) * 3f;

            cam = new Cam { Ca = ca, Sa = sa, Cp = cp, Sp = sp, Ox = ox, Oy = oy, Scale = scale, W = w, H = h, Dst = dst, Depth = depth };

            // Shadow pass first (ground only), then the voxels.
            for (int pass = 0; pass < 2; pass++)
            {
                bool shadow = pass == 0;
                foreach (var pc in pieces)
                {
                    var R = pc.AttachedTo != null ? pc.AttachedTo.R : pc.R;
                    var src = pc.AttachedTo ?? pc;
                    var occupied = new HashSet<long>();
                    if (!shadow) foreach (var voxel in pc.V) occupied.Add(Key(voxel.X, voxel.Y, voxel.Z));
                    foreach (var v in pc.V)
                    {
                        float vx = v.X, vy = v.Y, vz = v.Z;
                        if (pc == body && body.Walks && (v.Part == Part.LegLeft || v.Part == Part.LegRight))
                            vz += (v.Part == Part.LegLeft ? swing : -swing) * (1 - vy / 10f);
                        float wx = src.Px + R[0] * vx + R[1] * vy + R[2] * vz;
                        float wy = src.Py + R[3] * vx + R[4] * vy + R[5] * vz;
                        float wz = src.Pz + R[6] * vx + R[7] * vy + R[8] * vz;
                        if (shadow) { Plot(cam, wx + wy * 0.75f, 0, wz - wy * 0.35f, 0, true); continue; }
                        DrawCube(cam, occupied, v, vx, vy, vz, src, R);
                    }
                }
                foreach (var q in particles)
                    if (shadow) { if (q.Y > 0.5f) Plot(cam, q.X + q.Y * 0.75f, 0, q.Z - q.Y * 0.35f, 0, true); }
                    else Plot(cam, q.X, q.Y, q.Z, q.Down ? Shade(q.Color, 0.8f) : q.Color, false);
            }
        }


        sealed class Cam { public float Ca, Sa, Cp, Sp, Ox, Oy; public int Scale, W, H; public uint[] Dst; public float[] Depth; }
        Cam cam;

        // Each face has a normal and two axes in the local voxel grid.
        static readonly int[,] FaceAxes = {
            { 1,0,0, 0,1,0, 0,0,1 }, { -1,0,0, 0,1,0, 0,0,1 },
            { 0,1,0, 1,0,0, 0,0,1 }, { 0,-1,0, 1,0,0, 0,0,1 },
            { 0,0,1, 1,0,0, 0,1,0 }, { 0,0,-1, 1,0,0, 0,1,0 }
        };
        struct ScreenVertex { public float X, Y, Z, Light; }

        static void DrawCube(Cam c, HashSet<long> occupied, Vox voxel, float x, float y, float z, Piece src, float[] r)
        {
            for (int face = 0; face < 6; face++)
            {
                int nx=FaceAxes[face,0], ny=FaceAxes[face,1], nz=FaceAxes[face,2];
                if (occupied.Contains(Key(voxel.X+nx, voxel.Y+ny, voxel.Z+nz))) continue;
                float wx = r[0]*nx+r[1]*ny+r[2]*nz, wy = r[3]*nx+r[4]*ny+r[5]*nz, wz = r[6]*nx+r[7]*ny+r[8]*nz;
                if ((-c.Sa*c.Cp)*wx+c.Sp*wy+(c.Ca*c.Cp)*wz <= 0) continue;
                float light = 0.68f + 0.25f*Math.Max(0, wy) + 0.12f*Math.Max(0, -wx);
                var vertices = new ScreenVertex[4];
                for (int k = 0; k < 4; k++)
                {
                    int u = k == 0 || k == 3 ? -1 : 1, v = k < 2 ? -1 : 1;
                    int ux=FaceAxes[face,3]*u, uy=FaceAxes[face,4]*u, uz=FaceAxes[face,5]*u;
                    int vx=FaceAxes[face,6]*v, vy=FaceAxes[face,7]*v, vz=FaceAxes[face,8]*v;
                    bool a=occupied.Contains(Key(voxel.X+nx+ux,voxel.Y+ny+uy,voxel.Z+nz+uz));
                    bool b=occupied.Contains(Key(voxel.X+nx+vx,voxel.Y+ny+vy,voxel.Z+nz+vz));
                    bool corner=occupied.Contains(Key(voxel.X+nx+ux+vx,voxel.Y+ny+uy+vy,voxel.Z+nz+uz+vz));
                    int ao = a && b ? 3 : (a ? 1 : 0)+(b ? 1 : 0)+(corner ? 1 : 0);
                    float px=x+(nx+ux+vx)*0.5f, py=y+(ny+uy+vy)*0.5f, pz=z+(nz+uz+vz)*0.5f;
                    float tx=src.Px+r[0]*px+r[1]*py+r[2]*pz, ty=src.Py+r[3]*px+r[4]*py+r[5]*pz, tz=src.Pz+r[6]*px+r[7]*py+r[8]*pz;
                    float rx=tx*c.Ca+tz*c.Sa, rz=tz*c.Ca-tx*c.Sa;
                    vertices[k]=new ScreenVertex { X=c.Ox+rx*c.Scale, Y=c.Oy+(-ty*c.Cp+rz*c.Sp)*c.Scale,
                        Z=rz*c.Cp+ty*c.Sp, Light=light*(1-ao*0.15f) };
                }
                Triangle(c, vertices[0], vertices[1], vertices[2], voxel.Color);
                Triangle(c, vertices[0], vertices[2], vertices[3], voxel.Color);
            }
        }
        static void Triangle(Cam c, ScreenVertex a, ScreenVertex b, ScreenVertex d, uint color)
        {
            float area=(b.X-a.X)*(d.Y-a.Y)-(b.Y-a.Y)*(d.X-a.X);
            if (Math.Abs(area)<1e-6f) return;
            int minX=Math.Max(0,(int)Math.Floor(Math.Min(a.X,Math.Min(b.X,d.X))));
            int maxX=Math.Min(c.W-1,(int)Math.Ceiling(Math.Max(a.X,Math.Max(b.X,d.X))));
            int minY=Math.Max(0,(int)Math.Floor(Math.Min(a.Y,Math.Min(b.Y,d.Y))));
            int maxY=Math.Min(c.H-1,(int)Math.Ceiling(Math.Max(a.Y,Math.Max(b.Y,d.Y))));
            for (int y=minY; y<=maxY; y++) for (int x=minX; x<=maxX; x++)
            {
                float px=x+0.5f, py=y+0.5f;
                float u=((b.X-px)*(d.Y-py)-(b.Y-py)*(d.X-px))/area;
                float v=((d.X-px)*(a.Y-py)-(d.Y-py)*(a.X-px))/area;
                float w=1-u-v;
                if (u < -0.0001f || v < -0.0001f || w < -0.0001f) continue;
                float depth=u*a.Z+v*b.Z+w*d.Z; int index=y*c.W+x;
                if (depth <= c.Depth[index]) continue;
                c.Depth[index]=depth; c.Dst[index]=Shade(color,u*a.Light+v*b.Light+w*d.Light);
            }
        }

        static void Plot(Cam c, float x, float y, float z, uint col, bool shadow)
        {
            float rx = x * c.Ca + z * c.Sa, rz = z * c.Ca - x * c.Sa;
            float sx = c.Ox + rx * c.Scale, sy = c.Oy + (-y * c.Cp + rz * c.Sp) * c.Scale;
            float d = rz * c.Cp + y * c.Sp;
            int ix = (int)sx, iy = (int)sy;
            for (int j = 0; j < c.Scale; j++)
                for (int k = 0; k < c.Scale; k++)
                {
                    int xx = ix + k, yy = iy + j;
                    if (xx < 0 || yy < 0 || xx >= c.W || yy >= c.H) continue;
                    int idx = yy * c.W + xx;
                    if (shadow) { if (c.Depth[idx] == float.NegativeInfinity) { c.Dst[idx] = Shade(c.Dst[idx], 0.62f); c.Depth[idx] = -1e9f; } continue; }
                    if (d <= c.Depth[idx]) continue;
                    c.Depth[idx] = d; c.Dst[idx] = col;
                }
        }


        /// <summary>
        /// The helmet is a shell 2 voxels thick, open at the bottom (Yaroslav 2026-12-03: a flying helmet must not be a
        /// solid green block). The voxels inside the shell become the top of the pig's head (skin), which stays on the body.
        /// </summary>
        static void HollowHelmet(Piece helmet, Piece body)
        {
            var set = new HashSet<long>();
            foreach (var v in helmet.V) set.Add(Key(v.X, v.Y, v.Z));
            int[][] dirs = { new[] { 0, 1, 0 }, new[] { 1, 0, 0 }, new[] { -1, 0, 0 }, new[] { 0, 0, 1 }, new[] { 0, 0, -1 } };
            var keep = new List<Vox>(); var inner = new HashSet<long>();
            foreach (var v in helmet.V)
            {
                int depth = 99;
                foreach (var d in dirs)
                {
                    int k = 1;
                    while (k <= 3 && set.Contains(Key(v.X + d[0] * k, v.Y + d[1] * k, v.Z + d[2] * k))) k++;
                    depth = Math.Min(depth, k);
                }
                if (depth <= 2) { keep.Add(v); continue; }
                var head = v; head.Part = Part.Head; head.Color = 0xFF7A86B8;   // pig skin under the helmet
                body.V.Add(head); inner.Add(Key(v.X, v.Y, v.Z));
            }
            for (int i = 0; i < keep.Count; i++)
            {
                var v = keep[i];
                if (inner.Contains(Key(v.X, v.Y - 1, v.Z)) || inner.Contains(Key(v.X + 1, v.Y, v.Z)) || inner.Contains(Key(v.X - 1, v.Y, v.Z)) ||
                    inner.Contains(Key(v.X, v.Y, v.Z + 1)) || inner.Contains(Key(v.X, v.Y, v.Z - 1)))
                { v.Color = 0xFF2E3A32; keep[i] = v; }                          // dark inside of the shell
            }
            helmet.V.Clear(); helmet.V.AddRange(keep);
        }

        // ---------- helpers ----------

        void Spray(float x, float y, float z, float vx, float vy, float vz, uint c) =>
            particles.Add(new Particle { X = x, Y = y, Z = z, Vx = vx, Vy = vy, Vz = vz, Color = c });

        float Rnd(float a, float b) => a + (float)rng.NextDouble() * (b - a);
        static float Sq(float v) => v * v;
        static int A(uint c) => (int)(c >> 24);
        static void Rgb(uint c, out int r, out int g, out int b) { r = (int)(c & 255); g = (int)((c >> 8) & 255); b = (int)((c >> 16) & 255); }
        static bool IsDark(uint c) { Rgb(c, out int r, out int g, out int b); return Math.Max(r, Math.Max(g, b)) < 45; }
        static bool IsMetal(uint c)
        {
            Rgb(c, out int r, out int g, out int b);
            int mx = Math.Max(r, Math.Max(g, b)), mn = Math.Min(r, Math.Min(g, b));
            return mx >= 45 && mx - mn < 0.18f * mx;
        }
        static bool IsPink(uint c) { Rgb(c, out int r, out int g, out int b); return r > g + 35 && r > b + 25; }
        static uint Shade(uint c, float k)
        {
            Rgb(c, out int r, out int g, out int b);
            r = Math.Min(255, (int)(r * k)); g = Math.Min(255, (int)(g * k)); b = Math.Min(255, (int)(b * k));
            return 0xFF000000u | (uint)(b << 16) | (uint)(g << 8) | (uint)r;
        }
        static uint Inside(Part p, float x, float y, float z, float h)
        {
            if (p == Part.Helmet) return 0xFF2A3330;
            if (p == Part.Weapon) return 0xFF2C2C2C;
            float rel = y / h;
            bool bone = false;
            if (p == Part.Head)
            {
                float dx = x / (h * 0.10f), dy = (rel - 0.49f) / 0.065f, dz = z / (h * 0.09f);
                float skull = dx * dx + dy * dy + dz * dz;
                bone = skull > 0.45f && skull < 1.15f;
            }
            else if (p == Part.Body)
            {
                bone = Math.Abs(x) < 1.5f && Math.Abs(z) < 1.5f && rel > 0.18f && rel < 0.44f;
                float rib = (rel - 0.23f) * h;
                if (rib >= 0 && rib < h * 0.17f && ((int)rib % 4) < 2)
                {
                    float ring = Sq(x / (h * 0.13f)) + Sq(z / (h * 0.09f));
                    bone |= ring > 0.45f && ring < 1.4f;
                }
            }
            else if (p == Part.LegLeft || p == Part.LegRight)
                bone = Math.Abs(Math.Abs(x) - h * 0.055f) < 1.5f && Math.Abs(z) < 1.5f;
            if (bone) return 0xFFB7C4C5;
            return ((int)(x * x + y * 3 + z * z) & 3) == 0 ? 0xFF394E47 : 0xFF455C51;
        }

        static float Height(Piece p) { float m = 0; foreach (var v in p.V) m = Math.Max(m, v.Y); return m; }

        float LowestY(Piece p)
        {
            float low = float.MaxValue;
            foreach (var v in p.V) low = Math.Min(low, p.Py + p.R[3] * v.X + p.R[4] * v.Y + p.R[5] * v.Z);
            return low == float.MaxValue ? 0 : low;
        }

        /// <summary>Move the local origin to the centre of the voxels (keeps the world position).</summary>
        static void Recentre(Piece p)
        {
            if (p.V.Count == 0) return;
            float cx = 0, cy = 0, cz = 0;
            foreach (var v in p.V) { cx += v.X; cy += v.Y; cz += v.Z; }
            cx /= p.V.Count; cy /= p.V.Count; cz /= p.V.Count;
            var R = p.R;
            p.Px += R[0] * cx + R[1] * cy + R[2] * cz; p.Py += R[3] * cx + R[4] * cy + R[5] * cz; p.Pz += R[6] * cx + R[7] * cy + R[8] * cz;
            for (int i = 0; i < p.V.Count; i++) { var v = p.V[i]; v.X -= cx; v.Y -= cy; v.Z -= cz; p.V[i] = v; }
        }

        /// <summary>Surface normals from the empty neighbours (smooth light on the round body).</summary>
        static void Normals(Piece p)
        {
            var set = new HashSet<long>();
            foreach (var v in p.V) set.Add(Key(v.X, v.Y, v.Z));
            for (int i = 0; i < p.V.Count; i++)
            {
                var v = p.V[i]; float nx = 0, ny = 0, nz = 0;
                for (int dx = -1; dx <= 1; dx++)
                    for (int dy = -1; dy <= 1; dy++)
                        for (int dz = -1; dz <= 1; dz++)
                            if ((dx | dy | dz) != 0 && !set.Contains(Key(v.X + dx, v.Y + dy, v.Z + dz))) { nx += dx; ny += dy; nz += dz; }
                float l = (float)Math.Sqrt(nx * nx + ny * ny + nz * nz);
                if (l > 0) { v.Nx = nx / l; v.Ny = ny / l; v.Nz = nz / l; } else { v.Nx = 0; v.Ny = 0; v.Nz = 0; }
                p.V[i] = v;
            }
        }

        static long Key(float x, float y, float z) =>
            ((long)(Math.Round(x) + 512) << 40) | ((long)(Math.Round(y) + 512) << 20) | (long)(Math.Round(z) + 512);

        static void Norm(ref float x, ref float y, ref float z)
        {
            float l = (float)Math.Sqrt(x * x + y * y + z * z); if (l < 1e-5f) { x = 0; y = 0; z = 1; return; }
            x /= l; y /= l; z /= l;
        }

        static float[] Rot(float x, float y, float z, float ang)
        {
            float c = (float)Math.Cos(ang), s = (float)Math.Sin(ang), t = 1 - c;
            return new[] {
                t*x*x + c,   t*x*y - s*z, t*x*z + s*y,
                t*x*y + s*z, t*y*y + c,   t*y*z - s*x,
                t*x*z - s*y, t*y*z + s*x, t*z*z + c };
        }

        static float[] Mul(float[] a, float[] b)
        {
            var r = new float[9];
            for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++)
                r[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j];
            return r;
        }
    }
}
