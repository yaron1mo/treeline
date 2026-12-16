using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEngine;

namespace Treeline.Render
{
    /// <summary>
    /// Original point-filtered 2D sprites for every unit ID in units.csv.
    /// One small, 18-color atlas packed as a text/GZip asset: no binary importer or LFS dependency.
    /// Each 48x48 atlas tile is oriented toward the top of the screen.
    /// PNG export/repack: tools/art/unit_atlas.py (palette and tile order are shared).
    /// </summary>
    public sealed class UnitSpriteAtlas : IDisposable
    {
        const int Tile = 48;
        const int Columns = 8;
        const int Rows = 3;
        const int Width = Columns * Tile;
        const int Height = Rows * Tile;
        const float PixelsPerWorldMetre = 4f;

        public static readonly string[] Ids =
        {
            "recruit", "regular", "special_forces", "old_tank",
            "modern_tank", "ifv", "mrap", "buggy",
            "motorbike", "van", "recon_uav", "fpv",
            "one_way_drone", "helicopter", "rifle_squad", "machine_gun",
            "sniper", "mortar", "anti_tank", "air_defence",
            "fpv_operator", "bomber_operator", "recon_drone"
        };

        static readonly Color32[] Palette =
        {
            new Color32(0, 0, 0, 0),
            new Color32(32, 42, 37, 255),
            new Color32(38, 43, 43, 255),
            new Color32(41, 46, 43, 255),
            new Color32(48, 58, 47, 255),
            new Color32(57, 62, 50, 255),
            new Color32(71, 91, 82, 255),
            new Color32(73, 90, 78, 255),
            new Color32(102, 118, 76, 255),
            new Color32(113, 91, 70, 255),
            new Color32(122, 133, 112, 255),
            new Color32(127, 139, 89, 255),
            new Color32(137, 130, 105, 255),
            new Color32(153, 76, 58, 255),
            new Color32(183, 160, 118, 255),
            new Color32(203, 181, 141, 255),
            new Color32(212, 203, 175, 255),
            new Color32(214, 173, 72, 255)
        };

        readonly Dictionary<string, Sprite> byId =
            new Dictionary<string, Sprite>(StringComparer.OrdinalIgnoreCase);
        readonly Dictionary<string, Sprite> demoSprites = new Dictionary<string, Sprite>();

