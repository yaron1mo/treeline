using System;
using System.Collections.Generic;

namespace Treeline.Sim
{
    /// <summary>
    /// Terrain kinds in drawing order: later ones paint over earlier ones.
    /// Open is the default ground; the rest match the web prototype.
    /// </summary>
    public enum TerrainKind : byte
    {
        Open = 0, Hill, Heap, Grove, Belt, Pond, River, Embankment, Balka, Pipe, Road, Ford
    }

    public enum UnitClass { Infantry = 0, Vehicle = 1 }

    public static class TerrainTable
    {
        const float X = float.PositiveInfinity;
        // Move cost per terrain (1 = open ground, higher = slower, X = impassable).
        // Same numbers as the web prototype; these will move into the data tables.
        static readonly float[] Infantry = { 1f, 1.6f, 3f, 2f, 2f, X, 4f, 2f, 1.2f, 2f, 0.8f, 2f };
        static readonly float[] Vehicle  = { 1f, 1.8f, X,  X,  3f, X, X,  X,  X,    X,  0.5f, 2f };

        public static float Cost(TerrainKind t, UnitClass c) => (c == UnitClass.Infantry ? Infantry : Vehicle)[(int)t];

        static readonly Dictionary<string, TerrainKind> Names = BuildNames();
        static Dictionary<string, TerrainKind> BuildNames()
        {
            var d = new Dictionary<string, TerrainKind>();
            foreach (TerrainKind t in Enum.GetValues(typeof(TerrainKind)))
                if (t != TerrainKind.Open) d[t.ToString().ToLowerInvariant()] = t;
            return d;
        }

        /// <summary>False for decoration such as fields, tracks and craters.</summary>
        public static bool TryParse(string name, out TerrainKind t) => Names.TryGetValue(name, out t);
    }

    static class Geometry
    {
        public static float DistSeg(float px, float py, float ax, float ay, float bx, float by)
        {
            float dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
            float t = l > 0f ? ((px - ax) * dx + (py - ay) * dy) / l : 0f;
            t = t < 0f ? 0f : (t > 1f ? 1f : t);
            float qx = ax + t * dx - px, qy = ay + t * dy - py;
            return (float)Math.Sqrt(qx * qx + qy * qy);
        }

        public static float DistLine(float px, float py, Pt[] pts)
        {
            float m = float.PositiveInfinity;
            for (int i = 1; i < pts.Length; i++)
            {
                float d = DistSeg(px, py, pts[i - 1].X, pts[i - 1].Y, pts[i].X, pts[i].Y);
                if (d < m) m = d;
            }
            return m;
        }

        public static bool InPoly(float px, float py, Pt[] pts)
        {
            bool c = false;
            for (int i = 0, j = pts.Length - 1; i < pts.Length; j = i++)
            {
                float xi = pts[i].X, yi = pts[i].Y, xj = pts[j].X, yj = pts[j].Y;
                if ((yi > py) != (yj > py) && px < (xj - xi) * (py - yi) / (yj - yi) + xi) c = !c;
            }
            return c;
        }
    }

    /// <summary>
    /// The ground one placed object covers (#90): a round patch, or a strip (rectangle) turned to any angle.
    /// Angle 0 lies across the field (left to right); a positive angle turns the right end down the field, towards our
    /// line (field y grows towards our line), so 35 makes a strip that slopes 35° down to the right.
    /// </summary>
    public struct Footprint
    {
        public float X, Y;
        /// <summary>Half the length of a strip, or the radius of a round patch.</summary>
        public float HalfLength;
        /// <summary>Half the width of a strip; 0 = a round patch.</summary>
        public float HalfWidth;
        public float AngleDeg;

        public bool Round => HalfWidth <= 0f;

        public static Footprint Circle(float x, float y, float radius) =>
            new Footprint { X = x, Y = y, HalfLength = radius };

        public static Footprint Strip(float x, float y, float length, float width, float angleDeg) =>
            new Footprint { X = x, Y = y, HalfLength = length / 2f, HalfWidth = width / 2f, AngleDeg = angleDeg };

        /// <summary>How far from the middle it can reach (for the cells to look at).</summary>
        public float Reach => Round ? HalfLength : (float)Math.Sqrt(HalfLength * HalfLength + HalfWidth * HalfWidth);

