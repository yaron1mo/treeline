using System;
using System.Collections.Generic;
using UnityEngine;
using Treeline.Sim;

namespace Treeline.Render
{
    /// <summary>
    /// Top-down unit art layer. In preview: displays the 23 real unit IDs in two loose groups,
    /// without modifying or pretending to run combat. In game: BindBattle reads live Sim positions.
    /// Visual allegiance is subtle (uniform + sleeve tape), not blue/red body tint.
    /// </summary>
    public sealed class BattlefieldUnitLayer : MonoBehaviour
    {
        sealed class Visual
        {
            public GameObject Root;
            public SpriteRenderer Body;
            public SpriteRenderer Shadow;
            public SpriteRenderer Turret;
            public string UnitId;
            public Vector2 Previous;
            public float WalkPhase;
            public float MotionAge;
            public int WalkVariant;
            public UnitView View;   // drawn view picked by UnitFacing from the move direction
            public bool Flip;
            public UnitSpriteAtlas.VehicleArt Vehicle;   // 50° vehicle/aircraft art, null for other units
            public UnitSpriteAtlas.BakedDeath Baked;     // baked death strip (approved art), null for code-driven deaths
            public int TurretDirection;
            public float ShotUntil;
            public SpriteRenderer MuzzleFlash;
            public Vector2 BloodDirection;
            public float DeathStarted;
            public bool ApprovedFall;
            public bool MachineGunFall;
            public bool Headshot;
            public string DeathGroup;   // DeathLook group from the Sim death event (death set 2026-12-16), null = none
            public bool Explosive;
            public SpriteRenderer[] Wounds;
            public int DeathVariant;
            public bool HelmetComesOff;
            public Vector3 HelmetLanding;
            public SpriteRenderer Spirit;
            public Transform Helmet;
            public Transform Snout;
        }

        sealed class BloodMark
        {
            public GameObject Root;
            public float CreatedAt;
            public Transform[] Drops;
            public Vector3[] Targets;
            public Vector3[] Scales;
        }

        sealed class DetachedSnout
        {
            public GameObject Root;
            public float CreatedAt;
        }

        sealed class Debris
        {
            public GameObject Root;
            public Transform Shadow;
            public SpriteRenderer Body;
            public Vector3 Position;
            public Vector2 Velocity;
            public float Height, VerticalSpeed, Spin, Age;
            public bool Landed;
        }
        readonly List<Debris> debris = new List<Debris>();
        readonly List<Vector3> splatLocations = new List<Vector3>();
        readonly Dictionary<string, Sprite> goreSprites = new Dictionary<string, Sprite>();
        const int MaxDebris = 160;
        static readonly string[] VehicleDirections = { "s", "se", "e", "ne", "n", "nw", "w", "sw" };

        readonly Dictionary<int, Visual> live = new Dictionary<int, Visual>();
        readonly List<int> missing = new List<int>();
        readonly List<Visual> showroom = new List<Visual>();
        readonly List<Visual> falling = new List<Visual>();
        readonly List<GameObject> corpses = new List<GameObject>();
        readonly List<BloodMark> bloodMarks = new List<BloodMark>();
        readonly List<DetachedSnout> detachedSnouts = new List<DetachedSnout>();
        const string BloodSetting = "Treeline.BloodEnabled";
        bool bloodEnabled;
        Texture2D bloodTexture;
        Sprite bloodSprite;
        Texture2D gooTexture;
        Sprite gooSprite;
        Texture2D spiritTexture;
        Sprite spiritSprite;
        Texture2D muzzleTexture;
        Sprite muzzleSprite;

        UnitSpriteAtlas sprites;
        Battle battle;
        BattlefieldEffects effects;
        readonly Dictionary<int, float> previousShotTimes = new Dictionary<int, float>();
        readonly Dictionary<int, Projectile> priorProjectiles = new Dictionary<int, Projectile>();
        readonly Dictionary<int, DeathEvent> pendingDeaths = new Dictionary<int, DeathEvent>();
        readonly Dictionary<int, Attacker> priorAttackers = new Dictionary<int, Attacker>();
        readonly List<int> gone = new List<int>();
        float dustClock;
        float lastShotClock;
        int killStreak;
        float lastKillTime = -100f;
        float streakDisplayUntil;
        string streakLabel;
        GUIStyle streakStyle;
        float widthMetres = 200f, heightMetres = 400f;
        bool showCatalog = true;
        bool ready;
        bool deathPreview;

        public void Initialize(float width, float height)
        {
            widthMetres = width;
            heightMetres = height;
            bloodEnabled = PlayerPrefs.GetInt(BloodSetting, 1) == 1;
            if (sprites == null)
            {
                try { sprites = new UnitSpriteAtlas(); }
                catch (Exception ex) { Debug.LogError("Unit atlas could not load: " + ex); return; }
            }
            ClearVisuals();
            ready = true;
            // The owning BattlefieldPreview decides if this is an art catalog or a real match.
            // Do not create demo squads here: Destroy() is deferred until end-of-frame in Unity.
        }

        /// <summary>
        /// Hook for a future Game bridge. Reads battle state only; never calls Sim commands.
        /// If bound, the catalog is hidden automatically and actual combat units are shown.
        /// </summary>
        public void BindEffects(BattlefieldEffects value) { effects = value; }

        public void BindBattle(Battle current)
        {
            if (battle == current) return;
            ClearVisuals();
            previousShotTimes.Clear();
            priorProjectiles.Clear();
            priorAttackers.Clear();
            pendingDeaths.Clear();
            dustClock = 0f;
            lastShotClock = 0f;
            killStreak = 0;
            lastKillTime = -100f;
            streakDisplayUntil = 0f;
            streakLabel = null;
            battle = current;
            ShowPreview(current == null && showCatalog);
        }

        public void RecordDeath(DeathEvent death) { pendingDeaths[death.AttackerId] = death; }

        public bool CatalogEnabled => showCatalog;

        // Direction catalog (2026-12-14): each attacker walks in 8 directions through the normal Sync path,
        // so a capture shows the views the game really picks. Columns: S, SW, W, NW, N, NE, E, SE.
        public static readonly string[] DirectionCatalogIds =
        {
            "recruit", "regular", "special_forces", "armoured_recruit", "commander",
            "fpv", "recon_uav", "one_way_drone", "helicopter",
            "old_tank", "modern_tank", "ifv", "mrap", "buggy", "motorbike", "van"
        };
        bool directionCatalog;
        float directionCatalogStart;

        public void StartDirectionCatalog()
        {
            ClearVisuals();
            for (int i = 0; i < showroom.Count; i++)
                if (showroom[i].Root != null) Destroy(showroom[i].Root);
            showroom.Clear();
            directionCatalog = true;
            directionCatalogStart = Time.time;
        }

        void UpdateDirectionCatalog()
        {
            float t = Time.time - directionCatalogStart;
            float cellW = widthMetres / 8f;
            float cellH = heightMetres / (DirectionCatalogIds.Length + 1);
            for (int row = 0; row < DirectionCatalogIds.Length; row++)
                for (int col = 0; col < 8; col++)
                {
                    float a = col * 45f * Mathf.Deg2Rad;            // 0 = down the screen, then clockwise to the left
                    var dir = new Vector2(-Mathf.Sin(a), Mathf.Cos(a));
                    float travel = Mathf.Repeat(t * 2.5f, cellH * 0.5f) - cellH * 0.25f;
                    var centre = new Vector2((col + 0.5f) * cellW, (row + 1f) * cellH);
                    int key = 900000 + row * 8 + col;
                    // On the jump back to the start, keep the move direction (no one-frame turn).
                    if (live.TryGetValue(key, out var v) && Vector2.Dot(centre + dir * travel - v.Previous, dir) < 0f)
                        v.Previous = centre + dir * (travel - 0.01f);
                    Sync(key, DirectionCatalogIds[row], centre + dir * travel, true);
                }
        }