        public Sprite DemoSprite(string name)
        {
            if (demoSprites.TryGetValue(name, out var sprite)) return sprite;
            var texture = Resources.Load<Texture2D>("Art/Units/demo_" + name);
            if (texture == null) { demoSprites[name] = null; return null; }
            texture.filterMode = FilterMode.Point;
            sprite = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height),
                new Vector2(0.5f, 0.5f), texture.width / 12f, 0, SpriteMeshType.FullRect);
            demoSprites[name] = sprite;
            return sprite;
        }
        readonly Dictionary<string, Sprite[]> walkFrames =
            new Dictionary<string, Sprite[]>(StringComparer.OrdinalIgnoreCase);
        Sprite[] recruitCrutchFrames;
        readonly List<Texture2D> walkTextures = new List<Texture2D>();
        readonly Dictionary<string, Sprite> aimSprites = new Dictionary<string, Sprite>();
        readonly Dictionary<string, Sprite> headlessSprites = new Dictionary<string, Sprite>();
        readonly Dictionary<string, Sprite> helmetSprites = new Dictionary<string, Sprite>();
        readonly Dictionary<string, Sprite> snoutSprites = new Dictionary<string, Sprite>();
        readonly Dictionary<string, Sprite> cleanSnouts = new Dictionary<string, Sprite>();
        readonly Dictionary<string, Sprite> looseHelmets = new Dictionary<string, Sprite>();
        readonly Dictionary<string, Sprite> bareBodies = new Dictionary<string, Sprite>();
        readonly List<Texture2D> infantryTextures = new List<Texture2D>();
        readonly Dictionary<string, Sprite[]> fallPoses = new Dictionary<string, Sprite[]>();
        Texture2D atlasTexture;
        Sprite[] approvedRecruitDeath;
        Sprite[] headlessRecruitDeath;

        public Sprite HeadlessRecruitDeath(int frame)
        {
            if (headlessRecruitDeath == null) headlessRecruitDeath = new Sprite[6];
            if (headlessRecruitDeath[frame] == null)
            {
                var source = ApprovedRecruitDeath(frame).texture;
                var pixels = source.GetPixels32();
                int[] headBottom = { 51, 35, 30, 37, 37, 37 };
                for (int y = 0; y < source.height; y++)
                    for (int x = 20; x < 60 && x < source.width; x++)
                        if (source.height - 1 - y <= headBottom[frame]) pixels[y * source.width + x] = new Color32(0, 0, 0, 0);
                var texture = new Texture2D(source.width, source.height, TextureFormat.RGBA32, false);
                texture.filterMode = FilterMode.Point;
                texture.SetPixels32(pixels);
                texture.Apply();
                infantryTextures.Add(texture);
                headlessRecruitDeath[frame] = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height),
                    new Vector2(0.5f, 0.5f), texture.width / 12f, 0, SpriteMeshType.FullRect);
            }
            return headlessRecruitDeath[frame];
        }
        Sprite[] approvedWounds;

        public Sprite ApprovedWound(int index)
        {
            if (approvedWounds == null) approvedWounds = new Sprite[3];
            if (approvedWounds[index] == null)
            {
                var texture = Resources.Load<Texture2D>("Art/Units/approved_recruit_wound_" + (index + 1).ToString("00"));
                if (texture == null) throw new InvalidOperationException("Missing recruit wound " + index);
                texture.filterMode = FilterMode.Point;
                approvedWounds[index] = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height),
                    new Vector2(0.5f, 0.5f), 80f / 12f, 0, SpriteMeshType.FullRect);
            }
            return approvedWounds[index];
        }

        public Sprite ApprovedRecruitDeath(int frame)
        {
            if (approvedRecruitDeath == null)
            {
                approvedRecruitDeath = new Sprite[6];
                for (int i = 0; i < approvedRecruitDeath.Length; i++)
                {
                    var texture = Resources.Load<Texture2D>("Art/Units/approved_recruit_death_" + i.ToString("00"));
                    if (texture == null) throw new InvalidOperationException("Missing recruit death frame " + i);
                    texture.filterMode = FilterMode.Point;
                    approvedRecruitDeath[i] = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height),
                        new Vector2(0.5f, 0.5f), texture.width / 12f, 0, SpriteMeshType.FullRect);
                }
            }
            return approvedRecruitDeath[Mathf.Clamp(frame, 0, 5)];
        }

        public UnitSpriteAtlas()
        {
            TextAsset packed = Resources.Load<TextAsset>("Art/Units/units_atlas_indexed");
            if (packed == null)
                throw new InvalidOperationException("Missing Art/Units/units_atlas_indexed.txt");

            byte[] compressed = Convert.FromBase64String(packed.text.Trim());
            byte[] indices = new byte[Width * Height];
            using (var bytes = new MemoryStream(compressed))
            using (var gzip = new GZipStream(bytes, CompressionMode.Decompress))
            {
                int read = 0;
                while (read < indices.Length)
                {
                    int count = gzip.Read(indices, read, indices.Length - read);
                    if (count <= 0) throw new InvalidDataException("Incomplete sprite atlas");
                    read += count;
                }
            }

            var pixels = new Color32[Width * Height];
            for (int y = 0; y < Height; y++)
                for (int x = 0; x < Width; x++)
                {
                    byte colorIndex = indices[y * Width + x];
                    if (colorIndex >= Palette.Length)
                        throw new InvalidDataException("Invalid unit palette index " + colorIndex);
                    pixels[(Height - 1 - y) * Width + x] = Palette[colorIndex];
                }

            atlasTexture = new Texture2D(Width, Height, TextureFormat.RGBA32, false);
            atlasTexture.filterMode = FilterMode.Point;
            atlasTexture.wrapMode = TextureWrapMode.Clamp;
            atlasTexture.SetPixels32(pixels);
            atlasTexture.Apply(false, true);

            for (int i = 0; i < Ids.Length; i++)
            {
                int column = i % Columns;
                int row = i / Columns;
                var rect = new Rect(column * Tile, Height - (row + 1) * Tile, Tile, Tile);
                byId[Ids[i]] = Sprite.Create(atlasTexture, rect,
                    new Vector2(0.5f, 0.5f), PixelsPerWorldMetre,
                    0, SpriteMeshType.FullRect);
            }

#if UNITY_WEBGL && !UNITY_EDITOR
            for (int i = 3; i <= 13; i++)
            {
                var texture = Resources.Load<Texture2D>("Art/Demo/" + Ids[i]);
                if (texture == null) continue;
                texture.filterMode = FilterMode.Point;
                UnityEngine.Object.Destroy(byId[Ids[i]]);
                byId[Ids[i]] = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height),
                    new Vector2(0.5f, 0.5f), texture.width / 12f, 0, SpriteMeshType.FullRect);
            }