        /// <summary>The same shape, this many metres bigger on every side.</summary>
        public Footprint Grown(float m)
        {
            var f = this;
            f.HalfLength += m;
            if (!Round) f.HalfWidth += m;
            return f;
        }

        public bool Covers(float px, float py)
        {
            float dx = px - X, dy = py - Y;
            if (Round) return dx * dx + dy * dy <= HalfLength * HalfLength;
            double a = AngleDeg * Math.PI / 180.0;
            float cos = (float)Math.Cos(a), sin = (float)Math.Sin(a);
            float along = dx * cos + dy * sin, across = -dx * sin + dy * cos;
            return Math.Abs(along) <= HalfLength && Math.Abs(across) <= HalfWidth;
        }

        /// <summary>The two ends of a strip's middle line (for drawing); a round patch gives its centre twice.</summary>
        public void Ends(out float x0, out float y0, out float x1, out float y1)
        {
            double a = AngleDeg * Math.PI / 180.0;
            float h = Round ? 0f : HalfLength, cx = (float)Math.Cos(a) * h, cy = (float)Math.Sin(a) * h;
            x0 = X - cx; y0 = Y - cy; x1 = X + cx; y1 = Y + cy;
        }
    }

    /// <summary>
    /// The hidden navigation grid: the free-form terrain rasterised into 2 m cells.
    /// Players never see it; units steer freely, this only feeds the path search.
    /// </summary>
    public sealed class NavGrid
    {
        public const float CellSize = 2f;

        public readonly int Cols, Rows;
        public readonly float Width, Height;
        public readonly TerrainKind[] Cells;
        /// <summary>Attacker entry points along the top edge (x in metres); empty = anywhere.</summary>
        public readonly float[] SpawnXs;
        /// <summary>Goes up every time the ground changes during a battle (a wreck); routes must then be rebuilt.</summary>
        public int Version { get; private set; }

        readonly ObstacleTable table;
        readonly float[][] raw = new float[2][];    // move cost before the vehicle clearance rule
        readonly float[][] cost = new float[2][];   // what routes use
        readonly bool[] hasObject;                   // a rock, wreck, wire... painted over the terrain
        readonly Dictionary<float, float[]> treeProfiles = new Dictionary<float, float[]>();
        int treeProfilesVersion;

        public int Count => Cols * Rows;
        public float[] Cost(UnitClass c) => cost[(int)c];

        /// <param name="table">Obstacle table: move costs for terrain and objects. Without it the built-in
        /// prototype numbers are used and objects (rocks, wrecks) do not affect movement.</param>
        public NavGrid(Field field, ObstacleTable table = null)
        {
            this.table = table;
            Width = field.Width;
            Height = field.Height;
            Cols = (int)Math.Round(Width / CellSize);
            Rows = (int)Math.Round(Height / CellSize);
            SpawnXs = field.Spawns.ToArray();
            Cells = new TerrainKind[Cols * Rows];
            hasObject = new bool[Cells.Length];
            for (int k = 0; k < 2; k++) { raw[k] = new float[Cells.Length]; cost[k] = new float[Cells.Length]; }
            Rasterize(field);
            if (table != null) PaintObjects(field);
            Rebuild();
        }

        float TerrainCost(TerrainKind t, UnitClass c)
        {
            if (table != null && t != TerrainKind.Open && table.TryGet(t.ToString().ToLowerInvariant(), out var o))
            {
                var v = o.MoveCost(c);
                if (v.HasValue) return v.Value;
            }
            return TerrainTable.Cost(t, c);
        }

        struct Shape
        {
            public Feature F;
            public TerrainKind T;
            public float X0, Y0, X1, Y1;
        }

        static float Half(Feature f) => Math.Max(f.Width / 2f, CellSize * 0.75f);

        static bool Covers(Feature f, float x, float y) =>
            f.Poly != null ? Geometry.InPoly(x, y, f.Poly) : Geometry.DistLine(x, y, f.Line) <= Half(f);