        public void ShowPreview(bool enabled)
        {
            showCatalog = enabled;
            for (int i = 0; i < showroom.Count; i++)
                if (showroom[i].Root != null) Destroy(showroom[i].Root);
            showroom.Clear();

            if (!ready || !enabled || battle != null) return;
            for (int i = 0; i < UnitSpriteAtlas.Ids.Length; i++)
            {
                string id = UnitSpriteAtlas.Ids[i];
                bool attacking = i < 14;
                int ordinal = attacking ? i : i - 14;
                int col = attacking ? ordinal % 7 : ordinal % 5;
                int row = attacking ? ordinal / 7 : ordinal / 5;

                float x = attacking ? 17f + col * 27.5f : 27f + col * 35f;
                float y = attacking ? (107f + row * 42f) : (292f + row * 52f);
                // These sample positions are layout only; no pathfinding or hit testing is used.
                Visual visual = Spawn(id, -1, new Vector2(x, y), attacking);
                if (visual != null) showroom.Add(visual);
            }
        }

        Visual Spawn(string unitId, int key, Vector2 location, bool attacker)
        {
            if (sprites == null || !sprites.TryGet(unitId, out var sprite)) return null;

            var root = new GameObject("Unit " + unitId + (key > 0 ? " #" + key : ""));
            root.transform.SetParent(transform, false);
            root.transform.localPosition = World(location);
            float scale = DisplayScale(unitId);
            root.transform.localScale = Vector3.one * scale;

            var silhouette = new GameObject("Shadow");
            silhouette.transform.SetParent(root.transform, false);
            silhouette.transform.localPosition = new Vector3(0.8f, -0.8f, 0f);
            var srShadow = silhouette.AddComponent<SpriteRenderer>();
            srShadow.sprite = sprite;
            srShadow.sortingOrder = 18;
            srShadow.color = new Color(0.08f, 0.12f, 0.09f, 0.31f);
            if (unitId == "recruit" || unitId == "regular" || unitId == "special_forces")
                silhouette.SetActive(false);

            var shape = new GameObject("Pixel-lite sprite");
            shape.transform.SetParent(root.transform, false);
            var sr = shape.AddComponent<SpriteRenderer>();
            sr.sprite = sprites.WalkView(unitId, UnitView.Straight, 0) ?? sprite;
            sr.sortingOrder = 19;
            sr.color = Color.white;
            if (unitId == "helicopter" || unitId == "one_way_drone" || unitId == "recon_uav" || unitId == "fpv")
            {
                shape.transform.localPosition = new Vector3(0f, 3f, 0f);
                silhouette.transform.localPosition = new Vector3(1f, -1f, 0f);
            }

            SpriteRenderer turret = null;
            var turretSprite = sprites.DemoSprite(unitId + "_turret_n");
            if (turretSprite != null)
            {
                var turretObject = new GameObject("Turret");
                turretObject.transform.SetParent(root.transform, false);
                turret = turretObject.AddComponent<SpriteRenderer>();
                turret.sprite = turretSprite;
                turret.sortingOrder = 20;
                sr.sprite = sprites.DemoSprite(unitId + "_hull_straight") ?? sprite;
                srShadow.sprite = sr.sprite;
            }

            var vehicle = sprites.Vehicle(unitId);
            if (vehicle != null)
            {
                // 50° art: one pixel size for all attackers; the sprite pivot is the ground point (or the point above it).
                root.transform.localScale = Vector3.one * InfantryScale;
                sr.sprite = vehicle.Frame(UnitView.Straight, 0);
                shape.transform.localPosition = new Vector3(0f, vehicle.FlightHeight, 0f);
                if (vehicle.Air)
                {
                    srShadow.sprite = vehicle.Shadow != null ? vehicle.Shadow : sr.sprite;
                    srShadow.color = vehicle.Shadow != null ? Color.white : new Color(0.08f, 0.12f, 0.09f, 0.31f);
                    silhouette.transform.localPosition = Vector3.zero;
                }
                else
                {
                    srShadow.sprite = sr.sprite;
                    silhouette.transform.localPosition = new Vector3(0.25f, -0.25f, 0f);
                }
                if (turret != null) { Destroy(turret.gameObject); turret = null; }
                if (vehicle.Turret != null)
                {
                    var turretObject = new GameObject("Turret");
                    turretObject.transform.SetParent(shape.transform, false);
                    turret = turretObject.AddComponent<SpriteRenderer>();
                    turret.sprite = vehicle.Turret[0];
                    turret.sortingOrder = 20;
                }
            }

            return new Visual {
                Root = root,
                Body = sr,
                Shadow = srShadow,
                Turret = turret,
                Vehicle = vehicle,
                UnitId = unitId,
                Previous = location,
                WalkPhase = key * 1.7f,
                WalkVariant = unitId == "recruit" && key > 0 ? key % 5 : 0
            };
        }

        // Art pixels per field metre for all 50 px-family art (infantry, vehicles). 3.975 = the old 1.3417 scale.
        // The pixel-perfect scale test (2026-12-15) sets 4, 3 or 2.7 (AgentTools -agentArtPpm).
        public static float ArtPixelsPerMetre = 3.975f;
        static float InfantryScale => UnitSpriteAtlas.VehiclePixelsPerUnit / ArtPixelsPerMetre;

        static float DisplayScale(string id)
        {
            if (id == "recruit" || id == "regular" || id == "special_forces"
                || id == "armoured_recruit" || id == "commander") return InfantryScale;
            if (id == "old_tank" || id == "modern_tank") return 0.86f;
            if (id == "helicopter" || id == "one_way_drone") return 1.0f;
            if (id == "ifv" || id == "mrap" || id == "van") return 0.72f;
            if (id == "buggy" || id == "motorbike") return 0.55f;
            if (id == "air_defence") return 0.68f;
            if (id == "fpv" || id == "recon_uav" || id == "recon_drone") return 0.39f;
            if (id == "mortar" || id == "anti_tank") return 0.45f;
            return 0.40f;
        }

        Vector3 World(Vector2 loc) => new Vector3(
            loc.x - widthMetres * 0.5f, heightMetres * 0.5f - loc.y, 0f);

        void Update()
        {
            if (!ready || (battle == null && !deathPreview && !directionCatalog)) return;

            UpdateDebris(Time.deltaTime);
            if (directionCatalog) { UpdateDirectionCatalog(); return; }
            if (corpses.Count > 80)
            {
                var oldest = corpses[0];
                if (oldest == null) corpses.RemoveAt(0);
                else
                {
                    var renderer = oldest.GetComponentInChildren<SpriteRenderer>();
                    if (renderer != null)
                    {
                        Color color = renderer.color;
                        color.a -= Time.deltaTime;
                        renderer.color = color;
                        if (color.a <= 0f) { Destroy(oldest); corpses.RemoveAt(0); }
                    }
                    else { Destroy(oldest); corpses.RemoveAt(0); }
                }
            }

            for (int i = bloodMarks.Count - 1; i >= 0; i--)
            {
                BloodMark mark = bloodMarks[i];
                float age = Time.time - mark.CreatedAt;
                if (!bloodEnabled || age >= 15f)
                {
                    Destroy(mark.Root);
                    bloodMarks.RemoveAt(i);
                    continue;
                }
                float travel = Mathf.SmoothStep(0f, 1f, age / 0.24f);
                for (int d = 0; d < mark.Drops.Length; d++)
                    if (mark.Drops[d] != null)
                    {
                        mark.Drops[d].localPosition = mark.Targets[d] * travel;
                        mark.Drops[d].localScale = mark.Scales[d] * travel;
                    }
            }

            for (int i = detachedSnouts.Count - 1; i >= 0; i--)
            {
                if (Time.time - detachedSnouts[i].CreatedAt < 10f) continue;
                if (detachedSnouts[i].Root != null) Destroy(detachedSnouts[i].Root);
                detachedSnouts.RemoveAt(i);
            }

            for (int i = falling.Count - 1; i >= 0; i--)
            {
                Visual fallen = falling[i];
                float elapsed = Time.time - fallen.DeathStarted;
                UpdateFallPose(fallen, elapsed);
                float duration = fallen.Baked != null ? Mathf.Max(2f, fallen.Baked.Duration + 0.1f) : 2f;
                if (elapsed >= duration)
                {
                    if (fallen.Spirit != null) Destroy(fallen.Spirit.gameObject);
                    corpses.Add(fallen.Root);
                    if (corpses.Count > 160)
                    {
                        if (corpses[0] != null) Destroy(corpses[0]);
                        corpses.RemoveAt(0);
                    }
                    falling.RemoveAt(i);
                }
            }

            if (battle == null) return;
            missing.Clear();
            foreach (int key in live.Keys) missing.Add(key);

            foreach (var a in battle.Attackers)
                Sync(a.Id, a.Def.Id, new Vector2(a.X, a.Y), true);
            foreach (var d in battle.Defenders)
                Sync(d.Id, d.Def.Id, new Vector2(d.X, d.Y), false);
            foreach (var drone in battle.Drones)
            {
                // The Body ID identifies the flying object; the operator's Def is not the sprite.
                string id = drone.Body != null && drone.Body.Id == "fpv" ? "fpv" : "recon_uav";
                Sync(drone.Id, id, new Vector2(drone.X, drone.Y), false);
            }

            UpdateCombatVisuals();

            // These keys are no longer alive. Remove their sprites without touching Sim.
            foreach (int key in missing)
                if (live.TryGetValue(key, out var visual))
                {
                    Destroy(visual.Root);
                    live.Remove(key);
                }
        }