#endif

            for (int unit = 0; unit < 3; unit++)
            {
                const int frameCount = 4;
                const int size = 64;
                int variantCount = 1;
                int atlasWidth = size * frameCount * variantCount;
                var idle = LoadInfantryTexture(Ids[unit], "idle");
                var aim = LoadInfantryTexture(Ids[unit], "aim");
                UnityEngine.Object.Destroy(byId[Ids[unit]]);
                byId[Ids[unit]] = Sprite.Create(idle, new Rect(0, 0, size, size),
                    new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                aimSprites[Ids[unit]] = Sprite.Create(aim, new Rect(0, 0, size, size),
                    new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                Color32[] idlePixels = idle.GetPixels32();
                {
                    var snoutPixels = new Color32[10 * 8];
                    for (int y = 0; y < 8; y++)
                    for (int x = 0; x < 10; x++)
                    {
                        int snoutBottom = unit == 2 ? 23 : 19;
                        Color32 pixel = idlePixels[(snoutBottom + y) * size + 27 + x];
                        bool pink = pixel.r > 140 && pixel.r > pixel.g * 1.2f && pixel.r > pixel.b * 1.1f;
                        bool nostril = x >= 2 && x <= 7 && y >= 2 && y <= 5 && pixel.r < 140;
                        if (pink || nostril) snoutPixels[y * 10 + x] = pixel;
                    }
                    var snoutTexture = new Texture2D(10, 8, TextureFormat.RGBA32, false);
                    snoutTexture.filterMode = FilterMode.Point;
                    snoutTexture.SetPixels32(snoutPixels);
                    snoutTexture.Apply();
                    infantryTextures.Add(snoutTexture);
                    cleanSnouts[Ids[unit]] = Sprite.Create(snoutTexture, new Rect(0, 0, 10, 8),
                        new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                }
                fallPoses[Ids[unit]] = BuildFallPoses(idlePixels);
                var headlessPixels = (Color32[])idlePixels.Clone();
                for (int y = 0; y < size; y++)
                for (int x = 0; x < size; x++)
                    if (y >= 29 || (y >= 20 && x >= 23 && x < 41))
                        headlessPixels[y * size + x] = new Color32(0, 0, 0, 0);
                var headless = new Texture2D(size, size, TextureFormat.RGBA32, false);
                headless.filterMode = FilterMode.Point;
                headless.SetPixels32(headlessPixels);
                headless.Apply();
                infantryTextures.Add(headless);
                headlessSprites[Ids[unit]] = Sprite.Create(headless, new Rect(0, 0, size, size),
                    new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                helmetSprites[Ids[unit]] = Sprite.Create(idle, new Rect(0, 29, 64, 35),
                    new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                snoutSprites[Ids[unit]] = Sprite.Create(idle, new Rect(22, 18, 20, 12),
                    new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                var walkPixels = new Color32[atlasWidth * size];
                int[] forwardLeft = { -3, -2, -4, -1, -3 };
                int[] forwardRight = { 2, 3, 1, 3, 1 };
                int[] backLeft = { 1, 3, 2, 2, 3 };
                int[] backRight = { -2, -2, -1, -3, -1 };
                for (int variant = 0; variant < variantCount; variant++)
                for (int frame = 0; frame < frameCount; frame++)
                {
                    int frameX = (variant * frameCount + frame) * size;
                    for (int y = 0; y < size; y++)
                    for (int x = 0; x < size; x++)
                    {
                        int stride = frame == 1 ? (x < size / 2 ? forwardLeft[variant] : forwardRight[variant]) :
                            frame == 3 ? (x < size / 2 ? backLeft[variant] : backRight[variant]) : 0;
                        float footWeight = Mathf.Clamp01((17f - y) / 12f);
                        int sourceY = Mathf.Clamp(Mathf.RoundToInt(y - stride * footWeight), 0, size - 1);
                        walkPixels[y * atlasWidth + frameX + x] = idlePixels[sourceY * size + x];
                    }
                }
                var texture = new Texture2D(atlasWidth, size, TextureFormat.RGBA32, false);
                texture.filterMode = FilterMode.Point;
                texture.wrapMode = TextureWrapMode.Clamp;
                texture.SetPixels32(walkPixels);
                texture.Apply(false, true);
                walkTextures.Add(texture);
                var frames = new Sprite[frameCount * variantCount];
                for (int frame = 0; frame < frames.Length; frame++)
                    frames[frame] = Sprite.Create(texture, new Rect(frame * size, 0, size, size),
                        new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                if (unit < 3)
                {
                    var drawnWalk = LoadInfantryTexture(Ids[unit], "walk");
                    for (int frame = 0; frame < frames.Length; frame++)
                    {
                        UnityEngine.Object.Destroy(frames[frame]);
                        frames[frame] = Sprite.Create(drawnWalk, new Rect(frame * size, 0, size, size),
                            new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                    }
                }
                walkFrames[Ids[unit]] = frames;
                if (unit == 0)
                {
                    var crutch = LoadInfantryTexture(Ids[unit], "crutch");
                    recruitCrutchFrames = new Sprite[frameCount];
                    for (int frame = 0; frame < frameCount; frame++)
                        recruitCrutchFrames[frame] = Sprite.Create(crutch, new Rect(frame * size, 0, size, size),
                            new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
                }
            }
        }

        readonly Dictionary<string, Sprite[]> terraFrames = new Dictionary<string, Sprite[]>();

#if UNITY_WEBGL && !UNITY_EDITOR
        public Sprite DemoRecruitFrame(int frame)
        {
            const string key = "demo_recruit_walk";
            if (!terraFrames.TryGetValue(key, out var frames))
            {
                var texture = Resources.Load<Texture2D>("Art/Demo/recruit_walk");
                if (texture == null) return Get("recruit");
                texture.filterMode = FilterMode.Point;
                int size = texture.height;
                frames = new Sprite[8];
                for (int i = 0; i < frames.Length; i++)
                    frames[i] = Sprite.Create(texture, new Rect(i * size, 0, size, size),
                        new Vector2(0.5f, 0.15f), size / 12f, 0, SpriteMeshType.FullRect);
                terraFrames[key] = frames;
            }
            return frames[frame % frames.Length];
        }
#endif

        // One loader for walk views (2026-12-14): Art/Units/unit_<id>_<view>_walk.png, square frames in a row.
        // Every view uses the same pixel size (64 px = 12 world units, as the old 64 px set), so a body of
        // 50 px has the same size in all views. The pivot is 25 px above the lowest foot pixel of the strip,
        // so the unit does not jump when the view changes and stays where the old centred 64 px sprite was.
        const float WalkPixelsPerUnit = 64f / 12f;
        readonly Dictionary<string, Sprite[]> walkViews = new Dictionary<string, Sprite[]>(StringComparer.OrdinalIgnoreCase);

        public bool HasWalkView(string unitId, UnitView view) => WalkViewFrames(unitId, view) != null;

        public Sprite WalkView(string unitId, UnitView view, int frame)
        {
            var frames = WalkViewFrames(unitId, view);
            return frames == null ? null : frames[((frame % frames.Length) + frames.Length) % frames.Length];
        }

        Sprite[] WalkViewFrames(string unitId, UnitView view)
        {
            string key = "unit_" + unitId + "_" + UnitFacing.Name(view) + "_walk";
            if (walkViews.TryGetValue(key, out var cached)) return cached;
            var texture = Resources.Load<Texture2D>("Art/Units/" + key);
            Sprite[] frames = null;
            if (texture != null)
            {
                texture.filterMode = FilterMode.Point;
                texture.wrapMode = TextureWrapMode.Clamp;
                int size = texture.height;
                int count = Mathf.Max(1, texture.width / size);
                int foot = size;
                if (texture.isReadable)
                {
                    Color32[] px = texture.GetPixels32();
                    for (int y = 0; y < size && foot == size; y++)
                        for (int x = 0; x < texture.width; x++)
                            if (px[y * texture.width + x].a > 0) { foot = y; break; }
                }
                if (foot == size) foot = size / 10;
                var pivot = new Vector2(0.5f, Mathf.Clamp01((foot + 25f) / size));
                frames = new Sprite[count];
                for (int i = 0; i < count; i++)
                    frames[i] = Sprite.Create(texture, new Rect(i * size, 0, size, size), pivot,
                        WalkPixelsPerUnit, 0, SpriteMeshType.FullRect);
            }
            walkViews[key] = frames;
            return frames;
        }

        // Attack vehicles and aircraft at the 50° camera (2026-12-15): Art/Vehicles/<id>/meta.json,
        // unit_<id>_<view>_move.png (square frames in a row), unit_<id>_turret_<dir>.png, unit_<id>_shadow.png.
        // Same pixel size as the infantry walk. Source: docs/design/visual/attack-vehicles-50/STRUCTURE.md.
        [Serializable] class VehiclePivots { public int[] straight; public int[] diagonal; public int[] side; }
        [Serializable] class VehicleMeta
        {
            public int frame_size; public float fps; public int flight_height_px;
            public VehiclePivots hull_pivot; public int[] turret_pivot; public int[] body_y;
        }

        public sealed class VehicleArt
        {
            public float Fps;
            public bool Air;
            public float FlightHeight;      // world units
            public float[] BodyY;           // world units per frame, up is positive
            public Sprite[][] Move;         // [UnitView][frame]
            public Sprite[] Turret;         // order: s se e ne n nw w sw; null if no turret
            public Sprite Shadow;           // aircraft only
            public Sprite Frame(UnitView view, int frame)
            {
                var frames = Move[(int)view] ?? Move[(int)UnitView.Diagonal] ?? Move[(int)UnitView.Straight];
                return frames[((frame % frames.Length) + frames.Length) % frames.Length];
            }
        }

        public static float VehiclePixelsPerUnit => WalkPixelsPerUnit;
        readonly Dictionary<string, VehicleArt> vehicleArt = new Dictionary<string, VehicleArt>(StringComparer.OrdinalIgnoreCase);
        static readonly string[] TurretDirections = { "s", "se", "e", "ne", "n", "nw", "w", "sw" };

        public VehicleArt Vehicle(string unitId)
        {
            if (vehicleArt.TryGetValue(unitId, out var cached)) return cached;
            VehicleArt art = null;
            var json = Resources.Load<TextAsset>("Art/Vehicles/" + unitId + "/meta");
            if (json != null)
            {
                var meta = JsonUtility.FromJson<VehicleMeta>(json.text);
                string folder = "Art/Vehicles/" + unitId + "/unit_" + unitId + "_";
                int size = meta.frame_size;
                art = new VehicleArt
                {
                    Fps = meta.fps > 0f ? meta.fps : 8f,
                    Air = meta.flight_height_px > 0,
                    FlightHeight = meta.flight_height_px / WalkPixelsPerUnit,
                    Move = new Sprite[3][],
                };
                int[][] pivots = { meta.hull_pivot?.straight, meta.hull_pivot?.diagonal, meta.hull_pivot?.side };
                for (int v = 0; v < 3; v++)
                {
                    var texture = LoadPixelTexture(folder + UnitFacing.Name((UnitView)v) + "_move");
                    if (texture == null || pivots[v] == null || pivots[v].Length < 2) continue;
                    int count = Mathf.Max(1, texture.width / size);
                    var frames = new Sprite[count];
                    for (int i = 0; i < count; i++)
                        frames[i] = Sprite.Create(texture, new Rect(i * size, 0, size, size), PixelPivot(pivots[v], size),
                            WalkPixelsPerUnit, 0, SpriteMeshType.FullRect);
                    art.Move[v] = frames;
                }
                int frameCount = art.Move[0]?.Length ?? 4;
                art.BodyY = new float[frameCount];
                for (int i = 0; i < frameCount && meta.body_y != null && i < meta.body_y.Length; i++)
                    art.BodyY[i] = -meta.body_y[i] / WalkPixelsPerUnit;
                if (meta.turret_pivot != null && meta.turret_pivot.Length == 2)
                {
                    art.Turret = new Sprite[8];
                    for (int d = 0; d < 8; d++)
                    {
                        var texture = LoadPixelTexture(folder + "turret_" + TurretDirections[d]);
                        if (texture != null)
                            art.Turret[d] = Sprite.Create(texture, new Rect(0, 0, size, size), PixelPivot(meta.turret_pivot, size),
                                WalkPixelsPerUnit, 0, SpriteMeshType.FullRect);
                    }
                }
                if (art.Air)
                {
                    var texture = LoadPixelTexture(folder + "shadow");
                    // The shadow is drawn flight_height_px below the body: same pivot, placed on the ground point.
                    if (texture != null && pivots[0] != null)
                        art.Shadow = Sprite.Create(texture, new Rect(0, 0, size, size), PixelPivot(pivots[0], size),
                            WalkPixelsPerUnit, 0, SpriteMeshType.FullRect);
                }
                if (art.Move[0] == null && art.Move[1] == null) art = null;
            }
            vehicleArt[unitId] = art;
            return art;
        }

        // Baked death strips (2026-12-16): Art/Deaths/<name>/meta.json + unit_*.png (square frames in a row).
        [Serializable] class DeathMeta { public int frame_size; public int frames; public float fps; public int[] pivot; public string file; }

        public sealed class BakedDeath
        {
            public Sprite[] Frames;
            public float Fps;
            public float Duration => Frames.Length / Fps;
        }

        readonly Dictionary<string, BakedDeath> bakedDeaths = new Dictionary<string, BakedDeath>(StringComparer.OrdinalIgnoreCase);

        public BakedDeath Death(string name)
        {
            if (bakedDeaths.TryGetValue(name, out var cached)) return cached;
            BakedDeath death = null;
            var json = Resources.Load<TextAsset>("Art/Deaths/" + name + "/meta");
            if (json != null)
            {
                var meta = JsonUtility.FromJson<DeathMeta>(json.text);
                string file = string.IsNullOrEmpty(meta.file) ? null : System.IO.Path.GetFileNameWithoutExtension(meta.file);
                var texture = file != null ? LoadPixelTexture("Art/Deaths/" + name + "/" + file) : null;
                if (texture == null)
                    foreach (var t in Resources.LoadAll<Texture2D>("Art/Deaths/" + name)) { texture = t; break; }
                if (texture != null && texture.height < meta.frame_size)
                    Debug.LogWarning("Death strip " + name + " was imported smaller than its frames; raise maxTextureSize.");
                else if (texture != null && meta.frame_size > 0 && meta.pivot != null && meta.pivot.Length == 2)
                {
                    texture.filterMode = FilterMode.Point;
                    texture.wrapMode = TextureWrapMode.Clamp;
                    int size = meta.frame_size, count = Mathf.Max(1, texture.width / size);
                    death = new BakedDeath { Fps = meta.fps > 0f ? meta.fps : 12.5f, Frames = new Sprite[count] };
                    for (int i = 0; i < count; i++)
                        death.Frames[i] = Sprite.Create(texture, new Rect(i * size, 0, size, size), PixelPivot(meta.pivot, size),
                            WalkPixelsPerUnit, 0, SpriteMeshType.FullRect);
                }
            }
            bakedDeaths[name] = death;
            return death;
        }

        static Texture2D LoadPixelTexture(string path)
        {
            var texture = Resources.Load<Texture2D>(path);
            if (texture == null) return null;
            texture.filterMode = FilterMode.Point;
            texture.wrapMode = TextureWrapMode.Clamp;
            return texture;
        }

        // meta.json points use the top-left pixel centre; Unity pivots are normalised from the bottom left.
        static Vector2 PixelPivot(int[] p, int size) => new Vector2((p[0] + 0.5f) / size, (size - p[1] - 0.5f) / size);

        public Sprite TerraFrame(string unitId, string pose, int frame)
        {
            string key = unitId + "_" + pose;
            if (!terraFrames.TryGetValue(key, out var frames))
            {
                var texture = Resources.Load<Texture2D>("Art/Units/terra_" + key);
                if (texture == null) throw new InvalidOperationException("Missing infantry art: " + key);
                texture.filterMode = FilterMode.Point;
                int count = texture.width / 80;
                frames = new Sprite[count];
                for (int i = 0; i < count; i++)
                    frames[i] = Sprite.Create(texture, new Rect(i * 80, 0, 80, 80),
                        new Vector2(0.5f, 0.15f), 80f / 12f, 0, SpriteMeshType.FullRect);
                terraFrames[key] = frames;
            }
            return frames[frame % frames.Length];
        }

        public Sprite GetWalkFrame(string unitId, int frame, int variant = 0) =>
            unitId == "recruit" && variant == 0 ? recruitCrutchFrames[frame] : walkFrames[unitId][frame];

        public Sprite GetAim(string unitId) => aimSprites[unitId];
        public Sprite GetHeadless(string unitId) => headlessSprites[unitId];
        public Sprite GetHelmet(string unitId) => helmetSprites[unitId];
        public Sprite GetSnout(string unitId) => snoutSprites[unitId];
        public Sprite GetCleanSnout(string unitId) => cleanSnouts[unitId];

        public Sprite GetLooseHelmet(string unitId) => GetStaticInfantrySprite(unitId, "loose_helmet", looseHelmets);
        public Sprite GetBareBody(string unitId) => GetStaticInfantrySprite(unitId, "bare", bareBodies);

        Sprite GetStaticInfantrySprite(string unitId, string pose, Dictionary<string, Sprite> cache)
        {
            if (!cache.TryGetValue(unitId, out var sprite))
            {
                var texture = LoadInfantryTexture(unitId, pose);
                sprite = Sprite.Create(texture, new Rect(0, 0, 64, 64), new Vector2(0.5f, 0.5f),
                    64f / 12f, 0, SpriteMeshType.FullRect);
                cache[unitId] = sprite;
            }
            return sprite;
        }

        public Sprite GetFallPose(string unitId, int pose) => fallPoses[unitId][pose];

        readonly Dictionary<string, Sprite[]> infantryFallFrames = new Dictionary<string, Sprite[]>();
        readonly Dictionary<string, Sprite[]> infantryShootFrames = new Dictionary<string, Sprite[]>();

        public Sprite GetInfantryShootFrame(string unitId, int frame, int variant)
        {
            string artId = unitId == "recruit" && variant == 0 ? "recruit_crutch" : unitId;
            if (!infantryShootFrames.TryGetValue(artId, out var frames))
            {
                Texture2D texture = LoadInfantryTexture(artId, "shoot");
                frames = new Sprite[3];
                for (int i = 0; i < frames.Length; i++)
                    frames[i] = Sprite.Create(texture, new Rect(i * 64, 0, 64, 64),
                        new Vector2(0.5f, 0.5f), 64f / 12f, 0, SpriteMeshType.FullRect);
                infantryShootFrames[artId] = frames;
            }
            return frames[frame];
        }
        public Sprite GetInfantryFallFrame(string unitId, int frame)
        {
            if (!infantryFallFrames.TryGetValue(unitId, out var frames))
            {
                Texture2D texture = LoadInfantryTexture(unitId, "fall");
                frames = new Sprite[6];
                for (int i = 0; i < frames.Length; i++)
                    frames[i] = Sprite.Create(texture, new Rect(i * 64, 0, 64, 64),
                        new Vector2(0.5f, 0.5f), 64f / 12f, 0, SpriteMeshType.FullRect);
                infantryFallFrames[unitId] = frames;
            }
            return frames[frame];
        }

        public Sprite GetBareFallFrame(string unitId, int frame)
        {
            string cacheKey = unitId + "_bare";
            if (!infantryFallFrames.TryGetValue(cacheKey, out var frames))
            {
                Texture2D texture = LoadInfantryTexture(unitId, "bare_fall");
                frames = new Sprite[6];
                for (int i = 0; i < frames.Length; i++)
                    frames[i] = Sprite.Create(texture, new Rect(i * 64, 0, 64, 64),
                        new Vector2(0.5f, 0.5f), 64f / 12f, 0, SpriteMeshType.FullRect);
                infantryFallFrames[cacheKey] = frames;
            }
            return frames[frame];
        }


        // Draw the limbs first. Use the unit art for the cloth and helmet.
        Sprite[] BuildFallPoses(Color32[] idle)
        {
            const int size = 64;
            var frames = new Sprite[3];
            for (int pose = 0; pose < frames.Length; pose++)
            {
                bool kneel = pose == 0;
                bool back = pose == 2;
                var pixels = new Color32[size * size];
                Color32 edge = Palette[1];
                Color32 boot = Palette[3];
                Color32 cloth = Palette[7];
                Color32 webbing = Palette[9];
                int facing = back ? 1 : -1;

                // All coordinates start at the hips. Positive Y points toward the head.
                System.Action<int, int, int, int, int, Color32, bool> Stroke = (x1, y1, x2, y2, radius, fill, fabric) =>
                {
                    Vector2 a = new Vector2(32 + x1, 31 + facing * y1);
                    Vector2 b = new Vector2(32 + x2, 31 + facing * y2);
                    Vector2 line = b - a;
                    for (int y = Mathf.Max(0, (int)Mathf.Min(a.y, b.y) - radius);
                         y <= Mathf.Min(63, (int)Mathf.Max(a.y, b.y) + radius); y++)
                    for (int x = Mathf.Max(0, (int)Mathf.Min(a.x, b.x) - radius);
                         x <= Mathf.Min(63, (int)Mathf.Max(a.x, b.x) + radius); x++)
                    {
                        Vector2 delta = new Vector2(x, y) - a;
                        float t = Mathf.Clamp01(Vector2.Dot(delta, line) / Mathf.Max(1f, line.sqrMagnitude));
                        float distance = (delta - t * line).sqrMagnitude;
                        if (distance > radius * radius) continue;
                        Color32 color = fabric ? idle[(13 + y % 8) * size + 25 + x % 14] : fill;
                        if (color.a < 200) color = fill;
                        pixels[y * size + x] = distance > (radius - 1) * (radius - 1) ? edge : color;
                    }
                };

                int leftFoot = kneel ? -5 : -23;
                int rightFoot = kneel ? -6 : -19;
                int leftX = kneel ? -10 : back ? -14 : -8;
                Stroke(-4, -2, -8, -10, 4, cloth, true);
                Stroke(-8, -10, leftX, leftFoot, 3, cloth, true);
                Stroke(leftX, leftFoot, leftX - 2, leftFoot - 2, 3, boot, false);
                Stroke(4, -2, 9, -10, 4, cloth, true);
                Stroke(9, -10, 12, rightFoot, 3, cloth, true);
                Stroke(12, rightFoot, 14, rightFoot - 2, 3, boot, false);
                Stroke(-7, 9, -15, back ? 4 : 12, 3, cloth, true);
                Stroke(-15, back ? 4 : 12, kneel ? -12 : -19, back ? 8 : 18, 2, webbing, false);
                Stroke(7, 9, kneel ? 12 : 17, back ? 6 : 11, 3, cloth, true);
                Stroke(kneel ? 12 : 17, back ? 6 : 11, kneel ? 10 : 19, back ? 1 : 19, 2, webbing, false);
                Stroke(0, -2, 0, 8, 8, cloth, true);
                if (back)
                {
                    Stroke(-5, 10, 5, 1, 2, webbing, false);
                    Stroke(-5, 0, 5, 0, 2, boot, false);
                }
                else Stroke(-1, 2, -1, 8, 5, Palette[5], false);

                // Map the helmet crown from the idle sprite onto the lowered head.
                int headY = kneel ? 11 : 17;
                for (int y = -7; y <= 7; y++)
                for (int x = -8; x <= 8; x++)
                {
                    int r = x * x * 49 + y * y * 64;
                    if (r > 3136) continue;
                    Color32 c = idle[(45 + y) * size + 32 + x];
                    pixels[(31 + facing * headY + y) * size + 32 + x] =
                        r > 2450 ? edge : c.a > 200 ? c : cloth;
                }
                if (back) Stroke(-2, headY - 4, 2, headY - 4, 2, Palette[14], false);

                var texture = new Texture2D(size, size, TextureFormat.RGBA32, false);
                texture.filterMode = FilterMode.Point;
                texture.wrapMode = TextureWrapMode.Clamp;
                texture.SetPixels32(pixels);
                texture.Apply(false, true);
                infantryTextures.Add(texture);
                frames[pose] = Sprite.Create(texture, new Rect(0, 0, size, size),
                    new Vector2(0.5f, 0.5f), size / 12f, 0, SpriteMeshType.FullRect);
            }
            return frames;
        }

        Texture2D LoadInfantryTexture(string unitId, string pose)
        {
            var asset = Resources.Load<TextAsset>("Art/Units/infantry_" + unitId + "_" + pose);
            if (asset == null) throw new InvalidOperationException("Missing infantry art: " + unitId + " " + pose);
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            if (!texture.LoadImage(Convert.FromBase64String(asset.text.Trim())))
                throw new InvalidDataException("Invalid infantry art: " + unitId + " " + pose);
            texture.filterMode = FilterMode.Point;
            texture.wrapMode = TextureWrapMode.Clamp;
            infantryTextures.Add(texture);
            return texture;
        }

        public bool TryGet(string unitId, out Sprite sprite)
        {
            sprite = DemoSprite(unitId + "_straight") ?? DemoSprite(unitId + "_idle")
                ?? DemoSprite(unitId + "_walk_01");
            return sprite != null || byId.TryGetValue(unitId, out sprite);
        }

        public Sprite Get(string unitId)
        {
            if (!byId.TryGetValue(unitId, out var sprite))
                throw new KeyNotFoundException("Unit art is missing for id " + unitId);
            return sprite;
        }

        public void Dispose()
        {
            if (headlessRecruitDeath != null)
                foreach (var sprite in headlessRecruitDeath) if (sprite != null) UnityEngine.Object.Destroy(sprite);
            if (approvedWounds != null)
                foreach (var sprite in approvedWounds) if (sprite != null) UnityEngine.Object.Destroy(sprite);
            if (approvedRecruitDeath != null)
                foreach (var sprite in approvedRecruitDeath) UnityEngine.Object.Destroy(sprite);
            foreach (var frames in terraFrames.Values)
                foreach (var sprite in frames) UnityEngine.Object.Destroy(sprite);
            terraFrames.Clear();
            foreach (var frames in walkViews.Values)
                if (frames != null) foreach (var sprite in frames) UnityEngine.Object.Destroy(sprite);
            walkViews.Clear();
            foreach (var art in vehicleArt.Values)
            {
                if (art == null) continue;
                foreach (var frames in art.Move)
                    if (frames != null) foreach (var sprite in frames) UnityEngine.Object.Destroy(sprite);
                if (art.Turret != null) foreach (var sprite in art.Turret) if (sprite != null) UnityEngine.Object.Destroy(sprite);
                if (art.Shadow != null) UnityEngine.Object.Destroy(art.Shadow);
            }
            vehicleArt.Clear();
            foreach (var death in bakedDeaths.Values)
                if (death != null) foreach (var sprite in death.Frames) UnityEngine.Object.Destroy(sprite);
            bakedDeaths.Clear();
            foreach (var frames in infantryShootFrames.Values)
                foreach (var frame in frames) UnityEngine.Object.Destroy(frame);
            infantryShootFrames.Clear();
            if (recruitCrutchFrames != null)
                foreach (var frame in recruitCrutchFrames) UnityEngine.Object.Destroy(frame);
            foreach (var sprite in cleanSnouts.Values) UnityEngine.Object.Destroy(sprite);
            foreach (var sprite in looseHelmets.Values) UnityEngine.Object.Destroy(sprite);
            foreach (var sprite in bareBodies.Values) UnityEngine.Object.Destroy(sprite);
            foreach (var frames in infantryFallFrames.Values)
                foreach (var frame in frames) UnityEngine.Object.Destroy(frame);
            infantryFallFrames.Clear();
            foreach (var poses in fallPoses.Values)
                foreach (var pose in poses) UnityEngine.Object.Destroy(pose);
            fallPoses.Clear();
            foreach (var sprite in headlessSprites.Values) if (sprite != null) UnityEngine.Object.Destroy(sprite);
            foreach (var sprite in helmetSprites.Values) if (sprite != null) UnityEngine.Object.Destroy(sprite);
            foreach (var sprite in snoutSprites.Values) if (sprite != null) UnityEngine.Object.Destroy(sprite);
            headlessSprites.Clear();
            helmetSprites.Clear();
            snoutSprites.Clear();
            foreach (var sprite in aimSprites.Values)
                if (sprite != null) UnityEngine.Object.Destroy(sprite);
            aimSprites.Clear();
            foreach (var texture in infantryTextures)
                if (texture != null) UnityEngine.Object.Destroy(texture);
            infantryTextures.Clear();
            foreach (var frames in walkFrames.Values)
                foreach (var frame in frames)
                    if (frame != null) UnityEngine.Object.Destroy(frame);
            walkFrames.Clear();
            foreach (var texture in walkTextures)
                if (texture != null) UnityEngine.Object.Destroy(texture);
            walkTextures.Clear();
            foreach (var sprite in byId.Values)
                if (sprite != null) UnityEngine.Object.Destroy(sprite);
            byId.Clear();
            foreach (var sprite in demoSprites.Values)
                if (sprite != null) UnityEngine.Object.Destroy(sprite);
            demoSprites.Clear();
            if (atlasTexture != null) UnityEngine.Object.Destroy(atlasTexture);
            atlasTexture = null;
        }
    }
}