        void Rasterize(Field field)
        {
            var shapes = new List<Shape>();
            foreach (var f in field.Features)
            {
                if (!TerrainTable.TryParse(f.Type, out var t)) continue;
                var pts = f.Poly ?? f.Line;
                if (pts == null || pts.Length == 0) continue;
                float pad = f.Poly == null ? Half(f) : 0f;
                float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
                foreach (var p in pts)
                {
                    if (p.X < x0) x0 = p.X; if (p.Y < y0) y0 = p.Y;
                    if (p.X > x1) x1 = p.X; if (p.Y > y1) y1 = p.Y;
                }
                shapes.Add(new Shape { F = f, T = t, X0 = x0 - pad, Y0 = y0 - pad, X1 = x1 + pad, Y1 = y1 + pad });
            }
            // Sort by terrain order so later kinds paint over earlier ones.
            // Order among shapes of the same kind does not matter: they paint the same value.
            var order = shapes;
            order.Sort((a, b) => ((int)a.T).CompareTo((int)b.T));

            for (int r = 0; r < Rows; r++)
            {
                for (int c = 0; c < Cols; c++)
                {
                    float x = (c + 0.5f) * CellSize, y = (r + 0.5f) * CellSize;
                    var t = TerrainKind.Open;
                    foreach (var s in order)
                    {
                        if (x < s.X0 || x > s.X1 || y < s.Y0 || y > s.Y1) continue;
                        if (Covers(s.F, x, y)) t = s.T;
                    }
                    int i = r * Cols + c;
                    Cells[i] = t;
                    raw[0][i] = TerrainCost(t, UnitClass.Infantry);
                    raw[1][i] = TerrainCost(t, UnitClass.Vehicle);
                }
            }
        }

        // Objects from the obstacle table (rock, wreck, bush, wire, hedgehog, trench) paint their move cost over the terrain.
        void PaintObjects(Field field)
        {
            foreach (var f in field.Features)
            {
                if (TerrainTable.TryParse(f.Type, out _)) continue;
                if (!table.TryGet(f.Type, out var o)) continue;
                if (!o.MoveCostInfantry.HasValue && !o.MoveCostVehicle.HasValue) continue;
                var pts = f.Poly ?? f.Line;
                if (pts == null || pts.Length == 0) continue;
                float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
                foreach (var p in pts)
                {
                    if (p.X < x0) x0 = p.X; if (p.Y < y0) y0 = p.Y;
                    if (p.X > x1) x1 = p.X; if (p.Y > y1) y1 = p.Y;
                }
                float pad = f.Poly == null ? Half(f) : 0f;
                int painted = 0;
                for (int r = Math.Max(0, (int)((y0 - pad) / CellSize)); r <= Math.Min(Rows - 1, (int)((y1 + pad) / CellSize)); r++)
                    for (int c = Math.Max(0, (int)((x0 - pad) / CellSize)); c <= Math.Min(Cols - 1, (int)((x1 + pad) / CellSize)); c++)
                        if (Covers(f, (c + 0.5f) * CellSize, (r + 0.5f) * CellSize)) { SetObject(r * Cols + c, o); painted++; }
                // A small object may miss every cell centre: put it in the cell of its middle.
                if (painted == 0) SetObject(CellAt((x0 + x1) / 2f, (y0 + y1) / 2f), o);
            }
        }

        void SetObject(int i, Obstacle o)
        {
            if (edge != null && edge[i]) return;   // the side strips stay closed
            hasObject[i] = true;
            if (o.MoveCostInfantry.HasValue) raw[0][i] = o.MoveCostInfantry.Value;
            if (o.MoveCostVehicle.HasValue) raw[1][i] = o.MoveCostVehicle.Value;
        }

        /// <summary>
        /// Put an object on the ground during a battle (a destroyed vehicle leaves a wreck): every cell whose
        /// centre is within <paramref name="radius"/> takes the object's move cost. Routes must be rebuilt after.
        /// </summary>
        public void PlaceObject(Obstacle o, float x, float y, float radius) => PlaceObject(o, Footprint.Circle(x, y, radius));

        /// <summary>Put an object on the ground with any shape (a turned strip of wire, #90): every cell whose centre
        /// the shape covers takes the object's move cost, and always the cell of its middle. Routes must be rebuilt after.</summary>
        public void PlaceObject(Obstacle o, Footprint f)
        {
            SetObject(CellAt(f.X, f.Y), o);
            ForCells(f, i => SetObject(i, o));
            Rebuild();
            Version++;
        }