        void UpdateCombatVisuals()
        {
            if (effects == null) return;

            if (battle.RoundTime < lastShotClock)
            {
                previousShotTimes.Clear();
                killStreak = 0;
                lastKillTime = -100f;
                streakLabel = null;
            }
            lastShotClock = battle.RoundTime;

            // Traces are owned by Sim and last 1.5s. Trigger each muzzle flash once only.
            foreach (var trace in battle.ShotTraces)
            {
                if (previousShotTimes.TryGetValue(trace.ShooterId, out float fired) &&
                    fired >= trace.FiredAt - 0.0001f) continue;
                previousShotTimes[trace.ShooterId] = trace.FiredAt;
                if (!trace.ByAttacker && live.TryGetValue(trace.ShooterId, out var defender))
                    defender.ShotUntil = Time.time + 0.3f;
                if (trace.ByAttacker && live.TryGetValue(trace.ShooterId, out var shooter) &&
                    (shooter.UnitId == "recruit" || shooter.UnitId == "regular" || shooter.UnitId == "special_forces"))
                    BeginInfantryShot(shooter);
                else
                    effects.MuzzleFlash(new Vector2(trace.FromX, trace.FromY));
            }

            // Shells/missiles are live projectile objects. They disappear on impact.
            gone.Clear();
            foreach (var pair in priorProjectiles) gone.Add(pair.Key);
            foreach (var projectile in battle.Projectiles)
            {
                priorProjectiles[projectile.Id] = projectile;
                gone.Remove(projectile.Id);
            }
            foreach (int key in gone)
            {
                Projectile impact = priorProjectiles[key];
                float radius = impact.Weapon == null ? 5f :
                    Mathf.Clamp(impact.Weapon.BlastRadiusM, 3f, 16f);
                effects.Explosion(new Vector2(impact.X, impact.Y), radius);
                priorProjectiles.Remove(key);
            }

            // A removed vehicle only gets a wreck cloud when Sim has marked it dead.
            gone.Clear();
            foreach (var pair in priorAttackers) gone.Add(pair.Key);
            dustClock += Time.deltaTime;
            int dustCount = 0;
            foreach (var attacker in battle.Attackers)
            {
                priorAttackers[attacker.Id] = attacker;
                gone.Remove(attacker.Id);
                if (dustClock >= 0.32f && dustCount < 8 &&
                    attacker.Class == UnitClass.Vehicle &&
                    (attacker.VX * attacker.VX + attacker.VY * attacker.VY) > 0.2f)
                {
                    effects.VehicleDust(new Vector2(attacker.X, attacker.Y));
                    dustCount++;
                }
            }
            if (dustClock >= 0.32f) dustClock = 0f;
            foreach (int key in gone)
            {
                Attacker former = priorAttackers[key];
                if (!former.Alive && former.Hp <= 0f) RegisterKill(battle.RoundTime);
                if (!former.Alive && former.Class == UnitClass.Vehicle)
                {
                    Vector2 point = new Vector2(former.X, former.Y);
                    effects.Explosion(point, 4f);
                    effects.WreckSmoke(point);
                }
                else if (!former.Alive && former.Hp <= 0f && former.Class == UnitClass.Infantry &&
                    live.TryGetValue(key, out var fallen) &&
                    (fallen.UnitId == "recruit" || fallen.UnitId == "regular" || fallen.UnitId == "special_forces"))
                {
                    fallen.BloodDirection = pendingDeaths.TryGetValue(key, out var death)
                        ? new Vector2(death.DirX, -death.DirY) : FindImpactDirection(former);
                    if (fallen.UnitId == "recruit" && pendingDeaths.TryGetValue(key, out var hit))
                    {
                        fallen.MachineGunFall = hit.Cause == DeathCause.MachineGun;
                        fallen.Headshot = hit.Cause == DeathCause.Sniper && hit.Region == DeathRegion.Head;
                        fallen.DeathGroup = DeathLook.Group(hit);
                        fallen.Explosive = hit.Cause == DeathCause.Explosive;
                        fallen.ApprovedFall = hit.Cause == DeathCause.Rifle || hit.Cause == DeathCause.Sniper || fallen.MachineGunFall || fallen.Explosive;
                    }
                    BeginFall(fallen, key);
                }
                priorAttackers.Remove(key);
                pendingDeaths.Remove(key);
            }
            // A unit can spawn and die between two render frames.
            foreach (var hit in pendingDeaths.Values)
            {
                if (hit.UnitId != "recruit") continue;
                Visual fallen = Spawn(hit.UnitId, hit.AttackerId, new Vector2(hit.X, hit.Y), true);
                if (fallen == null) continue;
                fallen.BloodDirection = new Vector2(hit.DirX, -hit.DirY);
                fallen.Headshot = hit.Cause == DeathCause.Sniper && hit.Region == DeathRegion.Head;
                fallen.DeathGroup = DeathLook.Group(hit);
                fallen.MachineGunFall = hit.Cause == DeathCause.MachineGun;
                fallen.Explosive = hit.Cause == DeathCause.Explosive;
                fallen.ApprovedFall = true;
                BeginFall(fallen, hit.AttackerId);
            }
            pendingDeaths.Clear();
        }

        public void StartDeathPreview()
        {
            Initialize(100f, 40f);
            deathPreview = true;
            ShowPreview(false);
            for (int i = 0; i < 4; i++) ResetPreviewRecruit(i);
        }

        void ResetPreviewRecruit(int index)
        {
            int key = -100 - index;
            if (live.TryGetValue(key, out var previous) && previous.Root != null) Destroy(previous.Root);
            var visual = Spawn("recruit", key, new Vector2(20f + index * 20f, 20f), true);
            if (visual != null) live[key] = visual;
        }

        public void PreviewDeath(int index)
        {
            if (index < 0 || index > 3) return;
            int key = -100 - index;
            if (!live.TryGetValue(key, out var fallen))
            {
                ResetPreviewRecruit(index);
                if (!live.TryGetValue(key, out fallen)) return;
            }
            fallen.BloodDirection = Vector2.right;
            fallen.ApprovedFall = true;
            fallen.MachineGunFall = index == 1;
            fallen.Headshot = index == 2;
            fallen.Explosive = index == 3;
            BeginFall(fallen, key);
        }

        // Drawn variants of each death group (Art/Deaths/recruit_<variant>_<view>/). A variant whose art is missing is skipped.
        static readonly Dictionary<string, string[]> DeathVariants = new Dictionary<string, string[]>
        {
            { DeathLook.SniperHead, new[] { "headshot" } },
            { DeathLook.SniperBody, new[] { "sniper_body" } },
            { DeathLook.BulletHead, new[] { "headshot" } },
            { DeathLook.BulletBody, new[] { "fall_back", "fall_face" } },
            { DeathLook.BlastFar, new[] { "blast_far" } },
            { DeathLook.BlastNear, new[] { "blast_near" } },
            { DeathLook.BlastCentre, new[] { "blast_centre_char", "blast_centre_torn" } },
            { DeathLook.Fpv, new[] { "fpv_split", "fpv_burn" } },
        };

        readonly List<UnitSpriteAtlas.BakedDeath> variantPick = new List<UnitSpriteAtlas.BakedDeath>(4);

        UnitSpriteAtlas.BakedDeath PickBakedDeath(string group, UnitView view)
        {
            if (string.IsNullOrEmpty(group) || !DeathVariants.TryGetValue(group, out var names)) return null;
            string suffix = view == UnitView.Straight ? "_straight" : "_diagonal";
            variantPick.Clear();
            foreach (var name in names)
            {
                var death = sprites.Death("recruit_" + name + suffix);
                if (death != null) variantPick.Add(death);
            }
            return variantPick.Count == 0 ? null : variantPick[UnityEngine.Random.Range(0, variantPick.Count)];
        }

        void BeginFall(Visual fallen, int key)
        {
            if (fallen.MuzzleFlash != null) fallen.MuzzleFlash.enabled = false;
            fallen.DeathStarted = Time.time;
            // Approved sniper headshot (stage-1 entry B, 2026-12-16): a baked strip with helmet arc, rifle,
            // chunks and goo. The diagonal art faces south-west; the unit's walk flip mirrors it.
            // Ground point of the strip = walk pivot (25 px above the feet), so the body does not jump.
            // Death set (2026-12-16): the Sim group picks a random drawn variant; groups with no art yet fall back to
            // the older code-driven deaths below.
            string group = fallen.DeathGroup ?? (fallen.Headshot ? DeathLook.SniperHead : null);
            var baked = fallen.UnitId == "recruit" ? PickBakedDeath(group, fallen.View) : null;
            if (baked != null)
            {
                fallen.Baked = baked;
                fallen.Body.sprite = baked.Frames[0];
                fallen.Body.transform.localPosition = Vector3.zero;
                fallen.Body.transform.localRotation = Quaternion.identity;
                // Blast art throws the body to the screen left (blast at the lower right); mirror when pushed right.
                fallen.Body.flipX = DeathLook.IsBlast(group) && fallen.BloodDirection.sqrMagnitude > 0.001f
                    ? fallen.BloodDirection.x > 0f : fallen.Flip;
                if (fallen.Shadow != null) fallen.Shadow.enabled = false;
                falling.Add(fallen);
                live.Remove(key);
                return;
            }
            if (fallen.ApprovedFall)
            {
                fallen.Spirit = CreateSpirit(fallen.Root.transform);
                fallen.Spirit.gameObject.SetActive(false);
                fallen.Body.sprite = fallen.Explosive ? GoreSprite("lower-body") : fallen.Headshot ? sprites.HeadlessRecruitDeath(0) : sprites.ApprovedRecruitDeath(0);
                if (fallen.Explosive)
                {
                    Vector3 origin = fallen.Root.transform.localPosition;
                    Vector2 away = fallen.BloodDirection.sqrMagnitude > 0.001f ? fallen.BloodDirection.normalized : Vector2.up;
                    Vector2 side = new Vector2(-away.y, away.x);
                    ThrowPart("upper-body-rifle", origin, away + side * 0.3f, 4f, key);
                    ThrowPart("helmet", origin, away - side * 0.5f, 5f, key + 1);
                    ThrowPart("rifle", origin, away + side, 4.5f, key + 2);
                    string[] chunks = { "chunk-01", "chunk-02-bone", "chunk-03-cloth", "chunk-04-snout", "chunk-05", "chunk-06-bone" };
                    for (int i = 0; i < chunks.Length; i++)
                        ThrowPart(chunks[i], origin, away + side * ((i - 2.5f) * 0.35f), 2f + i * 0.4f, key + i);
                }
                if (fallen.Headshot)
                {
                    Vector3 origin = fallen.Root.transform.localPosition + Vector3.up * 2f;
                    if (bloodEnabled) AddGooPuff(origin, fallen.BloodDirection);
                    ThrowPart("helmet", origin, new Vector2(1f, 1f), 5f, key);
                    for (int i = 0; i < 4; i++)
                        ThrowPart(i % 2 == 0 ? "chunk-01" : "chunk-02-bone", origin,
                            new Vector2(i - 1.5f, 1f), 2f + i * 0.3f, key + i);
                }
                if (fallen.MachineGunFall)
                {
                    fallen.Wounds = new SpriteRenderer[3];
                    for (int i = 0; i < fallen.Wounds.Length; i++)
                    {
                        var part = CreatePart(fallen.Body.transform, sprites.ApprovedWound(i), "Wound");
                        part.localPosition = new Vector3((i - 1) * 0.55f, 0.1f + (i % 2) * 0.5f, 0f);
                        fallen.Wounds[i] = part.GetComponent<SpriteRenderer>();
                        fallen.Wounds[i].sortingOrder = 20;
                        fallen.Wounds[i].enabled = false;
                    }
                }
                if (bloodEnabled) AddGooPuff(fallen.Root.transform.localPosition, fallen.BloodDirection);
                falling.Add(fallen);
                live.Remove(key);
                return;
            }
            if ((fallen.UnitId == "regular" || fallen.UnitId == "special_forces"))
            {
                fallen.Spirit = CreateSpirit(fallen.Root.transform);
                UpdateFallPose(fallen, 0f);
                if (bloodEnabled) AddBlood(fallen.Root.transform.localPosition, fallen.BloodDirection);
                falling.Add(fallen);
                live.Remove(key);
                return;
            }
            fallen.DeathVariant = (key & int.MaxValue) % 2;
            uint helmetChoice = unchecked((uint)key * 2654435761u);
            fallen.HelmetComesOff = (helmetChoice >> 16) % 5 == 0;
            if (fallen.HelmetComesOff) fallen.DeathVariant = 1;
            fallen.Spirit = CreateSpirit(fallen.Root.transform);
            if (fallen.HelmetComesOff)
            {
                fallen.Helmet = CreatePart(fallen.Root.transform, sprites.GetLooseHelmet(fallen.UnitId), "Loose helmet");
                int direction = (int)((helmetChoice >> 20) % 3);
                fallen.HelmetLanding = direction == 0 ? new Vector3(-4f, 3.4f, 0f)
                    : direction == 1 ? new Vector3(4f, 3.4f, 0f) : new Vector3(0.8f, 5.4f, 0f);
                fallen.Helmet.localPosition = new Vector3(0f, 2.4f, 0f);
            }
            fallen.Snout = CreatePart(fallen.Root.transform, sprites.GetCleanSnout(fallen.UnitId), "Visible snout");
            fallen.Snout.localPosition = new Vector3(0f, -4.2f, 0f);
            fallen.Snout.gameObject.SetActive(false);
            if (fallen.DeathVariant == 2)
            {
                fallen.Body.sprite = sprites.GetHeadless(fallen.UnitId);
                fallen.Helmet = CreatePart(fallen.Root.transform, sprites.GetHelmet(fallen.UnitId), "Helmet");
                var snout = CreateSpirit(fallen.Root.transform);
                snout.gameObject.name = "Detached snout";
                snout.color = new Color(1f, 0.55f, 0.62f, 1f);
                snout.transform.localScale = Vector3.one * 0.6f;
                fallen.Snout = snout.transform;
                detachedSnouts.Add(new DetachedSnout { Root = snout.gameObject, CreatedAt = Time.time });
            }
            UpdateFallPose(fallen, 0f);
            if (bloodEnabled) AddBlood(fallen.Root.transform.localPosition, fallen.BloodDirection);
            falling.Add(fallen);
            live.Remove(key);
        }