        /// <summary>Every cell whose centre this shape covers.</summary>
        public void ForCells(Footprint f, Action<int> act)
        {
            int centre = CellAt(f.X, f.Y);
            int reach = (int)Math.Ceiling(f.Reach / CellSize);
            int c0 = centre % Cols, r0 = centre / Cols;
            for (int r = Math.Max(0, r0 - reach); r <= Math.Min(Rows - 1, r0 + reach); r++)
                for (int c = Math.Max(0, c0 - reach); c <= Math.Min(Cols - 1, c0 + reach); c++)
                    if (f.Covers((c + 0.5f) * CellSize, (r + 0.5f) * CellSize)) act(r * Cols + c);
        }

        /// <summary>
        /// Would units of this class still have a way from the enemy edge (top row) to the rear edge after this object
        /// is put here? Used before the player builds (#84: hedgehogs must not close every vehicle route). True when
        /// there was no way before either (the map decides that, not the player).
        /// </summary>
        public bool KeepsAWay(UnitClass c, Obstacle o, float x, float y, float radius) =>
            KeepsAWay(c, o, Footprint.Circle(x, y, radius));

        /// <summary>The same check for any shape (a turned strip, #90): the player chooses where the gap is, but one
        /// gap always stays.</summary>
        public bool KeepsAWay(UnitClass c, Obstacle o, Footprint f)
        {
            float add = o.MoveCost(c) ?? 0f;
            if (!float.IsPositiveInfinity(add)) return true;
            var now = cost[(int)c];
            if (!CrossesField(now)) return true;
            var test = (float[])now.Clone();
            test[CellAt(f.X, f.Y)] = float.PositiveInfinity;
            // Vehicles keep one cell clear of anything impassable (Clearance), so a blocked cell grows by one for them.
            var g = c == UnitClass.Vehicle ? f.Grown(CellSize) : f;
            ForCells(g, i => test[i] = float.PositiveInfinity);
            return CrossesField(test);
        }

        bool CrossesField(float[] k)
        {
            var flow = new FlowField(this, k);
            for (int c = 0; c < Cols; c++) if (flow.Reachable(c)) return true;
            return false;
        }

        bool[] edge;

        /// <summary>Width of the closed strips along the left and right edges (battle_rules edge_margin_m).</summary>
        public float EdgeMarginM { get; private set; }

        /// <summary>True for a cell in a closed side strip.</summary>
        public bool IsEdge(int cell) => edge != null && edge[cell];

        /// <summary>
        /// Close a strip of <paramref name="marginM"/> metres along the left and right edges: nobody walks, drives or
        /// stands there, so units do not hug the edge of the screen (Yaroslav, 2026-11-17).
        /// </summary>
        public void BlockEdges(float marginM)
        {
            if (marginM <= 0f) return;
            EdgeMarginM = marginM;
            edge = new bool[Cells.Length];
            for (int r = 0; r < Rows; r++)
                for (int c = 0; c < Cols; c++)
                {
                    float x = (c + 0.5f) * CellSize;
                    if (x >= marginM && x <= Width - marginM) continue;
                    int i = r * Cols + c;
                    edge[i] = true;
                    raw[0][i] = float.PositiveInfinity;
                    raw[1][i] = float.PositiveInfinity;
                }
            Rebuild();
            Version++;
        }

        void Rebuild()
        {
            Array.Copy(raw[0], cost[0], raw[0].Length);
            Clearance(raw[1], cost[1]);
        }

        // Vehicles keep one cell clear of anything impassable, except on roads and fords.
        void Clearance(float[] from, float[] to)
        {
            for (int r = 0; r < Rows; r++)
            {
                for (int c = 0; c < Cols; c++)
                {
                    int i = r * Cols + c;
                    float v = from[i];
                    if (!float.IsPositiveInfinity(v) && Cells[i] != TerrainKind.Road && Cells[i] != TerrainKind.Ford &&
                        ((c > 0 && float.IsPositiveInfinity(from[i - 1])) || (c < Cols - 1 && float.IsPositiveInfinity(from[i + 1])) ||
                         (r > 0 && float.IsPositiveInfinity(from[i - Cols])) || (r < Rows - 1 && float.IsPositiveInfinity(from[i + Cols]))))
                        v = float.PositiveInfinity;
                    to[i] = v;
                }
            }
        }