        void UpdateFallPose(Visual fallen, float elapsed)
        {
            Transform body = fallen.Body.transform;
            if (fallen.Baked != null)
            {
                var frames = fallen.Baked.Frames;
                fallen.Body.sprite = frames[Mathf.Clamp(Mathf.FloorToInt(elapsed * fallen.Baked.Fps), 0, frames.Length - 1)];
                if (elapsed >= fallen.Baked.Duration * 0.5f) fallen.Body.sortingOrder = 17;
                return;
            }
            if (fallen.ApprovedFall)
            {
                if (fallen.Explosive)
                {
                    body.localRotation = Quaternion.Euler(0f, 0f, Mathf.Min(1f, elapsed / 0.3f) * 60f);
                    if (elapsed >= 0.3f) fallen.Body.sortingOrder = 16;
                    return;
                }
                float delay = fallen.Headshot ? 0.3f : fallen.MachineGunFall ? 0.18f : 0f;
                if (fallen.Headshot && elapsed < delay) return;
                if (fallen.MachineGunFall && elapsed < delay)
                {
                    for (int i = 0; i < fallen.Wounds.Length; i++) fallen.Wounds[i].enabled = elapsed >= i * 0.06f;
                    float jerk = Mathf.Floor(elapsed / 0.06f) % 2f == 0f ? 1f : -1f;
                    body.localPosition = new Vector3(jerk * 12f / 80f, 0f, 0f);
                }
                else
                {
                    body.localPosition = Vector3.zero;
                    if (fallen.Wounds != null) foreach (var wound in fallen.Wounds) wound.enabled = false;
                    int frame = Mathf.Min(5, Mathf.FloorToInt((elapsed - delay) * 10f));
                    fallen.Body.sprite = fallen.Headshot ? sprites.HeadlessRecruitDeath(frame) : sprites.ApprovedRecruitDeath(frame);
                    if (elapsed >= delay + 0.5f) fallen.Body.sortingOrder = 17;
                }
                return;
            }
            if ((fallen.UnitId == "regular" || fallen.UnitId == "special_forces"))
            {
                fallen.Body.sprite = sprites.TerraFrame(fallen.UnitId, "diagonal_backfall", Mathf.Min(5, Mathf.FloorToInt(elapsed * 8f)));
                float riseTime = Mathf.Max(0f, elapsed - 0.2f);
                fallen.Spirit.transform.localPosition = new Vector3(0f, 2f + riseTime * 3f, 0f);
                fallen.Spirit.color = new Color(1f, 1f, 1f, Mathf.Clamp01(1f - riseTime / 1.8f));
                return;
            }
            if (fallen.DeathVariant == 1)
            {
                int frame = Mathf.Min(5, Mathf.FloorToInt(elapsed / 0.09f));
                fallen.Body.sprite = fallen.HelmetComesOff ? sprites.GetBareFallFrame(fallen.UnitId, frame)
                    : sprites.GetInfantryFallFrame(fallen.UnitId, frame);
                fallen.Snout.gameObject.SetActive(frame >= 4);
                if (fallen.HelmetComesOff)
                {
                    float time = Mathf.Clamp01(elapsed / 0.65f);
                    float flight = Mathf.SmoothStep(0f, 1f, time);
                    float arc = Mathf.Sin(time * Mathf.PI);
                    fallen.Helmet.localPosition = Vector3.Lerp(new Vector3(0f, 2.4f, 0f), fallen.HelmetLanding, flight)
                        + Vector3.up * (1.5f * arc);
                    fallen.Helmet.localScale = Vector3.one * (1f + 0.2f * arc);
                    float spin = fallen.HelmetLanding.x < 0f ? -120f : 120f;
                    fallen.Helmet.localRotation = Quaternion.Euler(0f, 0f, spin * flight);
                }
                float fallProgress = Mathf.Clamp01(elapsed / 0.18f);
                float targetScale = fallen.UnitId == "special_forces" ? 1f : 0.82f;
                float scale = Mathf.Lerp(1f, targetScale, fallProgress);
                body.localPosition = new Vector3(0f, -0.8f * fallProgress, 0f);
                body.localScale = Vector3.one * scale;
                body.localRotation = Quaternion.identity;
                if (fallen.UnitId == "special_forces")
                    fallen.Snout.localPosition = new Vector3(0f, -5f, 0f);
            }
            else if (fallen.DeathVariant == 2)
            {
                float progress = Mathf.Clamp01(elapsed / 0.22f);
                body.localPosition = new Vector3(0f, 1.1f * progress, 0f);
                body.localScale = new Vector3(1f, 1f - progress * 0.3f, 1f);
                body.localRotation = Quaternion.identity;
            }
            else
            {
                bool forward = fallen.DeathVariant == 1;
                float tuck = Mathf.SmoothStep(0f, 1f, elapsed / (forward ? 0.18f : 0.12f));
                float drop = Mathf.SmoothStep(0f, 1f, (elapsed - (forward ? 0.26f : 0.10f)) / 0.24f);
                float settle = Mathf.Sin(drop * Mathf.PI);
                fallen.Body.sprite = elapsed < 0.08f ? sprites.Get(fallen.UnitId)
                    : sprites.GetFallPose(fallen.UnitId, forward && drop < 0.38f ? 0 : forward ? 1 : 2);
                body.localPosition = new Vector3((forward ? -0.26f : 0.56f) * drop,
                    (forward ? -1.65f : 1.55f) * drop - 0.25f * tuck, 0f);
                body.localScale = new Vector3(1f + 0.10f * settle, 1f - 0.33f * tuck + 0.33f * drop, 1f);
                body.localRotation = Quaternion.Euler(0f, 0f, (forward ? -12f : 27f) * drop);
                fallen.Snout.localPosition = new Vector3(0.56f * drop, -2.4f + 1.2f * drop, 0f);
                fallen.Snout.gameObject.SetActive(elapsed >= 0.3f);
            }
            float rise = Mathf.Max(0f, elapsed - 0.2f);
            fallen.Spirit.transform.localPosition = new Vector3(0f, 2f + rise * 3f, 0f);
            fallen.Spirit.color = new Color(1f, 1f, 1f, Mathf.Clamp01(1f - rise / 1.8f));
            if (fallen.DeathVariant == 2)
            {
                float flight = Mathf.Clamp01(elapsed / 0.65f);
                fallen.Helmet.localPosition = new Vector3(flight * 3.5f, 2.7f + flight * 2f, 0f);
                fallen.Helmet.localRotation = Quaternion.Euler(0f, 0f, flight * 70f);
                fallen.Snout.localPosition = new Vector3(-flight * 8.5f, -1.5f + Mathf.Sin(flight * Mathf.PI) * 2f, 0f);
            }
        }

        Sprite GoreSprite(string name)
        {
            if (goreSprites.TryGetValue(name, out var sprite)) return sprite;
            if (name == "rifle")
            {
                var source = sprites.ApprovedRecruitDeath(5).texture;
                sprite = Sprite.Create(source, new Rect(13, 5, 15, 20), new Vector2(0.5f, 0.5f), 80f / 12f, 0, SpriteMeshType.FullRect);
                goreSprites[name] = sprite;
                return sprite;
            }
            var texture = Resources.Load<Texture2D>("Art/Units/approved_gore_" + name);
            if (texture == null) return null;
            texture.filterMode = FilterMode.Point;
            sprite = Sprite.Create(texture, new Rect(0, 0, texture.width, texture.height),
                new Vector2(0.5f, 0.5f), 80f / 12f, 0, SpriteMeshType.FullRect);
            goreSprites[name] = sprite;
            return sprite;
        }

        void ThrowPart(string name, Vector3 position, Vector2 direction, float speed, int seed)
        {
            var sprite = GoreSprite(name);
            if (sprite == null) return;
            if (debris.Count >= MaxDebris)
            {
                Destroy(debris[0].Root);
                debris.RemoveAt(0);
            }
            var root = new GameObject("Debris " + name);
            root.transform.SetParent(transform, false);
            var shadow = CreatePart(root.transform, sprite, "Shadow");
            var shadowRenderer = shadow.GetComponent<SpriteRenderer>();
            shadowRenderer.color = new Color(0.08f, 0.10f, 0.07f, 0.3f);
            shadowRenderer.sortingOrder = 16;
            var body = CreatePart(root.transform, sprite, "Part");
            var renderer = body.GetComponent<SpriteRenderer>();
            renderer.sortingOrder = 18;
            debris.Add(new Debris { Root = root, Shadow = shadow, Body = renderer, Position = position,
                Velocity = direction.normalized * speed * 2.5f, Height = 0.5f, VerticalSpeed = 5f + (seed & 3) * 0.5f,
                Spin = (seed % 2 == 0 ? 1f : -1f) * 180f });
        }

        void UpdateDebris(float dt)
        {
            foreach (var part in debris)
            {
                if (part.Root == null) continue;
                part.Age += dt;
                if (!part.Landed)
                {
                    part.Position += (Vector3)(part.Velocity * dt);
                    part.Height += part.VerticalSpeed * dt;
                    part.VerticalSpeed -= 12f * dt;
                    if (part.Height <= 0f)
                    {
                        part.Height = 0f;
                        if (part.VerticalSpeed < -2f) part.VerticalSpeed = -part.VerticalSpeed * 0.3f;
                        else
                        {
                            part.VerticalSpeed = 0f; part.Landed = true; part.Body.sortingOrder = 16;
                            if (bloodEnabled) splatLocations.Add(part.Position);
                        }
                        part.Velocity *= 0.45f;
                    }
                    part.Body.transform.Rotate(0f, 0f, part.Spin * dt);
                }
                else
                {
                    part.Position += (Vector3)(part.Velocity * dt);
                    part.Velocity *= Mathf.Exp(-5f * dt);
                }
                part.Root.transform.localPosition = part.Position;
                part.Body.transform.localPosition = Vector3.up * part.Height;
                part.Shadow.localPosition = new Vector3(part.Height * 0.5f, -part.Height * 0.25f, 0f);
                Color tint = part.Landed ? new Color(0.72f, 0.72f, 0.68f, 1f) : Color.white;
                if (debris.Count > 120 && part == debris[0]) tint.a = Mathf.Max(0f, part.Body.color.a - dt);
                part.Body.color = tint;
            }
            if (debris.Count > 120 && debris[0].Body.color.a <= 0f)
            {
                Destroy(debris[0].Root);
                debris.RemoveAt(0);
            }
            foreach (var location in splatLocations) AddGroundSplat(location);
            splatLocations.Clear();
        }

        void AddGroundSplat(Vector3 position)
        {
            var sprite = GoreSprite("splat-" + (1 + debris.Count % 3).ToString("00"));
            if (sprite == null) return;
            if (debris.Count >= MaxDebris) { Destroy(debris[0].Root); debris.RemoveAt(0); }
            var root = new GameObject("Goo splat");
            root.transform.SetParent(transform, false);
            root.transform.localPosition = position;
            var body = CreatePart(root.transform, sprite, "Splat");
            var renderer = body.GetComponent<SpriteRenderer>();
            renderer.sortingOrder = 15;
            renderer.color = new Color(0.65f, 0.65f, 0.60f, 0.8f);
            var shadow = new GameObject("No shadow");
            shadow.transform.SetParent(root.transform, false);
            debris.Add(new Debris { Root = root, Shadow = shadow.transform, Body = renderer, Position = position, Landed = true });
        }

        void BeginInfantryShot(Visual visual)
        {
            visual.ShotUntil = Time.time + 0.3f;
            if (visual.MuzzleFlash != null) return;
            if (muzzleSprite == null)
            {
                muzzleTexture = new Texture2D(12, 12, TextureFormat.RGBA32, false);
                muzzleTexture.filterMode = FilterMode.Point;
                var pixels = new Color32[144];
                for (int y = 0; y < 12; y++)
                for (int x = 0; x < 12; x++)
                {
                    int dx = Mathf.Abs(x * 2 - 11);
                    int dy = Mathf.Abs(y * 2 - 11);
                    if ((dx <= 3 && dy <= 11) || (dy <= 3 && dx <= 11) || dx + dy <= 10)
                        pixels[y * 12 + x] = dx + dy <= 6
                            ? new Color32(255, 250, 203, 255)
                            : new Color32(255, 162, 40, 255);
                }
                muzzleTexture.SetPixels32(pixels);
                muzzleTexture.Apply();
                muzzleSprite = Sprite.Create(muzzleTexture, new Rect(0, 0, 12, 12), new Vector2(0.5f, 0.5f), 4f);
            }
            Transform flash = CreatePart(visual.Root.transform, muzzleSprite, "Muzzle flash");
            visual.MuzzleFlash = flash.GetComponent<SpriteRenderer>();
            visual.MuzzleFlash.sortingOrder = 22;
            float muzzleX = visual.UnitId == "recruit" ? (visual.WalkVariant == 0 ? -1.5f : -2.2f)
                : visual.UnitId == "special_forces" ? -0.5f : 0f;
            float muzzleY = visual.UnitId == "recruit" ? (visual.WalkVariant == 0 ? -1.5f : -3.7f) : -3.2f;
            flash.localPosition = new Vector3(muzzleX, muzzleY, 0f);
            visual.MuzzleFlash.enabled = false;
        }