        /// <summary>
        /// Move costs for one unit. A vehicle with its own <c>tree_move_cost</c> (tanks push through groves and
        /// forest belts) uses that number in tree cells instead of the table's vehicle cost.
        /// </summary>
        public float[] CostFor(UnitClass c, float treeMoveCost)
        {
            if (c == UnitClass.Infantry || treeMoveCost <= 0f) return Cost(c);
            if (treeProfilesVersion != Version) { treeProfiles.Clear(); treeProfilesVersion = Version; }
            if (treeProfiles.TryGetValue(treeMoveCost, out var have)) return have;
            var src = (float[])raw[1].Clone();
            for (int i = 0; i < src.Length; i++)
                if (!hasObject[i] && (Cells[i] == TerrainKind.Grove || Cells[i] == TerrainKind.Belt)) src[i] = treeMoveCost;
            var result = new float[src.Length];
            Clearance(src, result);
            treeProfiles[treeMoveCost] = result;
            return result;
        }

        readonly Dictionary<float[], float[]> avoidCache = new Dictionary<float[], float[]>();
        int avoidVersion = -1;
        float avoidM, avoidCost;

        /// <summary>
        /// Extra route cost per cell for these move costs (#90, Yaroslav: "everybody runs along the edge" kills the game
        /// feel): a cell closer than <paramref name="withinM"/> to a field side or to a cell these costs block (closed edge
        /// strips, rocks, ponds, hedgehogs for vehicles) costs up to <paramref name="maxCost"/> more, falling to 0 at
        /// <paramref name="withinM"/>. Blocked cells stay blocked. Only for route finding; walking speed does not change.
        /// </summary>
        public float[] AvoidPenalty(float[] k, float withinM, float maxCost)
        {
            if (avoidVersion != Version || avoidM != withinM || avoidCost != maxCost)
            { avoidCache.Clear(); avoidVersion = Version; avoidM = withinM; avoidCost = maxCost; }
            if (avoidCache.TryGetValue(k, out var have)) return have;
            int n = Count;
            var d = new double[n];
            for (int i = 0; i < n; i++)
            {
                if (float.IsPositiveInfinity(k[i])) { d[i] = 0.0; continue; }
                float x = CenterX(i);
                d[i] = Math.Min(x, Width - x);   // the field sides
            }
            // Spread the distance from every blocked cell and side (8 neighbours, 2 m and 2.83 m steps), only as far as
            // withinM matters.
            var queue = new SortedSet<(double, int)>();
            for (int i = 0; i < n; i++) if (d[i] < withinM) queue.Add((d[i], i));
            double diag = CellSize * Math.Sqrt(2.0);
            while (queue.Count > 0)
            {
                var top = queue.Min;
                queue.Remove(top);
                int i = top.Item2;
                if (top.Item1 > d[i]) continue;
                int c0 = i % Cols, r0 = i / Cols;
                for (int dr = -1; dr <= 1; dr++)
                    for (int dc = -1; dc <= 1; dc++)
                    {
                        if (dr == 0 && dc == 0) continue;
                        int c = c0 + dc, r = r0 + dr;
                        if (c < 0 || r < 0 || c >= Cols || r >= Rows) continue;
                        int j = r * Cols + c;
                        double nd = d[i] + (dr != 0 && dc != 0 ? diag : CellSize);
                        if (nd < d[j] && nd < withinM)
                        {
                            queue.Remove((d[j], j));
                            d[j] = nd;
                            queue.Add((nd, j));
                        }
                    }
            }
            var p = new float[n];
            for (int i = 0; i < n; i++)
                p[i] = float.IsPositiveInfinity(k[i]) || d[i] >= withinM ? 0f : maxCost * (float)(1.0 - d[i] / withinM);
            avoidCache[k] = p;
            return p;
        }

        public int CellAt(float x, float y)
        {
            int c = Math.Min(Cols - 1, Math.Max(0, (int)Math.Floor(x / CellSize)));
            int r = Math.Min(Rows - 1, Math.Max(0, (int)Math.Floor(y / CellSize)));
            return r * Cols + c;
        }

        public float CenterX(int cell) => (cell % Cols + 0.5f) * CellSize;
        public float CenterY(int cell) => (cell / Cols + 0.5f) * CellSize;
    }
}