        void Sync(int key, string type, Vector2 pos, bool attacking)
        {
            if (!live.TryGetValue(key, out var visual) || visual.UnitId != type)
            {
                if (visual != null) Destroy(visual.Root);
                visual = Spawn(type, key, pos, attacking);
                if (visual == null) return;
                live[key] = visual;
            }
            missing.Remove(key);

            Vector2 velocity = pos - visual.Previous;
            visual.Root.transform.localPosition = World(pos);
            if (type == "armoured_recruit" || type == "commander")
            {
                visual.WalkPhase += Time.deltaTime * 5f;
                int frame = velocity.sqrMagnitude > 0.000001f ? Mathf.FloorToInt(visual.WalkPhase) % 4 + 1 : 1;
                visual.Body.sprite = sprites.DemoSprite(type + "_walk_" + frame.ToString("00"));
            }
            if (!attacking && sprites.DemoSprite(type + "_idle") != null)
            {
                string pose = "_idle";
                if (Time.time < visual.ShotUntil)
                    pose = type == "rifle_squad" ?
                        (visual.ShotUntil - Time.time > 0.15f ? "_shoot" : "_idle") :
                        (visual.ShotUntil - Time.time > 0.15f ? "_shoot_01" : "_shoot_02");
                else if (velocity.sqrMagnitude > 0.000001f && Mathf.Abs(velocity.x) > Mathf.Abs(velocity.y) * 0.4f)
                    pose = "_diagonal";
                visual.Body.sprite = sprites.DemoSprite(type + pose) ?? sprites.DemoSprite(type + "_idle");
                if (velocity.sqrMagnitude > 0.000001f) visual.Body.flipX = velocity.x > 0f;
            }
            bool infantry = attacking && (type == "recruit" || type == "regular" || type == "special_forces"
                || type == "armoured_recruit" || type == "commander");
            if (infantry)
            {
                if (velocity.sqrMagnitude > 0.000001f) visual.MotionAge = 0f;
                else visual.MotionAge += Time.deltaTime;

                // One rule for all pigs (2026-12-14): the move direction picks the drawn view (UnitFacing).
                if (velocity.sqrMagnitude > 0.000001f)
                    visual.View = UnitFacing.Pick(velocity, false, out visual.Flip);
                if (sprites.HasWalkView(type, visual.View))
                {
                    if (visual.MotionAge < 0.15f)
                    {
                        // 8-frame cycles, timing from docs/design/visual/attack-infantry/README.md (2026-12-15).
                        float fps = type == "recruit" ? 8.9f * (0.85f + visual.WalkVariant * 0.075f)
                            : type == "regular" ? 11.1f
                            : type == "special_forces" ? 13.3f
                            : type == "armoured_recruit" ? 6.7f
                            : 8.9f;
                        visual.WalkPhase += Time.deltaTime * fps;
                    }
                    visual.Body.sprite = sprites.WalkView(type, visual.View, Mathf.FloorToInt(visual.WalkPhase));
                    visual.Body.flipX = visual.Flip;
                    visual.Body.transform.localPosition = Vector3.zero;
                    visual.Body.transform.localRotation = Quaternion.identity;
                }
                else if (visual.MotionAge < 0.15f)
                {
                    float pace = type == "recruit" ? 4.5f : type == "regular" ? 6.5f : 10.5f;
                    if (type == "recruit") pace *= 0.85f + visual.WalkVariant * 0.075f;
                    visual.WalkPhase += Time.deltaTime * pace;
                    float step = Mathf.Sin(visual.WalkPhase);
                    int frame = Mathf.FloorToInt(Mathf.Repeat(visual.WalkPhase, Mathf.PI * 2f) / (Mathf.PI * 0.5f));
                    if (type == "recruit")
                    {
                        float cycle = Mathf.Repeat(visual.WalkPhase, Mathf.PI * 2f) / (Mathf.PI * 2f);
                        frame = cycle < 0.34f ? 0 : cycle < 0.54f ? 1 : cycle < 0.76f ? 2 : 3;
                    }
                    visual.Body.sprite = sprites.GetWalkFrame(type, frame, visual.WalkVariant);
                    visual.Body.transform.localRotation = Quaternion.identity;
                    float hop = type == "recruit" && visual.WalkVariant == 0 && frame == 2 ? 0.25f : 0f;
                    visual.Body.transform.localPosition = new Vector3(0f, Mathf.Abs(step) * 0.04f + hop, 0f);
                }
                else
                {
                    visual.Body.transform.localRotation = Quaternion.identity;
                    visual.Body.transform.localPosition = Vector3.zero;
                    visual.Body.sprite = sprites.GetWalkFrame(type, 1, visual.WalkVariant);
                }
                if (Time.time < visual.ShotUntil)
                {
                    float shotElapsed = 0.3f - (visual.ShotUntil - Time.time);
                    int shotFrame = shotElapsed < 0.08f ? 0 : shotElapsed < 0.18f ? 1 : 2;
                    visual.Body.sprite = (type == "regular" || type == "special_forces") ? sprites.TerraFrame(type, "diagonal_shoot", shotFrame) : sprites.GetInfantryShootFrame(type, shotFrame, visual.WalkVariant);
                    if (type == "recruit") visual.Body.flipX = false; // the recruit shoot frames are the straight view
                    visual.Body.transform.localRotation = Quaternion.identity;
                    visual.Body.transform.localPosition = Vector3.zero;
                    if (visual.MuzzleFlash != null)
                        visual.MuzzleFlash.enabled = shotElapsed < 0.14f;
                }
                else if (visual.MuzzleFlash != null) visual.MuzzleFlash.enabled = false;
            }
            var vehicleSide = sprites.DemoSprite(type + "_side");
            if (visual.Vehicle != null)
            {
                // 50° vehicles and aircraft (2026-12-15): view from the move direction, mirrored for the east side,
                // move loop at the art fps, turret in 8 world directions on the hull pivot.
                var art = visual.Vehicle;
                bool moving = velocity.sqrMagnitude > 0.000001f;
                if (moving)
                {
                    visual.View = UnitFacing.Pick(velocity, true, out visual.Flip);
                    float a = Mathf.Atan2(velocity.x, velocity.y) * Mathf.Rad2Deg;
                    visual.TurretDirection = ((Mathf.RoundToInt(a / 45f) % 8) + 8) % 8;
                    visual.WalkPhase += Time.deltaTime * art.Fps;
                }
                else if (art.Air) visual.WalkPhase += Time.deltaTime * art.Fps; // rotors keep turning
                int frame = Mathf.FloorToInt(visual.WalkPhase);
                visual.Body.sprite = art.Frame(visual.View, frame);
                visual.Body.flipX = visual.Flip;
                visual.Body.transform.localRotation = Quaternion.identity;
                visual.Root.transform.rotation = Quaternion.identity;
                if (!art.Air)
                {
                    visual.Shadow.sprite = visual.Body.sprite;
                    visual.Shadow.flipX = visual.Flip;
                }
                if (visual.Turret != null)
                {
                    var turretSprite = art.Turret[visual.TurretDirection];
                    if (turretSprite != null) visual.Turret.sprite = turretSprite;
                    int count = art.BodyY.Length;
                    float bob = count > 0 ? art.BodyY[((frame % count) + count) % count] : 0f;
                    visual.Turret.transform.localPosition = new Vector3(0f, bob, 0f);
                }
            }
            else if (attacking && vehicleSide != null)
            {
                if (velocity.sqrMagnitude > 0.000001f)
                {
                    float angle = Mathf.Atan2(velocity.x, velocity.y) * Mathf.Rad2Deg;
                    int direction = Mathf.RoundToInt(angle / 45f);
                    int index = ((direction % 8) + 8) % 8;
                    string view = Mathf.Abs(velocity.x) > Mathf.Abs(velocity.y) * 2f ? "side" :
                        Mathf.Abs(velocity.x) > Mathf.Abs(velocity.y) * 0.4f ? "front-left" : "straight";
                    string prefix = visual.Turret != null ? "_hull_" : "_";
                    visual.Body.sprite = sprites.DemoSprite(type + prefix + view) ?? vehicleSide;
                    visual.Body.flipX = velocity.x > 0f;
                    if (visual.Turret != null)
                        visual.Turret.sprite = sprites.DemoSprite(type + "_turret_" + VehicleDirections[index]);
                    visual.Shadow.sprite = visual.Body.sprite;
                    visual.Shadow.flipX = visual.Body.flipX;
                }
            }
            else if (!infantry && sprites.DemoSprite(type + "_diagonal") != null && sprites.DemoSprite(type + "_idle") == null
                     && velocity.sqrMagnitude > 0.000001f)
            {
                // Aircraft are drawn in the game view (straight, front-left). Do not rotate the picture: pick the view.
                UnitView view = UnitFacing.Pick(velocity, false, out bool flip);
                visual.Body.sprite = sprites.DemoSprite(type + "_" + UnitFacing.Name(view)) ?? visual.Body.sprite;
                visual.Body.flipX = flip;
                visual.Shadow.sprite = visual.Body.sprite;
                visual.Shadow.flipX = flip;
                visual.Root.transform.rotation = Quaternion.identity;
            }
            else if (!infantry && (attacking || sprites.DemoSprite(type + "_idle") == null) && type != "armoured_recruit" && type != "commander" && velocity.sqrMagnitude > 0.04f)
            {
                // Visual top = world north. Convert field-Y-down direction to Unity-Y-up.
                float angle = Mathf.Atan2(-velocity.x, -velocity.y) * Mathf.Rad2Deg;
                visual.Root.transform.rotation = Quaternion.Euler(0f, 0f, angle);
            }
            visual.Previous = pos;
        }

        void ClearVisuals()
        {
            foreach (var pair in live) if (pair.Value.Root != null) Destroy(pair.Value.Root);
            live.Clear();
            foreach (Visual visual in showroom)
                if (visual.Root != null) Destroy(visual.Root);
            showroom.Clear();
            foreach (Visual visual in falling)
                if (visual.Root != null) Destroy(visual.Root);
            falling.Clear();
            foreach (GameObject corpse in corpses)
                if (corpse != null) Destroy(corpse);
            corpses.Clear();
            foreach (BloodMark mark in bloodMarks)
                if (mark.Root != null) Destroy(mark.Root);
            bloodMarks.Clear();
            detachedSnouts.Clear();
            foreach (var part in debris) if (part.Root != null) Destroy(part.Root);
            debris.Clear();
        }

        void RegisterKill(float time)
        {
            killStreak = time - lastKillTime <= 4f ? killStreak + 1 : 1;
            lastKillTime = time;
            if (killStreak < 3) return;
            streakLabel = killStreak == 3 ? "TRIPLE KILL" : killStreak == 4 ? "MULTI KILL" : "ULTRA KILL";
            streakDisplayUntil = time + 1.8f;
        }

        Vector2 FindImpactDirection(Attacker attacker)
        {
            float closestDistance = 36f;
            Vector2 direction = Vector2.down;
            foreach (var trace in battle.ShotTraces)
            {
                float age = battle.RoundTime - trace.ArrivesAt;
                if (trace.ByAttacker || !trace.Hit || age < 0f || age > 0.35f) continue;
                float dx = trace.ToX - attacker.X;
                float dy = trace.ToY - attacker.Y;
                float distance = dx * dx + dy * dy;
                if (distance >= closestDistance) continue;
                Vector2 shotDirection = new Vector2(trace.ToX - trace.FromX, trace.FromY - trace.ToY);
                if (shotDirection.sqrMagnitude < 0.0001f) continue;
                closestDistance = distance;
                direction = shotDirection.normalized;
            }
            return direction;
        }

        void AddGooPuff(Vector3 position, Vector2 impactDirection)
        {
            if (gooSprite == null)
            {
                gooTexture = new Texture2D(4, 4, TextureFormat.RGBA32, false);
                gooTexture.filterMode = FilterMode.Point;
                var pixels = new Color32[16];
                for (int i = 0; i < pixels.Length; i++) pixels[i] = new Color32(100, 112, 91, 220);
                gooTexture.SetPixels32(pixels);
                gooTexture.Apply();
                gooSprite = Sprite.Create(gooTexture, new Rect(0, 0, 4, 4), new Vector2(0.5f, 0.5f), 2f);
            }
            AddBlood(position, impactDirection);
            var mark = bloodMarks[bloodMarks.Count - 1];
            foreach (var drop in mark.Drops)
            {
                drop.localScale *= 0.2f;
                drop.GetComponent<SpriteRenderer>().sprite = gooSprite;
            }
            for (int i = 0; i < mark.Targets.Length; i++)
            {
                mark.Targets[i] *= 0.2f;
                mark.Scales[i] *= 0.2f;
            }
        }

        void AddBlood(Vector3 position, Vector2 impactDirection)
        {
            if (bloodSprite == null)
            {
                bloodTexture = new Texture2D(8, 8, TextureFormat.RGBA32, false);
                bloodTexture.filterMode = FilterMode.Point;
                var pixels = new Color32[64];
                for (int y = 0; y < 8; y++)
                for (int x = 0; x < 8; x++)
                {
                    int dx = x * 2 - 7;
                    int dy = y * 2 - 7;
                    if (dx * dx + dy * dy <= 40) pixels[y * 8 + x] = new Color32(100, 112, 91, 230);
                }
                bloodTexture.SetPixels32(pixels);
                bloodTexture.Apply();
                bloodSprite = Sprite.Create(bloodTexture, new Rect(0, 0, 8, 8), new Vector2(0.5f, 0.5f), 2f);
            }
            var mark = new GameObject("Blood effect");
            mark.transform.SetParent(transform, false);
            mark.transform.localPosition = position;
            Vector2 direction = impactDirection.sqrMagnitude > 0.0001f ? impactDirection.normalized : Vector2.down;
            Vector2 across = new Vector2(-direction.y, direction.x);
            float angle = Mathf.Atan2(direction.y, direction.x) * Mathf.Rad2Deg;
            const int count = 10;
            var drops = new Transform[count];
            var targets = new Vector3[count];
            var scales = new Vector3[count];
            for (int i = 0; i < count; i++)
            {
                var drop = new GameObject("Blood drop");
                drop.transform.SetParent(mark.transform, false);
                float distance = i == 0 ? 5f : 3f + i * 1.15f;
                float side = i == 0 ? 0f : ((i % 2 == 0) ? 1f : -1f) * (0.45f + (i % 3) * 0.7f);
                Vector2 target = direction * distance + across * side;
                targets[i] = new Vector3(target.x, target.y, 0f);
                drops[i] = drop.transform;
                scales[i] = i == 0 ? new Vector3(3.1f, 0.32f, 1f)
                    : new Vector3(0.6f + (i % 3) * 0.35f, 0.14f + (i % 2) * 0.08f, 1f);
                drop.transform.localScale = Vector3.zero;
                drop.transform.localRotation = Quaternion.Euler(0f, 0f, angle + (i == 0 ? 0f : side * 4f));
                var renderer = drop.AddComponent<SpriteRenderer>();
                renderer.sprite = bloodSprite;
                renderer.sortingOrder = 17;
            }
            bloodMarks.Add(new BloodMark { Root = mark, CreatedAt = Time.time, Drops = drops, Targets = targets, Scales = scales });
        }

        Transform CreatePart(Transform parent, Sprite sprite, string name)
        {
            var part = new GameObject(name);
            part.transform.SetParent(parent, false);
            var renderer = part.AddComponent<SpriteRenderer>();
            renderer.sprite = sprite;
            renderer.sortingOrder = 20;
            return part.transform;
        }

        SpriteRenderer CreateSpirit(Transform parent)
        {
            if (spiritSprite == null)
            {
                spiritTexture = new Texture2D(16, 16, TextureFormat.RGBA32, false);
                spiritTexture.filterMode = FilterMode.Point;
                var pixels = new Color32[256];
                for (int y = 0; y < 16; y++)
                for (int x = 0; x < 16; x++)
                {
                    float dx = (x - 7.5f) / 7f;
                    float dy = (y - 8f) / 5f;
                    if (dx * dx + dy * dy <= 1f) pixels[y * 16 + x] = new Color32(242, 199, 212, 220);
                    if ((x == 5 || x == 10) && (y == 7 || y == 8)) pixels[y * 16 + x] = new Color32(110, 75, 92, 230);
                }
                spiritTexture.SetPixels32(pixels);
                spiritTexture.Apply();
                spiritSprite = Sprite.Create(spiritTexture, new Rect(0, 0, 16, 16), new Vector2(0.5f, 0.5f), 4f);
            }
            var spirit = new GameObject("Snout spirit");
            spirit.transform.SetParent(parent, false);
            var renderer = spirit.AddComponent<SpriteRenderer>();
            renderer.sprite = spiritSprite;
            renderer.sortingOrder = 21;
            return renderer;
        }

        void OnGUI()
        {
            if (!ready || battle == null) return;
            if (streakLabel != null && battle.RoundTime <= streakDisplayUntil)
            {
                if (streakStyle == null)
                {
                    streakStyle = new GUIStyle(GUI.skin.label);
                    streakStyle.alignment = TextAnchor.MiddleCenter;
                    streakStyle.fontStyle = FontStyle.Bold;
                }
                streakStyle.fontSize = Mathf.RoundToInt(Screen.height * 0.055f);
                var title = new Rect(Screen.width * 0.30f, Screen.height * 0.11f, Screen.width * 0.55f, Screen.height * 0.09f);
                streakStyle.normal.textColor = new Color(0.18f, 0.02f, 0.02f, 0.95f);
                GUI.Label(new Rect(title.x + 3f, title.y + 3f, title.width, title.height), streakLabel, streakStyle);
                streakStyle.normal.textColor = new Color(1f, 0.84f, 0.45f, 1f);
                GUI.Label(title, streakLabel, streakStyle);
            }
            float scale = Screen.height / 720f;
            var rect = new Rect(Screen.width - 160f * scale, 8f * scale, 150f * scale, 34f * scale);
            if (GUI.Button(rect, bloodEnabled ? "Blood: ON" : "Blood: OFF"))
            {
                bloodEnabled = !bloodEnabled;
                PlayerPrefs.SetInt(BloodSetting, bloodEnabled ? 1 : 0);
                PlayerPrefs.Save();
            }
        }

        void OnDestroy()
        {
            ClearVisuals();
            foreach (var sprite in goreSprites.Values) if (sprite != null) Destroy(sprite);
            goreSprites.Clear();
            if (gooSprite != null) Destroy(gooSprite);
            if (gooTexture != null) Destroy(gooTexture);
            if (bloodSprite != null) Destroy(bloodSprite);
            if (bloodTexture != null) Destroy(bloodTexture);
            if (spiritSprite != null) Destroy(spiritSprite);
            if (spiritTexture != null) Destroy(spiritTexture);
            if (muzzleSprite != null) Destroy(muzzleSprite);
            if (muzzleTexture != null) Destroy(muzzleTexture);
            if (sprites != null) sprites.Dispose();
        }
    }
}
