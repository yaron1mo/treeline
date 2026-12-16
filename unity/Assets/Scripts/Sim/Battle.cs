using System;
using System.Collections.Generic;

namespace Treeline.Sim
{
    public enum BattlePhase { Preparation, Round }

    public enum DefenderState { Standing, Running }

    public enum BattleOutcome { Ongoing, Won, Lost }
    public enum DroneWeaponState { Ready, InFlight, Reloading }

    /// <summary>Anything with a position and hit points on the field.</summary>
    public abstract class Unit
    {
        public int Id;
        public UnitDef Def;
        public float X, Y;
        public float Hp;
        public bool Alive = true;
        /// <summary>0..1: how well the other side currently sees this unit (shared vision).</summary>
        public float SeenChance;

        /// <summary>The cells of the route it is walking (read-only, for debug drawing).</summary>
        public IReadOnlyList<int> PathCells => Path;
        /// <summary>How far along <see cref="PathCells"/> it is.</summary>
        public int PathPosition => PathIndex;

        /// <summary>Velocity over the last step, m/s (shooters lead moving targets by it).</summary>
        public float VX, VY;
        internal float PrevX, PrevY;

        public int ShotsFired;         // renderer can detect new shots by a rising counter
        public float LastShotAt = -1f; // simulation time of most recent shot
        internal float ShotCooldown;  // seconds until the next shot
        internal Unit Target;         // keeps firing at it while it stays valid
        internal List<int> Path;      // cells to walk
        internal int PathIndex;       // the cell the unit has reached
        internal float SegmentDone;   // 0..1 along the current step
        internal List<int> EwRolled;  // EW stations whose zone this drone has already entered (one roll each)
    }

    /// <summary>A defender on the field. While Running it is on its way in from the bottom edge and cannot fire.</summary>
    public sealed class Defender : Unit
    {
        public float TargetX, TargetY;
        public DefenderState State;
        /// <summary>Drone operators: seconds until the next drone may be launched.</summary>
        public float ReloadLeft;
        /// <summary>True while this operator's projectile drone is airborne (firing state).</summary>
        public bool DroneInFlight;
        public DroneWeaponState DroneState => DroneInFlight ? DroneWeaponState.InFlight :
            ReloadLeft > 0f ? DroneWeaponState.Reloading : DroneWeaponState.Ready;
        /// <summary>Optional point for the next FPV launch to search; no prior enemy spotting is required.</summary>
        public bool HasDroneWaypoint;
        public float DroneWaypointX, DroneWaypointY;
        /// <summary>What was paid for it (prices can rise with each purchase); selling gives back a share of this.</summary>
        public float PaidCost;
        /// <summary>The build phase (#184) in which <see cref="PhasePaid"/> was paid, or -1 (bought during a wave).</summary>
        public int PaidInPhase = -1;
        /// <summary>The part of <see cref="PaidCost"/> paid in build phase <see cref="PaidInPhase"/> (placing, upgrades);
        /// sold in that same phase it comes back in full (battle_rules sell_refund_same_phase).</summary>
        public float PhasePaid;
        /// <summary>The index of the house this defender stands in (or runs to), or -1 (2026-11-27).</summary>
        public int House = -1;
        /// <summary>Experience points (#88, unit-progression.md section 4): threat of what it killed times xp_per_threat,
        /// plus xp_per_wave_held for every wave it lived through. Never spent.</summary>
        public float Xp;
        /// <summary>Attackers it killed (its drones and shells included; support calls give nothing).</summary>
        public int Kills;
        /// <summary>0 = a normal unit; 1..3 = veteran level (battle_rules veteran_xp thresholds). Units with
        /// units.csv veteran FALSE stay at 0.</summary>
        public int VeteranLevel;
        /// <summary>The veteran level whose upgrade discount was used (one discount per level; unit-progression.md
        /// section 4: after a step the next one is cheap again only after a new level).</summary>
        public int DiscountLevelUsed;
        /// <summary>Wounded and off the field: back before the wave after this one (a veteran at 0 hp, #88).</summary>
        public int BackAfterWave;
        /// <summary>A free reinforcement (#184): it leaves at <see cref="LeavesAt"/> (round time) or when the wave ends,
        /// pays nothing back, gets no experience and is not counted as a loss.</summary>
        public bool Reinforcement;
        /// <summary>Round time at which a reinforcement leaves the field.</summary>
        public float LeavesAt;
    }

    /// <summary>An engineering object the player built (barbed wire, hedgehogs; #84). It changes how units move.
    /// A strip (#90: obstacles.csv build_width_m) is LengthM long and WidthM wide, turned by AngleDeg (0 = across the
    /// field, positive = right end further down towards our line); a round patch has WidthM 0 and LengthM = 2 × RadiusM.</summary>
    public struct BuiltObject
    {
        public string ObstacleId;
        public float X, Y, RadiusM;
        public float AngleDeg, LengthM, WidthM;
        /// <summary>The ground it covers.</summary>
        public Footprint Shape => WidthM > 0f ? Footprint.Strip(X, Y, LengthM, WidthM, AngleDeg) : Footprint.Circle(X, Y, RadiusM);
    }

    /// <summary>A trench the player dug: a firing position, cover for whoever stands in it (both sides).</summary>
    public struct DugTrench { public float X, Y, RadiusM; }

    /// <summary>A drone in the air: flies from its operator to an attacker, then strikes (FPV) or drops grenades (bomber).
    /// Def is the operator's row (damage, speed, ammo); Body is the drone's own row (hp, hit radius, who can shoot it),
    /// from the operator's drone_unit. Without a Body nobody can shoot it.</summary>
    public sealed class Drone : Unit
    {
        public Defender Owner;
        public UnitDef Body;
        public new Attacker Target;
        /// <summary>FPV mission: fly to this point and search using the drone's own sight radius.</summary>
        public bool UsesWaypoint;
        public float WaypointX, WaypointY;
        public int AmmoLeft;
        internal float DropTimer;
    }

    public enum ProjectileKind { Shell, Missile }

    /// <summary>A round in the air for longer than a bullet: a mortar shell or bomber grenade falling to a fixed point
    /// (Shell), or a guided missile following its target (Missile). X, Y is where it is now, for drawing.</summary>
    public sealed class Projectile
    {
        public int Id;
        public ProjectileKind Kind;
        public Unit Shooter;
        public UnitDef Weapon;
        public float X, Y;
        public float FromX, FromY;
        /// <summary>Shell: where it lands. Missile: where it is heading.</summary>
        public float ToX, ToY;
        public float LaunchedAt, LandsAt;
        public Unit Target;
        public float Damage;
        public bool FromAbove;
        public bool Alive = true;
    }

    /// <summary>One bullet or tank round, for drawing: from the shooter to where it hit or went. It is worked out at
    /// once (Ballistics.cs); the hit counts when the round arrives, ArrivesAt.</summary>
    public struct ShotTrace
    {
        public int ShooterId;
        public float FromX, FromY, ToX, ToY;
        public float FiredAt, ArrivesAt;
        public bool Hit;
        /// <summary>Fired by the enemy (for drawing their shots in another colour, 2026-11-17).</summary>
        public bool ByAttacker;
    }

    /// <summary>One of our defenders killed: by whom and from where (so the player can see what killed it).</summary>
    public struct Loss
    {
        public float Time;
        public int Wave;
        public string VictimId, KillerId;
        public float X, Y, KillerX, KillerY;
        /// <summary>A veteran: wounded ("300"), back after a rest, not killed (#88; Yaroslav 2026-11-29).</summary>
        public bool Wounded;
        public int DefenderId;
    }

    /// <summary>How an attacker chose its route (rules/attackers.json, pathfinding).</summary>
    /// <summary>A radio drone that lost its link in an EW zone and fell (#84). For Render: spark and fall.</summary>
    public struct JamEvent
    {
        public float Time;
        public int DroneId, StationId;
        /// <summary>True for an enemy aircraft (Attacker), false for one of our drones.</summary>
        public bool Enemy;
        public float X, Y;
    }

    /// <summary>What killed an attacker, for the death animation (#158). From the killing weapon's weapon_class and
    /// blast radius: any round with a blast is Explosive; small_arms Rifle; machine_gun and air_defence MachineGun;
    /// sniper Sniper. Other is a death with no weapon (an aircraft falling after losing its link in an EW zone).</summary>
    public enum DeathCause { Rifle, MachineGun, Sniper, Explosive, Other }

    /// <summary>Where the killing round hit (#158). Head only for a sniper kill, with chance = the sniper's accuracy.</summary>
    public enum DeathRegion { Body, Head }

    /// <summary>Blast deaths only: how near the victim was to the blast point, as a share of the blast radius
    /// (battle_rules.csv death_blast_centre_share, death_blast_near_share). Render picks the death group by it
    /// (docs/design/art-pipeline.md section 5): Centre = torn apart or burnt to char, Near = the wave throws the body
    /// and tears off a part, Far = shrapnel tears off a limb, the victim crawls and dies. None = not a blast.</summary>
    public enum BlastZone { None, Centre, Near, Far }

    /// <summary>An attacker that died in the last Step (#158). For Render: pick the death animation by Cause.</summary>
    public struct DeathEvent
    {
        public float Time;
        /// <summary>Attacker.Id and its unit id (units.csv).</summary>
        public int AttackerId;
        public string UnitId;
        public float X, Y;
        public DeathCause Cause;
        /// <summary>Unit vector the hit pushed the body along: from the shooter (or the blast point) to the victim.
        /// (0, 0) when there is no direction (EW fall, blast exactly on the victim).</summary>
        public float DirX, DirY;
        public DeathRegion Region;
        /// <summary>Explosive only: the blast point and radius in metres; otherwise 0.</summary>
        public float BlastX, BlastY, BlastRadiusM;
        /// <summary>Blast deaths: the zone from the victim's distance to the blast point; otherwise None.</summary>
        public BlastZone Zone;
        /// <summary>weapon_class of the killing weapon (damage_type when empty), for example "fpv", "bomber",
        /// "explosive", "sniper"; "vehicle" for a carrier that blew up; "" when there is no weapon.</summary>
        public string Weapon;
    }

    public enum RouteMode
    {
        /// <summary>No known threat: the quickest way.</summary>
        Fastest,
        /// <summary>A way around every known threat zone exists: take it, preferring short ones.</summary>
        Evade,
        /// <summary>Every way crosses a threat zone: least expected damage, then the shortest.</summary>
        Safest
    }

    /// <summary>An attacker walking or driving to the rear edge.</summary>
    /// <summary>How a ground attacker moves (Yaroslav, 2026-11-17).</summary>
    public enum Formation
    {
        /// <summary>One behind the other along the route: fast; only the front ones can shoot (the rest are blocked by
        /// their own), and a blast or a burst along the column hits several. Used while they know of no defence on the
        /// way, or know how to go round it.</summary>
        Column,
        /// <summary>Spread sideways across the route (assault line, broad front): slower, everyone can shoot, a blast
        /// hits one or two. Used when every way crosses a known defence.</summary>
        Line,
    }

    /// <summary>A wave group with its own route (#153): every member enters at one point and follows one lane.</summary>
    internal sealed class Squad
    {
        public int Wave;
        public string Name;
        public RouteMode Mode;
        /// <summary>The squad's route to the rear edge; null until the first member plans it (or after the ground changed).</summary>
        public FlowField Flow;
        public int Start = -1;
        /// <summary>The cells from the entry point to the rear edge.</summary>
        public List<int> Lane;
    }

    /// <summary>The members of one wave that move in one squad style (#153): the same squad (waves.csv group), or
    /// without a group the same unit type. In spawn order.</summary>
    internal sealed class Band
    {
        public string Key;
        public int Wave;
        public SquadStyle Style;
        public readonly List<Attacker> Members = new List<Attacker>();
        /// <summary>Bounding: which half runs now (0 or 1), whether the squad is bounding (in contact), and until when.</summary>
        public int MovingHalf;
        public bool Bounding;
        public float ContactUntil = float.NegativeInfinity;
    }

    public sealed class Attacker : Unit
    {
        public UnitClass Class;
        public Formation Formation;
        /// <summary>Where it wants to be beside the route, metres (+ = to its right).</summary>
        public float Offset;
        /// <summary>Where it is beside the route now, metres; it moves towards <see cref="Offset"/>.</summary>
        public float CurrentOffset;
        /// <summary>The wave it came with (1 = first).</summary>
        public int Wave;
        public RouteMode Mode;
        /// <summary>Troops still inside (carriers only).</summary>
        public int Passengers;
        /// <summary>A carrier that has stopped to let its troops out.</summary>
        public bool Dismounting;
        /// <summary>No way to the rear edge from where it stands.</summary>
        public bool Stuck;
        /// <summary>Squad name from waves.csv <c>group</c> (#153), or null when it plans its route alone.</summary>
        public string SquadName => Squad?.Name;

        internal Squad Squad;

        /// <summary>How its squad moves (units.csv squad_style, #153).</summary>
        public SquadStyle Style => Band != null ? Band.Style : SquadStyle.None;
        /// <summary>Stands still this step because of its squad style: a column member waiting for the spacing, or a
        /// bounding member whose half is covering the other. A unit that holds counts as not moving when it fires.</summary>
        public bool Holding { get; internal set; }
        /// <summary>Bounding: which half of its squad it belongs to (0 or 1).</summary>
        public int BoundHalf => BandIndex % 2;
        internal Band Band;
        internal int BandIndex;
        /// <summary>Squad style speed multiplier this step (column: faster; herd: catching up or waiting).</summary>
        internal float StyleSpeedMult = 1f;
        /// <summary>Herd: seconds until it picks a new place in the clump.</summary>
        internal float JostleTimer;
        /// <summary>Bounding: metres left of its run; dashing to cover at (CoverX, CoverY); standing off its route.</summary>
        internal float BoundLeft;
        internal bool CoverDash, OffRoute;
        internal float CoverX, CoverY;

        internal bool Crossed, Handled;
        internal float DismountTimer;
        // Aircraft (enemy aviation, 2026-11-15): 0 = flying in, 1 = over its spot (loitering or dropping troops),
        // 2 = flying out. The defender an FPV is diving at.
        internal int AirPhase;
        internal float AirTimer;
        internal Defender AirTarget;
        public bool Airborne => Def != null && Def.Type == "aviation";
        /// <summary>A helicopter sitting on the ground letting its troops out (Yaroslav, 2026-11-16): for shooting it is a
        /// ground target then, not something in the air.</summary>
        public bool Landed => Airborne && Def.Behaviour == "air_assault" && AirPhase == 1;
        /// <summary>In the air for shooting: aviation that is not landed.</summary>
        public bool InAir => Airborne && !Landed;
        internal float[] MoveCost;
        /// <summary>Which way it faces, radians in field coordinates (0 = right, pi/2 = down the field towards our
        /// line). Units with a turn limit (units.csv max_turn_deg_per_s) turn at most that fast (#90).</summary>
        public float Heading = (float)(Math.PI / 2.0);
        // Steering (#90): the point on its route (with its place in the formation) the body follows.
        internal float RouteX, RouteY;
        internal bool HasRoutePoint;
        /// <summary>Commander aura (#103): its speed and hit chance are multiplied by these now (1 = no commander near).
        /// Set every step; the renderer may read them to mark units under the aura.</summary>
        public float AuraSpeedMult = 1f, AuraAccuracyMult = 1f;
    }

    /// <summary>Counts per unit id, for balance runs.</summary>
    public sealed class UnitStats
    {
        /// <summary>Attackers: entered the field (dismounted troops and troops dying inside included). Defenders: placed.</summary>
        public int Spawned;
        /// <summary>Attackers: destroyed (troops dying inside a carrier included). Defenders: lost.</summary>
        public int Killed;
        /// <summary>Attackers that reached the rear edge.</summary>
        public int Crossed;
        public float LineDamage, DamageDealt, DamageTaken;
        public int ShotsFired, ShotsHit;
        /// <summary>Drone operators: drones shot down by the enemy.</summary>
        public int DronesLost;
        /// <summary>Defenders: veterans wounded at 0 hp (not in Killed; #88).</summary>
        public int Wounded;
    }

    /// <summary>
    /// The defence side of a battle: preparation phase, budget, and placing or moving defenders.
    /// In preparation everything is instant. During a round a placed or moved defender appears at the bottom edge
    /// and runs to its spot at three times the speed of a regular soldier, over the real terrain.
    /// </summary>
    public sealed class Battle
    {
        /// <summary>Defenders run in at <see cref="BattleRules.RunSpeedMultiplier"/> times the speed of this unit.</summary>
        public const string RunBaseUnitId = "regular";

        const float VisionInterval = 0.25f;

        struct Spawn { public float Time; public string UnitId; public int Wave; public string Squad; }

        sealed class SpawnOrder : IComparer<Spawn>
        {
            public int Compare(Spawn a, Spawn b) => a.Time.CompareTo(b.Time);
        }

        // Where a defender was seen or fired from, and in which wave.
        struct Sighting { public int DefenderId; public UnitDef Def; public float X, Y; public int Wave; }

        // A known defender as one attacker group remembers it.
        struct Threat { public UnitDef Def; public float X, Y, Weight; }

        // Routes for one unit type with one state of knowledge.
        sealed class Route
        {
            public RouteMode Mode;
            public FlowField Flow;       // the chosen mode
            public float[] FlowCost;     // the per-cell cost 'Flow' was built from
            public FlowField Fallback;   // used from a cell the chosen mode cannot reach
            public int[] Starts;         // entry cells worth taking
            public float[] MoveCost;     // real terrain cost for walking speed
        }

        readonly NavGrid grid;
        readonly UnitTable units;
        readonly VisionMap vision;
        readonly ArmourTable armour;
        readonly BattleRules rules;
        readonly Random rng;
        readonly Random deathRng;
        readonly List<Defender> defenders = new List<Defender>();
        readonly List<Attacker> attackers = new List<Attacker>();
        readonly List<Drone> drones = new List<Drone>();
        readonly List<Projectile> projectiles = new List<Projectile>();
        readonly List<ShotTrace> traces = new List<ShotTrace>();
        struct PendingHit { public float Due; public Unit Shooter, Victim; public float Damage; }
        readonly List<PendingHit> pendingHits = new List<PendingHit>();
        const float TraceKeepS = 1.5f;
        readonly List<Spawn> spawns = new List<Spawn>();
        readonly List<Sighting> sightings = new List<Sighting>();
        readonly Dictionary<string, Route> routes = new Dictionary<string, Route>();
        // Squads (#153) by "wave|name", in the order they planned.
        readonly Dictionary<string, Squad> squads = new Dictionary<string, Squad>();
        readonly List<Squad> squadOrder = new List<Squad>();
        // Squad styles (#153): bands by key, in the order they formed.
        readonly Dictionary<string, Band> bands = new Dictionary<string, Band>();
        readonly List<Band> bandOrder = new List<Band>();
        readonly Dictionary<string, UnitStats> stats = new Dictionary<string, UnitStats>();
        int routesVersion;
        int nextId = 1;
        int nextSpawn;
        bool waveQueued;
        float visionTimer = VisionInterval;

        public BattlePhase Phase { get; private set; } = BattlePhase.Preparation;
        public float Budget { get; private set; }
        public IReadOnlyList<Defender> Defenders => defenders;
        public IReadOnlyList<Attacker> Attackers => attackers;
        /// <summary>Drones in the air now.</summary>
        public IReadOnlyList<Drone> Drones => drones;
        /// <summary>Shells, grenades and missiles in the air now.</summary>
        public IReadOnlyList<Projectile> Projectiles => projectiles;
        /// <summary>Bullets and tank rounds of the last moments, for drawing.</summary>
        public IReadOnlyList<ShotTrace> ShotTraces => traces;
        public float RunSpeedMps { get; }
        public BattleOutcome Outcome { get; private set; } = BattleOutcome.Ongoing;
        public float RoundTime { get; private set; }
        /// <summary>Damage the attackers have done to our line by reaching the rear edge.</summary>
        public float LineDamage { get; private set; }
        public float LineHealth { get; }
        /// <summary>Attackers still waiting to enter the field.</summary>
        public int Pending => spawns.Count - nextSpawn;
        /// <summary>The current wave (0 before the first).</summary>
        public int WaveNumber { get; private set; }
        public IReadOnlyDictionary<string, UnitStats> Stats => stats;

        /// <param name="vision">Obstacles for sight and cover. Without it everything within sight radius is seen and nothing gives cover.</param>
        /// <param name="armour">Armour table. Without it armour does not reduce damage.</param>
        /// <param name="lineHealth">Overrides the rules' line health when given.</param>
        /// <param name="rules">Battle rules (battle_rules.csv). Without them the defaults are used.</param>
        public Battle(NavGrid grid, UnitTable units, float budget, VisionMap vision = null, ArmourTable armour = null,
            float lineHealth = -1f, int seed = 1, BattleRules rules = null)
        {
            this.grid = grid;
            this.units = units;
            this.vision = vision;
            this.armour = armour;
            this.rules = rules ?? new BattleRules();
            LineHealth = lineHealth > 0f ? lineHealth : this.rules.LineHealth;
            rng = new Random(seed);
            formationRng = new Random(unchecked(seed * 7919 + 17));   // apart from combat rolls
            styleRng = new Random(unchecked(seed * 104729 + 31));
            deathRng = new Random(unchecked(seed * 15485863 + 7));   // death looks only (#158)
            Budget = budget;
            if (this.rules.EdgeMarginM > 0f && grid.EdgeMarginM <= 0f) grid.BlockEdges(this.rules.EdgeMarginM);
            routesVersion = grid.Version;
            RunSpeedMps = units.TryGet(RunBaseUnitId, out var baseUnit) && baseUnit.SpeedMps > 0f
                ? baseUnit.SpeedMps * this.rules.RunSpeedMultiplier
                : 18f;
        }

        readonly Random formationRng;
        // Squad styles (#153): their own random numbers, so units without a style move exactly as before.
        readonly Random styleRng;

        /// <summary>Formation from the route: column while the way is free or can go round known defence, assault
        /// line when every way crosses it. Sets the place beside the route.</summary>
        void SetFormation(Attacker a)
        {
            // Squad style column (#153): one behind another on the route itself.
            if (a.Style == SquadStyle.Column) { a.Formation = Formation.Column; a.Offset = 0f; return; }
            var f = a.Mode == RouteMode.Safest ? Formation.Line : Formation.Column;
            // Herd: a random place in the clump, whatever the formation (no clean line).
            if (a.Style == SquadStyle.Herd) { a.Formation = f; a.Offset = HerdOffset(HerdRadius(a.Band)); return; }
            if (f == a.Formation && (a.Offset != 0f || a.CurrentOffset != 0f)) return;
            a.Formation = f;
            bool vehicle = a.Class == UnitClass.Vehicle;
            float half = f == Formation.Line
                ? (vehicle ? rules.LineWidthVehicleM : rules.LineWidthM) / 2f
                : (vehicle ? 0f : rules.ColumnJitterM);
            a.Offset = half > 0f ? (float)(formationRng.NextDouble() * 2.0 - 1.0) * half : 0f;
        }

        /// <summary>After moving along the route: step sideways towards its place in the formation, as far as the
        /// ground lets it (never onto a cell it cannot walk).</summary>
        void PlaceBesideRoute(Attacker a, float dt)
        {
            if (a.Path == null || a.Path.Count < 2) return;
            int i = Math.Min(a.PathIndex, a.Path.Count - 2);
            float ax = grid.CenterX(a.Path[i]), ay = grid.CenterY(a.Path[i]);
            float bx = grid.CenterX(a.Path[i + 1]), by = grid.CenterY(a.Path[i + 1]);
            float dx = bx - ax, dy = by - ay, len = (float)Math.Sqrt(dx * dx + dy * dy);
            if (len < 1e-3f) return;
            float px = -dy / len, py = dx / len;   // to the right of the way it goes
            float step = Math.Max(0.5f, a.Def.SpeedMps * 0.5f) * dt;
            float want = a.CurrentOffset + Math.Max(-step, Math.Min(step, a.Offset - a.CurrentOffset));
            float cx = a.X, cy = a.Y;
            // The ground decides how far out it can stand: halve the offset until the cell is walkable.
            for (int k = 0; k < 4; k++)
            {
                float x = cx + px * want, y = cy + py * want;
                if (x >= 0f && y >= 0f && x <= grid.Width && y <= grid.Height &&
                    !float.IsPositiveInfinity(a.MoveCost != null ? a.MoveCost[grid.CellAt(x, y)] : 1f))
                {
                    a.X = x; a.Y = y;
                    a.CurrentOffset = want;
                    return;
                }
                want *= 0.5f;
            }
            a.CurrentOffset = 0f;
        }

        /// <summary>
        /// Smooth steering (#90, Yaroslav: units must not hug obstacle contours and the map edge). The body follows its
        /// route point: it turns at most max_turn_deg_per_s towards it (a turning radius of speed / turn rate, so it cuts
        /// the corners of the cell route) and moves as far as the route point moved plus a catch-up share of the gap.
        /// It never steps onto ground it cannot cross (then it goes straight at the route point) and never falls more than
        /// steer_leash_m behind.
        /// </summary>
        void Steer(Attacker a, float moved, float dt)
        {
            float bx = a.X, by = a.Y, cx = a.RouteX, cy = a.RouteY;
            float dx = cx - bx, dy = cy - by, dist = (float)Math.Sqrt(dx * dx + dy * dy);
            if (dist < 1e-4f) return;
            float want = (float)Math.Atan2(dy, dx);
            if (dist > rules.SteerLeashM) { a.X = cx; a.Y = cy; a.Heading = want; return; }
            float diff = want - a.Heading;
            while (diff > Math.PI) diff -= (float)(2.0 * Math.PI);
            while (diff < -Math.PI) diff += (float)(2.0 * Math.PI);
            float maxTurn = a.Def.MaxTurnDegPerS * (float)(Math.PI / 180.0) * dt;
            a.Heading += Math.Max(-maxTurn, Math.Min(maxTurn, diff));
            float step = Math.Min(dist, moved + rules.SteerCatchUpPerS * dist * dt);
            float nx = bx + (float)Math.Cos(a.Heading) * step, ny = by + (float)Math.Sin(a.Heading) * step;
            if (!CanStand(a, nx, ny))
            {
                nx = bx + dx / dist * step; ny = by + dy / dist * step;
                a.Heading = want;
                if (!CanStand(a, nx, ny)) { nx = cx; ny = cy; }
            }
            a.X = nx; a.Y = ny;
        }

        bool CanStand(Attacker a, float x, float y) =>
            x >= 0f && y >= 0f && x <= grid.Width && y <= grid.Height &&
            !float.IsPositiveInfinity(a.MoveCost != null ? a.MoveCost[grid.CellAt(x, y)] : 1f);

        UnitStats StatsFor(UnitDef d)
        {
            UnitStats s;
            if (!stats.TryGetValue(d.Id, out s)) { s = new UnitStats(); stats[d.Id] = s; }
            return s;
        }

        public void StartRound()
        {
            if (Phase == BattlePhase.Preparation) { Phase = BattlePhase.Round; ResetWaveKills(); BuildPhase++; }
            SecondsToNextWave = 0f;
        }

        /// <summary>The current build phase (#184): 0 before the first wave, +1 with each wave started. Units bought in
        /// the build phase that is still running sell back at sell_refund_same_phase.</summary>
        public int BuildPhase { get; private set; }

        /// <summary>Early call (#184): seconds left in the gap between waves (battle_rules wave_gap_s, counted from the
        /// moment a wave is held). 0 before the first wave and while a wave runs.</summary>
        public float SecondsToNextWave { get; internal set; }

        /// <summary>Count the gap between waves down by <paramref name="dt"/> seconds (preparation only). The game and
        /// <see cref="Run.TickGap"/> call it; the battle never starts a wave on its own.</summary>
        public void TickGap(float dt)
        {
            if (Phase == BattlePhase.Preparation && dt > 0f) SecondsToNextWave = Math.Max(0f, SecondsToNextWave - dt);
        }

        /// <summary>The money an early call would pay now: seconds left in the gap × battle_rules early_call_money_per_s,
        /// rounded down.</summary>
        public float EarlyCallBonus =>
            Phase == BattlePhase.Preparation ? (float)Math.Floor(SecondsToNextWave * rules.EarlyCallMoneyPerS + 1e-4f) : 0f;

        /// <summary>
        /// Early call (#184, #183 item 1): the next wave starts now and the defence gets <see cref="EarlyCallBonus"/>.
        /// Queue the wave first (<see cref="Run.StartNextWave"/> does both). Returns the money paid; 0 and nothing
        /// happens outside preparation.
        /// </summary>
        public float CallNextWaveEarly()
        {
            if (Phase != BattlePhase.Preparation) return 0f;
            float bonus = EarlyCallBonus;
            Budget += bonus;
            StartRound();
            return bonus;
        }

        public bool TryPlace(string unitId, float x, float y, out Defender placed, out string why)
        {
            placed = null;
            if (!units.TryGet(unitId, out var def)) { why = "No such unit"; return false; }
            if (!def.IsDefence) { why = "Not a defender"; return false; }
            if (def.IsSupportCall) { why = "A support call is not placed: call it on a point"; return false; }
            float cost = CostOf(unitId);
            if (cost > Budget) { why = "Not enough budget"; return false; }
            int house = HouseAt(x, y);
            if (house >= 0 && !HouseDoor(house, null, out x, out y, out why)) return false;
            if (!CheckSpot(x, y, out var flow, out why)) return false;

            Budget -= cost;
            bought.TryGetValue(unitId, out int n);
            bought[unitId] = n + 1;
            var d = new Defender { Id = nextId++, Def = def, Hp = def.Hp, PaidCost = cost };
            NotePaid(d, cost);
            defenders.Add(d);
            StatsFor(def).Spawned++;
            if (house >= 0) { d.House = house; houseOccupant[house] = d.Id; }
            Send(d, flow, x, y);
            placed = d;
            return true;
        }

        readonly Dictionary<string, int> bought = new Dictionary<string, int>();

        /// <summary>The price of the next unit of this type: build_cost, raised by cost_increase for every one bought
        /// before in this battle (sold or lost ones still count).</summary>
        public float CostOf(string unitId)
        {
            if (!units.TryGet(unitId, out var def)) return float.PositiveInfinity;
            bought.TryGetValue(unitId, out int n);
            return def.CostAfter(n);
        }

        readonly List<DugTrench> trenches = new List<DugTrench>();
        public IReadOnlyList<DugTrench> Trenches => trenches;

        /// <summary>The price of a trench (obstacles.csv trench build_cost), or infinity when it cannot be dug.</summary>
        public float TrenchCost =>
            vision != null && vision.Table.TryGet("trench", out var t) && t.Buildable ? t.BuildCost : float.PositiveInfinity;

        /// <summary>Dig a trench here (Yaroslav 2026-11-17): a round firing position trench_radius_m across that gives
        /// trench cover to whoever stands in it. It does not change how anyone moves. Stays for the whole run.</summary>
        public bool TryDig(float x, float y, out string why)
        {
            float cost = TrenchCost;
            if (float.IsPositiveInfinity(cost)) { why = "No trench in the obstacle table"; return false; }
            if (cost > Budget) { why = "Not enough budget"; return false; }
            if (x < 0f || y < 0f || x > grid.Width || y > grid.Height) { why = "Outside the field"; return false; }
            if (y < PlacementMinY) { why = "Too close to the enemy: dig in the lower part of the field"; return false; }
            int cell = grid.CellAt(x, y);
            if (float.IsPositiveInfinity(grid.Cost(UnitClass.Infantry)[cell])) { why = "Cannot dig there"; return false; }
            vision.Table.TryGet("trench", out var t);
            float r = rules.TrenchRadiusM;
            vision.PlaceObject(t, x, y, r);
            trenches.Add(new DugTrench { X = x, Y = y, RadiusM = r });
            Budget -= cost;
            why = "";
            return true;
        }

        readonly List<BuiltObject> built = new List<BuiltObject>();
        /// <summary>Wire and hedgehogs the player built, oldest first (trenches are in <see cref="Trenches"/>).</summary>
        public IReadOnlyList<BuiltObject> Built => built;

        /// <summary>The price of an engineering object (obstacles.csv build_cost), or infinity when it cannot be built.</summary>
        public float BuildCostOf(string obstacleId) =>
            vision != null && vision.Table.TryGet(obstacleId, out var o) && o.Buildable ? o.BuildCost : float.PositiveInfinity;

        /// <summary>
        /// Build an engineering object here (#84): every buildable row of obstacles.csv. A trench is dug as in
        /// <see cref="TryDig"/>. Wire and hedgehogs put their move costs on a patch of build_radius_m: wire slows
        /// infantry a lot and vehicles a little; hedgehogs stop vehicles and infantry walk through slowly. A build that
        /// would leave a unit class no way across the field is refused. Stays for the whole run.
        /// </summary>
        public bool TryBuild(string obstacleId, float x, float y, out string why) => TryBuild(obstacleId, x, y, 0f, out why);

        /// <summary>
        /// Build turned to an angle (#90, Yaroslav: wire at about 35° down the field so attackers run along it and line
        /// up). A row with build_width_m is a strip 2 × build_radius_m long and build_width_m wide (at least 1.5 cells, so
        /// nobody slips through diagonally between two of its cells), turned by <paramref name="angleDeg"/>: 0 = across the
        /// field, positive = its right end further down towards our line. A row without a width is a round patch and the
        /// angle does not matter. The last way across still cannot be closed: the player chooses where the gap is.
        /// </summary>
        public bool TryBuild(string obstacleId, float x, float y, float angleDeg, out string why)
        {
            if (vision == null || !vision.Table.TryGet(obstacleId, out var o) || !o.Buildable) { why = "Cannot build that"; return false; }
            if (obstacleId.Equals("trench", StringComparison.OrdinalIgnoreCase)) return TryDig(x, y, out why);
            if (o.BuildCost > Budget) { why = "Not enough budget"; return false; }
            if (x < 0f || y < 0f || x > grid.Width || y > grid.Height) { why = "Outside the field"; return false; }
            if (y < PlacementMinY) { why = "Too close to the enemy: build in the lower part of the field"; return false; }
            int cell = grid.CellAt(x, y);
            if (float.IsPositiveInfinity(grid.Cost(UnitClass.Infantry)[cell])) { why = "Cannot build there"; return false; }
            var b = ShapeOf(o, x, y, angleDeg);
            var f = b.Shape;
            if (!grid.KeepsAWay(UnitClass.Vehicle, o, f) || !grid.KeepsAWay(UnitClass.Infantry, o, f))
            { why = "That would close the last way across"; return false; }
            vision.PlaceObject(o, f);
            grid.PlaceObject(o, f);
            built.Add(b);
            Budget -= o.BuildCost;
            why = "";
            return true;
        }

        /// <summary>What a build of this row here would cover (for a placement preview; nothing is built).</summary>
        public BuiltObject PreviewBuild(string obstacleId, float x, float y, float angleDeg) =>
            vision != null && vision.Table.TryGet(obstacleId, out var o) ? ShapeOf(o, x, y, angleDeg)
                : new BuiltObject { ObstacleId = obstacleId, X = x, Y = y };

        static BuiltObject ShapeOf(Obstacle o, float x, float y, float angleDeg)
        {
            float r = o.BuildRadiusM > 0f ? o.BuildRadiusM : NavGrid.CellSize / 2f;
            var b = new BuiltObject { ObstacleId = o.Id, X = x, Y = y, RadiusM = r, LengthM = 2f * r };
            if (o.BuildWidthM > 0f)
            {
                float a = angleDeg % 180f;   // a strip turned by 180° is the same strip
                if (a > 90f) a -= 180f; else if (a <= -90f) a += 180f;
                b.AngleDeg = a;
                b.WidthM = Math.Max(o.BuildWidthM, NavGrid.CellSize * 1.5f);
            }
            return b;
        }

        /// <summary>Order an FPV launcher to search at this field point on future launches.
        /// No external detection is needed. RangeM bounds launch waypoints, DroneSightRangeM governs onboard search.</summary>
        public bool TrySetDroneWaypoint(int defenderId, float x, float y, out string why)
        {
            var op = defenders.Find(d => d.Id == defenderId);
            if (op == null || op.Def.Behaviour != "fpv_launcher") { why = "Not an FPV operator"; return false; }
            if (x < 0f || x > grid.Width || y < 0f || y > grid.Height)
            { why = "Waypoint outside field"; return false; }
            float dx = x - op.X, dy = y - op.Y;
            if (dx * dx + dy * dy > op.Def.RangeM * op.Def.RangeM)
            { why = "Waypoint beyond FPV flight range"; return false; }
            op.HasDroneWaypoint = true;
            op.DroneWaypointX = x;
            op.DroneWaypointY = y;
            why = "";
            return true;
        }

        public bool TryMove(int defenderId, float x, float y, out string why)
        {
            var d = defenders.Find(e => e.Id == defenderId);
            if (d == null) { why = "No such defender"; return false; }
            if (d.Reinforcement) { why = "Reinforcements hold where they were called"; return false; }
            int house = HouseAt(x, y);
            if (house >= 0 && !HouseDoor(house, d, out x, out y, out why)) return false;
            if (!CheckSpot(x, y, out var flow, out why)) return false;
            LeaveHouse(d);
            if (house >= 0) { d.House = house; houseOccupant[house] = d.Id; }
            Send(d, flow, x, y);
            return true;
        }

        public void Remove(int defenderId)
        {
            foreach (var e in defenders) if (e.Id == defenderId) LeaveHouse(e);
            defenders.RemoveAll(e => e.Id == defenderId);
        }

        // Houses (2026-11-27): one defender per house. A defender sent into a house runs to its door cell (the nearest
        // cell it can stand on), then stands at the middle of the house with the house_inside cover.
        readonly Dictionary<int, int> houseOccupant = new Dictionary<int, int>();

        /// <summary>The defender in this house, or -1.</summary>
        public int HouseOccupant(int house) => houseOccupant.TryGetValue(house, out int id) ? id : -1;

        /// <summary>The house at this point (inside its outline, or within 4 m of its middle), or -1.</summary>
        public int HouseAt(float x, float y)
        {
            if (vision == null) return -1;
            var hs = vision.Houses;
            for (int i = 0; i < hs.Count; i++)
            {
                float dx = x - hs[i].X, dy = y - hs[i].Y;
                if (Geometry.InPoly(x, y, hs[i].Poly) || dx * dx + dy * dy <= 16f) return i;
            }
            return -1;
        }

        bool HouseDoor(int house, Defender mover, out float x, out float y, out string why)
        {
            var h = vision.Houses[house];
            x = h.X; y = h.Y;
            if (houseOccupant.TryGetValue(house, out int who) && (mover == null || who != mover.Id)) { why = "The house is taken"; return false; }
            var cost = grid.Cost(UnitClass.Infantry);
            float best = float.MaxValue;
            for (float r = 2f; r <= 16f; r += 1f)
            {
                for (int k = 0; k < 16; k++)
                {
                    double a = k * Math.PI / 8.0;
                    float px = h.X + r * (float)Math.Cos(a), py = h.Y + r * (float)Math.Sin(a);
                    if (px < 0f || py < 0f || px > grid.Width || py > grid.Height) continue;
                    int cell = grid.CellAt(px, py);
                    if (float.IsPositiveInfinity(cost[cell])) continue;
                    float dd = (px - h.X) * (px - h.X) + (py - h.Y) * (py - h.Y);
                    if (dd < best) { best = dd; x = grid.CenterX(cell); y = grid.CenterY(cell); }
                }
                if (best < float.MaxValue) break;
            }
            if (best == float.MaxValue) { why = "No way into the house"; return false; }
            why = "";
            return true;
        }

        void LeaveHouse(Defender d)
        {
            if (d.House >= 0 && houseOccupant.TryGetValue(d.House, out int who) && who == d.Id) houseOccupant.Remove(d.House);
            d.House = -1;
        }

        /// <summary>Defenders may not be placed or moved closer to the enemy edge than this (metres from it). The game
        /// sets it from battle_rules placement_zone_start; 0 = anywhere.</summary>
        public float PlacementMinY { get; set; }

        readonly List<Loss> losses = new List<Loss>();

        /// <summary>Our defenders killed so far in this battle, oldest first.</summary>
        public IReadOnlyList<Loss> Losses => losses;

        // Kills of the current wave, by unit type: (count, reward value of one). Cleared when a new wave starts.
        readonly Dictionary<string, KeyValuePair<int, float>> waveKills = new Dictionary<string, KeyValuePair<int, float>>();
        // Kill money of the current wave already paid into the budget, and money of earlier waves never collected.
        float paidThisWave, carriedRewards;

        /// <summary>
        /// Kill money of the current wave (battle_rules kill_reward_share × reward_value or threat_value), paid or not.
        /// With kill_reward_group_discount (Yaroslav 2026-12-04) the kills of one type are paid like a crowd:
        /// value × n^group_threat_exponent, the same discount the wave planner uses, so a horde wave is not easier.
        /// </summary>
        public float WaveRewards
        {
            get
            {
                float sum = 0f;
                foreach (var kv in waveKills)
                {
                    int n = kv.Value.Key; float v = kv.Value.Value;
                    sum += rules.KillRewardGroupDiscount ? WavePlan.GroupThreat(v, n, rules.GroupThreatExponent) : v * n;
                }
                return sum * rules.KillRewardShare;
            }
        }

        /// <summary>Kill rewards earned and not yet paid. With battle_rules kill_reward_only_if_held FALSE (#184,
        /// Yaroslav 2026-12-07) every kill is paid at once, so this stays 0; TRUE keeps them until the wave is held.</summary>
        public float Rewards => Math.Max(0f, carriedRewards + WaveRewards - paidThisWave);

        /// <summary>Pay the earned kill rewards into the budget (the game does it when a wave is held). Returns them.</summary>
        public float CollectRewards()
        {
            float r = Rewards;
            Budget += r;
            carriedRewards = 0f;
            paidThisWave = WaveRewards;
            return r;
        }

        // A kill was counted: with kill rewards always paid (#184) the new money goes into the budget now.
        void PayKillsNow()
        {
            if (rules.KillRewardOnlyIfHeld) return;
            float earned = WaveRewards, due = earned - paidThisWave;
            if (due > 0f) Budget += due;
            paidThisWave = earned;
        }

        // A new wave starts: kills count from zero again (the crowd discount is per wave).
        void ResetWaveKills()
        {
            carriedRewards = Rewards;
            waveKills.Clear();
            paidThisWave = 0f;
        }

        /// <summary>Add money to the defence (wave income, rewards).</summary>
        public void AddBudget(float amount) { if (amount > 0f) Budget += amount; }

        /// <summary>Peak bonus (#184, Yaroslav 2026-12-07): battle_rules peak_bonus_money for holding a wave whose number is
        /// a multiple of peak_bonus_every (the peak of a block of waves), else 0. <see cref="PayWave"/> pays it.</summary>
        public float PeakBonus(int wave)
        {
            int every = (int)Math.Round(rules.PeakBonusEvery);
            return every > 0 && wave > 0 && wave % every == 0 ? Math.Max(0f, rules.PeakBonusMoney) : 0f;
        }

        /// <summary>After a held wave (#88): pay the earned kill rewards, battle_rules wave_income and the peak bonus into the budget,
        /// and give every defender on the field xp_per_wave_held experience. Returns the money paid. The game (<see cref="Run"/>) and the balance harness call this once per held wave.</summary>
        public float PayWave()
        {
            foreach (var d in defenders) if (d.Alive) GiveXp(d, rules.XpPerWaveHeld);
            float paid = CollectRewards();
            if (rules.WaveIncome > 0f) { Budget += rules.WaveIncome; paid += rules.WaveIncome; }
            float peak = PeakBonus(WaveNumber);
            Budget += peak;
            return paid + peak;
        }

        // ---- upgrade paths (#88) --------------------------------------------------------------------------------
        // A placed defender can be changed into a next step of its path (a units.csv row whose requires names it,
        // e.g. rifle_squad -> marksman -> sniper) between waves. It keeps its place, its share of hp and its id; the
        // player pays the difference of the two prices (the next step's price, with cost_increase, minus build_cost of
        // what it is now).

        /// <summary>The next steps a defender can be upgraded to (units.csv requires).</summary>
        public List<UnitDef> UpgradesOf(Defender d) => units.UpgradesOf(d.Def.Id);

        /// <summary>What upgrading this defender to <paramref name="toUnitId"/> costs now, or infinity when it is not a
        /// next step of its path.</summary>
        public float UpgradeCost(Defender d, string toUnitId)
        {
            if (d == null || !units.TryGet(toUnitId, out var to) || !to.IsDefence || to.IsSupportCall ||
                !to.Requires.Equals(d.Def.Id, StringComparison.OrdinalIgnoreCase)) return float.PositiveInfinity;
            float cost = Math.Max(0f, CostOf(toUnitId) - d.Def.BuildCost);
            return cost * (1f - UpgradeDiscount(d));
        }

        /// <summary>Share taken off this defender's next upgrade by its veteran level (battle_rules
        /// veteran_upgrade_discount), or 0 when it has no new level since its last discounted step.</summary>
        public float UpgradeDiscount(Defender d)
        {
            if (d == null || d.VeteranLevel <= d.DiscountLevelUsed) return 0f;
            var t = rules.VeteranUpgradeDiscount;
            if (t == null || t.Length == 0) return 0f;
            return Math.Max(0f, Math.Min(1f, t[Math.Min(d.VeteranLevel, t.Length) - 1]));
        }

        /// <summary>Upgrade a placed defender to the next step of its path, between waves only.</summary>
        public bool TryUpgrade(int defenderId, string toUnitId, out string why)
        {
            var d = defenders.Find(e => e.Id == defenderId);
            if (d == null || !d.Alive) { why = "No such defender"; return false; }
            if (Phase != BattlePhase.Preparation) { why = "Upgrades only between waves"; return false; }
            float cost = UpgradeCost(d, toUnitId);
            if (float.IsPositiveInfinity(cost)) { why = "Not a next step of this unit's path"; return false; }
            if (cost > Budget) { why = "Not enough budget"; return false; }
            var to = units.Get(toUnitId);
            if (UpgradeDiscount(d) > 0f) d.DiscountLevelUsed = d.VeteranLevel;
            Budget -= cost;
            bought.TryGetValue(toUnitId, out int n);
            bought[toUnitId] = n + 1;
            float share = d.Def.Hp > 0f ? Math.Max(0f, Math.Min(1f, d.Hp / d.Def.Hp)) : 1f;
            d.Def = to;
            d.Hp = to.Hp * share;
            d.PaidCost += cost;
            NotePaid(d, cost);
            d.ReloadLeft = 0f;
            d.DroneInFlight = false;
            if (!to.CanBeVeteran) d.VeteranLevel = 0;
            StatsFor(to).Spawned++;
            why = "";
            return true;
        }

        // ---- reinforcements (#184, Yaroslav 2026-12-07, #183 item 5) --------------------------------------------------
        // The player taps a point during a wave: battle_rules reinforce_count free reinforce_unit units stand there at
        // once (within 3 m), fight for reinforce_lifetime_s and leave. Then the call waits reinforce_cooldown_s (round time).

        /// <summary>Seconds of wave time until reinforcements can be called again (0 = ready).</summary>
        public float ReinforceCooldownLeft { get; private set; }

        /// <summary>Reinforcements can be called now: a wave runs, the cooldown is over and the rules name a unit.</summary>
        public bool CanCallReinforcements =>
            Phase == BattlePhase.Round && Outcome == BattleOutcome.Ongoing && ReinforceCooldownLeft <= 0f &&
            rules.ReinforceCount >= 1f && units.TryGet(rules.ReinforceUnit ?? "", out var def) && def.IsDefence;

        /// <summary>Call reinforcements on a point (see <see cref="CallReinforcements(float, float, out string)"/>).</summary>
        public bool CallReinforcements(float x, float y) => CallReinforcements(x, y, out _);

        /// <summary>
        /// Reinforcements (#184): reinforce_count free reinforce_unit units stand within 3 m of the point at once (no
        /// running in). They leave after reinforce_lifetime_s or when the wave ends; they pay nothing back, get no
        /// experience and are not losses. Only during a wave, once per reinforce_cooldown_s.
        /// </summary>
        public bool CallReinforcements(float x, float y, out string why)
        {
            if (Phase != BattlePhase.Round || Outcome != BattleOutcome.Ongoing) { why = "Reinforcements only during a wave"; return false; }
            if (ReinforceCooldownLeft > 0f) { why = "Reinforcements are not ready"; return false; }
            if (!units.TryGet(rules.ReinforceUnit ?? "", out var def) || !def.IsDefence || rules.ReinforceCount < 1f)
            { why = "No reinforcements in the rules"; return false; }
            if (!CheckSpot(x, y, out _, out why)) return false;
            int n = (int)Math.Round(rules.ReinforceCount);
            float r = n > 1 ? ReinforceSpreadM : 0f;
            for (int i = 0; i < n; i++)
            {
                double ang = 2.0 * Math.PI * i / n;
                float px = x + r * (float)Math.Cos(ang), py = y + r * (float)Math.Sin(ang);
                if (!CanStandDefender(px, py)) { px = x; py = y; }
                var d = new Defender
                {
                    Id = nextId++, Def = def, Hp = def.Hp, Reinforcement = true,
                    LeavesAt = RoundTime + Math.Max(0f, rules.ReinforceLifetimeS),
                    X = px, Y = py, TargetX = px, TargetY = py, PrevX = px, PrevY = py, State = DefenderState.Standing,
                };
                defenders.Add(d);
            }
            ReinforceCooldownLeft = Math.Max(0f, rules.ReinforceCooldownS);
            why = "";
            return true;
        }

        /// <summary>How far from the tapped point the reinforcements stand (#184: within 3 m).</summary>
        const float ReinforceSpreadM = 1.5f;

        bool CanStandDefender(float x, float y) =>
            x >= 0f && y >= 0f && x <= grid.Width && y <= grid.Height && y >= PlacementMinY &&
            !float.IsPositiveInfinity(grid.Cost(UnitClass.Infantry)[grid.CellAt(x, y)]);

        void TickReinforcements(float dt)
        {
            if (ReinforceCooldownLeft > 0f) ReinforceCooldownLeft = Math.Max(0f, ReinforceCooldownLeft - dt);
            RemoveReinforcements(false);
        }

        // Reinforcements whose time is up (or all of them) leave the field: no refund, no loss.
        void RemoveReinforcements(bool all)
        {
            for (int i = defenders.Count - 1; i >= 0; i--)
            {
                var d = defenders[i];
                if (!d.Reinforcement || (!all && RoundTime < d.LeavesAt)) continue;
                foreach (var dr in drones) if (dr.Alive && dr.Owner == d) dr.Alive = false;
                LeaveHouse(d);
                d.Alive = false;
                defenders.RemoveAt(i);
            }
            drones.RemoveAll(dr => !dr.Alive);
        }

        // Money paid for a defender now: in preparation it belongs to this build phase (#184).
        void NotePaid(Defender d, float cost)
        {
            if (Phase != BattlePhase.Preparation) { d.PaidInPhase = -1; d.PhasePaid = 0f; return; }
            if (d.PaidInPhase != BuildPhase) { d.PaidInPhase = BuildPhase; d.PhasePaid = 0f; }
            d.PhasePaid += cost;
        }

        /// <summary>
        /// What selling this defender gives back now (#184, Yaroslav 2026-12-07): what was paid for it in the build phase
        /// that is still running comes back × sell_refund_same_phase (full), everything paid earlier × sell_refund.
        /// </summary>
        public float RefundOf(Defender d)
        {
            if (d == null) return 0f;
            float same = Phase == BattlePhase.Preparation && d.PaidInPhase == BuildPhase ? Math.Min(d.PhasePaid, d.PaidCost) : 0f;
            return Math.Max(0f, same * rules.SellRefundSamePhase + (d.PaidCost - same) * rules.SellRefund);
        }

        /// <summary>Sell a defender for <see cref="RefundOf"/> (battle_rules sell_refund and sell_refund_same_phase).</summary>
        public bool TrySell(int defenderId, out float refund)
        {
            var d = defenders.Find(e => e.Id == defenderId);
            return TrySell(d, d != null ? RefundOf(d) : 0f, out refund);
        }

        /// <summary>Take a defender off the field and give back <paramref name="refundShare"/> of its build cost. Its
        /// drones in the air are lost.</summary>
        public bool TrySell(int defenderId, float refundShare, out float refund)
        {
            var d = defenders.Find(e => e.Id == defenderId);
            return TrySell(d, d != null ? d.PaidCost * refundShare : 0f, out refund);
        }

        bool TrySell(Defender d, float amount, out float refund)
        {
            refund = 0f;
            if (d == null) return false;
            foreach (var dr in drones) if (dr.Alive && dr.Owner == d) { dr.Alive = false; }
            drones.RemoveAll(dr => !dr.Alive);
            LeaveHouse(d);
            defenders.Remove(d);
            refund = Math.Max(0f, amount);
            Budget += refund;
            return true;
        }

        /// <summary>After a held wave: back to preparation, so defenders placed or moved now stand there at once
        /// (no running in). False while the wave is still being fought or the battle is lost.</summary>
        public bool BackToPreparation()
        {
            if (Phase != BattlePhase.Round || Outcome != BattleOutcome.Won || attackers.Count > 0 || Pending > 0) return false;
            foreach (var dr in drones) dr.Alive = false;   // they come back to their operators
            drones.Clear();
            RemoveReinforcements(true);
            foreach (var d in defenders)
            {
                d.ReloadLeft = 0f;
                d.DroneInFlight = false;
                if (d.State == DefenderState.Running) Arrive(d);
            }
            ReturnWounded();
            Phase = BattlePhase.Preparation;
            SecondsToNextWave = Math.Max(0f, rules.WaveGapS);
            return true;
        }

        bool CheckSpot(float x, float y, out FlowField flow, out string why)
        {
            flow = null;
            if (x < 0f || y < 0f || x > grid.Width || y > grid.Height) { why = "Outside the field"; return false; }
            if (y < PlacementMinY) { why = "Too close to the enemy: place in the lower part of the field"; return false; }
            int cell = grid.CellAt(x, y);
            if (float.IsPositiveInfinity(grid.Cost(UnitClass.Infantry)[cell])) { why = "Cannot stand there"; return false; }
            flow = FlowField.To(grid, UnitClass.Infantry, cell);
            if (EntryCell(flow) < 0) { why = "No way to get there from the bottom edge"; return false; }
            why = "";
            return true;
        }

        // The bottom-edge cell with the shortest way to the target.
        int EntryCell(FlowField flow)
        {
            int best = -1;
            double bestDist = double.PositiveInfinity;
            int row = grid.Rows - 1;
            for (int c = 0; c < grid.Cols; c++)
            {
                int i = row * grid.Cols + c;
                if (flow.Dist[i] < bestDist) { bestDist = flow.Dist[i]; best = i; }
            }
            return best;
        }

        void Send(Defender d, FlowField flow, float x, float y)
        {
            d.TargetX = x;
            d.TargetY = y;
            if (Phase == BattlePhase.Preparation)
            {
                d.X = x; d.Y = y;
                d.State = DefenderState.Standing;
                d.Path = null;
                EnterHouse(d);
                return;
            }
            d.Path = flow.Trace(EntryCell(flow));
            d.PathIndex = 0;
            d.SegmentDone = 0f;
            d.X = grid.CenterX(d.Path[0]);
            d.Y = grid.CenterY(d.Path[0]);
            d.State = DefenderState.Running;
            if (d.Path.Count == 1) Arrive(d);
        }

        /// <summary>
        /// Start a new wave: attackers queued from now on belong to it. Attackers plan their routes from what was
        /// learnt about the defence in earlier waves (each unit type with its own lag, <c>adaptation_lag_waves</c>).
        /// </summary>
        public int BeginWave()
        {
            WaveNumber++;
            return WaveNumber;
        }

        /// <summary>
        /// Queue attackers into the current wave: <paramref name="count"/> units of <paramref name="unitId"/>, the first
        /// after <paramref name="delay"/> seconds from now, then one every <paramref name="interval"/> seconds.
        /// Starts wave 1 if no wave was begun. Aircraft fly straight in from the top edge (see FlyAircraft).
        /// <paramref name="squad"/> (#153, waves.csv <c>group</c>): units queued into the current wave with the same
        /// squad name take one route together; null = each plans alone.
        /// </summary>
        public bool QueueWave(string unitId, int count, float delay, float interval, string squad = null)
        {
            if (!units.TryGet(unitId, out var def) || def.IsDefence) return false;
            if (WaveNumber == 0) BeginWave();
            // Times count from now, so a second wave can be sent while the round runs (or after a won wave).
            for (int i = 0; i < count; i++)
                spawns.Add(new Spawn { Time = RoundTime + delay + i * interval, UnitId = unitId, Wave = WaveNumber, Squad = squad });
            // Sort only what has not spawned yet.
            spawns.Sort(nextSpawn, spawns.Count - nextSpawn, new SpawnOrder());
            waveQueued = true;
            if (Outcome == BattleOutcome.Won) Outcome = BattleOutcome.Ongoing;
            return true;
        }

        /// <summary>Advance the round by dt seconds. Does nothing in preparation or after the battle is decided.</summary>
        public void Step(float dt)
        {
            deaths.Clear();   // before the guard: a finished battle shows no deaths twice
            if (Phase != BattlePhase.Round || Outcome != BattleOutcome.Ongoing) return;
            RoundTime += dt;
            TickReinforcements(dt);

            SpawnDue();
            ApplyAuras();
            UpdateBands(dt);
            foreach (var u in attackers) { u.PrevX = u.X; u.PrevY = u.Y; }
            foreach (var u in defenders) { u.PrevX = u.X; u.PrevY = u.Y; }
            MoveDefenders(dt);
            MoveAttackers(dt);
            if (dt > 0f)
            {
                foreach (var u in attackers) { u.VX = (u.X - u.PrevX) / dt; u.VY = (u.Y - u.PrevY) / dt; }
                foreach (var u in defenders) { u.VX = (u.X - u.PrevX) / dt; u.VY = (u.Y - u.PrevY) / dt; }
            }

            visionTimer += dt;
            if (visionTimer >= VisionInterval) { RefreshVision(); visionTimer = 0f; }

            FireDefenders(dt);
            TickSupport(dt);
            LaunchDrones(dt);
            JamDrones();
            FlyDrones(dt);
            FireAttackers(dt);
            FlyProjectiles(dt);
            ApplyArrivedHits();
            traces.RemoveAll(t => t.ArrivesAt < RoundTime - TraceKeepS);
            Cleanup();
            if (grid.Version != routesVersion) Reroute();

            if (LineDamage >= LineHealth) Outcome = BattleOutcome.Lost;
            else if (waveQueued && Pending == 0 && attackers.Count == 0) Outcome = BattleOutcome.Won;
        }

        // ---- movement -------------------------------------------------------------------------------------------

        // Walk along the unit's path; true when it has reached the end. Slow ground makes a step longer.
        bool Walk(Unit u, float[] cost, float speed, float dt)
        {
            float left = speed * dt;
            while (left > 0f)
            {
                if (u.PathIndex >= u.Path.Count - 1) return true;
                int a = u.Path[u.PathIndex], b = u.Path[u.PathIndex + 1];
                float ax = grid.CenterX(a), ay = grid.CenterY(a), bx = grid.CenterX(b), by = grid.CenterY(b);
                float len = (float)Math.Sqrt((bx - ax) * (bx - ax) + (by - ay) * (by - ay));
                float ca = float.IsPositiveInfinity(cost[a]) ? 1f : cost[a], cb = float.IsPositiveInfinity(cost[b]) ? 1f : cost[b];
                float effective = len * (ca + cb) / 2f;
                float rest = effective * (1f - u.SegmentDone);
                if (left >= rest)
                {
                    left -= rest;
                    u.PathIndex++;
                    u.SegmentDone = 0f;
                    u.X = bx; u.Y = by;
                }
                else
                {
                    u.SegmentDone += left / effective;
                    left = 0f;
                    u.X = ax + (bx - ax) * u.SegmentDone;
                    u.Y = ay + (by - ay) * u.SegmentDone;
                }
            }
            return u.PathIndex >= u.Path.Count - 1;
        }

        // ---- support calls (#84) ---------------------------------------------------------------------------------
        // A support call (behaviour support_call, e.g. the howitzer) is a units.csv row the player does not place. The
        // player aims it at a point during a wave; after call_delay_s its rounds land one every 1/attack_speed seconds
        // in a zone of spread_m around the point (rings: spread_ring_shares) and burst with blast_radius_m, like a mortar
        // shell (indirect cover counts). Then it waits cooldown_s. Ready from the first wave. The shells are fired by a
        // battery behind our line that is not on the field.

        sealed class SupportState { public float CooldownLeft; public Defender Battery; }
        readonly Dictionary<string, SupportState> support = new Dictionary<string, SupportState>(StringComparer.OrdinalIgnoreCase);

        /// <summary>Seconds until this support call can be made again (0 = ready).</summary>
        public float SupportCooldownLeft(string unitId) => support.TryGetValue(unitId, out var s) ? s.CooldownLeft : 0f;

        public bool TryCallSupport(string unitId, float x, float y, out string why)
        {
            if (!units.TryGet(unitId, out var def) || !def.IsDefence || !def.IsSupportCall) { why = "Not a support call"; return false; }
            if (Phase != BattlePhase.Round || Outcome != BattleOutcome.Ongoing) { why = "Calls only during a wave"; return false; }
            if (x < 0f || y < 0f || x > grid.Width || y > grid.Height) { why = "Outside the field"; return false; }
            if (!support.TryGetValue(unitId, out var s))
            {
                s = new SupportState { Battery = new Defender { Id = nextId++, Def = def, Hp = 1f, State = DefenderState.Standing } };
                support[unitId] = s;
            }
            if (s.CooldownLeft > 0f) { why = "Not ready: " + Math.Ceiling(s.CooldownLeft) + " s"; return false; }
            var battery = s.Battery;
            battery.X = x;
            battery.Y = grid.Height;   // behind our line: cover is judged from there
            int rounds = Math.Max(1, def.Rounds);
            float gap = def.AttackSpeed > 0f ? 1f / def.AttackSpeed : 0f;
            for (int k = 0; k < rounds; k++)
            {
                float zx = 0f, zy = 0f;
                if (def.SpreadM > 0f) Ballistics.SampleZone(rng, def.SpreadM, rules.SpreadRingShares, out zx, out zy);
                AddShell(battery, def, x, grid.Height, x + zx, y + zy, Math.Max(0f, def.CallDelayS) + k * gap, def.Damage, false);
            }
            s.CooldownLeft = Math.Max(0f, def.CooldownS);
            battery.ShotsFired += rounds;
            battery.LastShotAt = RoundTime;
            StatsFor(def).ShotsFired += rounds;
            why = "";
            return true;
        }

        void TickSupport(float dt)
        {
            foreach (var s in support.Values) if (s.CooldownLeft > 0f) s.CooldownLeft = Math.Max(0f, s.CooldownLeft - dt);
        }

        // ---- electronic warfare (#84) ---------------------------------------------------------------------------
        // Every standing EW station (behaviour ew_jammer) jams radio links within its ew_radius_m. A radio drone of
        // either side (link radio; our own too) that enters the zone loses its link with chance ew_link_loss_chance and
        // falls. One roll per drone and station, so two overlapping stations give two rolls. Fibre-optic drones and
        // drones with no link are not affected.

        readonly List<JamEvent> jams = new List<JamEvent>();
        /// <summary>Drones that fell in an EW zone in this battle, oldest first.</summary>
        public IReadOnlyList<JamEvent> Jams => jams;

        void JamDrones()
        {
            foreach (var st in defenders)
            {
                if (!st.Alive || st.State != DefenderState.Standing || !st.Def.IsJammer) continue;
                float r2 = st.Def.EwRadiusM * st.Def.EwRadiusM;
                foreach (var dr in drones)
                {
                    if (!dr.Alive || !dr.Def.RadioLink || !EntersZone(dr, st, r2)) continue;
                    if (rng.NextDouble() >= rules.EwLinkLossChance) continue;
                    StatsFor(dr.Def).DronesLost++;
                    EndDroneFlight(dr);
                    jams.Add(new JamEvent { Time = RoundTime, DroneId = dr.Id, StationId = st.Id, X = dr.X, Y = dr.Y });
                }
                foreach (var a in attackers)
                {
                    if (!a.Alive || !a.InAir || !a.Def.RadioLink || !EntersZone(a, st, r2)) continue;
                    if (rng.NextDouble() >= rules.EwLinkLossChance) continue;
                    a.Hp = 0f;
                    a.Alive = false;   // falls: counts as killed (Cleanup)
                    AddDeath(a, DeathCause.Other, 0f, 0f, DeathRegion.Body, 0f, 0f, 0f, "");
                    jams.Add(new JamEvent { Time = RoundTime, DroneId = a.Id, StationId = st.Id, Enemy = true, X = a.X, Y = a.Y });
                }
            }
        }

        // True the first time the unit is inside this station's zone.
        static bool EntersZone(Unit u, Defender station, float r2)
        {
            float dx = u.X - station.X, dy = u.Y - station.Y;
            if (dx * dx + dy * dy > r2) return false;
            if (u.EwRolled == null) u.EwRolled = new List<int>(2);
            else if (u.EwRolled.Contains(station.Id)) return false;
            u.EwRolled.Add(station.Id);
            return true;
        }

        void MoveDefenders(float dt)
        {
            float[] cost = grid.Cost(UnitClass.Infantry);
            foreach (var d in defenders)
                if (d.State == DefenderState.Running && Walk(d, cost, RunSpeedMps, dt)) Arrive(d);
        }

        void Arrive(Defender d)
        {
            d.X = d.TargetX;
            d.Y = d.TargetY;
            d.State = DefenderState.Standing;
            d.Path = null;
            EnterHouse(d);
        }

        void EnterHouse(Defender d)
        {
            if (d.House < 0 || vision == null) return;
            var h = vision.Houses[d.House];
            d.X = d.TargetX = h.X;
            d.Y = d.TargetY = h.Y;
        }

        void MoveAttackers(float dt)
        {
            // By index: troops getting out of a carrier are added to the list while it is walked.
            for (int n = 0; n < attackers.Count; n++)
            {
                var a = attackers[n];
                if (!a.Alive) continue;
                if (a.Airborne) { FlyAircraft(a, dt); continue; }

                if (a.Passengers > 0 && !a.Dismounting && a.Def.DismountAtHp > 0f && a.Hp <= a.Def.DismountAtHp * a.Def.Hp)
                {
                    a.Dismounting = true;
                    a.DismountTimer = 0f;   // the first one jumps out at once
                }
                if (a.Dismounting)
                {
                    a.DismountTimer -= dt;
                    while (a.DismountTimer <= 0f && a.Passengers > 0)
                    {
                        Dismount(a);
                        a.DismountTimer += Math.Max(0.05f, a.Def.DismountIntervalS);
                    }
                    if (a.Passengers == 0) a.Dismounting = false;   // empty: drives on
                    continue;
                }

                if (a.Stuck || a.Def.SpeedMps <= 0f || a.Holding) continue;
                float speed = a.Def.SpeedMps * rules.AttackerMoveMult * a.AuraSpeedMult * a.StyleSpeedMult * (a.Formation == Formation.Line ? rules.LineSpeedMult : 1f);
                if (a.CoverDash) { DashToCover(a, speed, dt); continue; }
                bool steer = a.Def.MaxTurnDegPerS > 0f && rules.SteerLeashM > 0f;
                float bodyX = a.X, bodyY = a.Y;
                float lastX = a.HasRoutePoint ? a.RouteX : bodyX, lastY = a.HasRoutePoint ? a.RouteY : bodyY;
                if (steer && a.HasRoutePoint) { a.X = a.RouteX; a.Y = a.RouteY; }
                bool crossed = Walk(a, a.MoveCost, speed, dt);
                if (!crossed) PlaceBesideRoute(a, dt);
                if (!crossed && steer)
                {
                    a.RouteX = a.X; a.RouteY = a.Y; a.HasRoutePoint = true;
                    float mx = a.X - lastX, my = a.Y - lastY;
                    a.X = bodyX; a.Y = bodyY;
                    Steer(a, (float)Math.Sqrt(mx * mx + my * my), dt);
                }
                if (!crossed && a.Band != null && a.Band.Bounding)
                {
                    // Bounding: count the run; at its end it stops and covers the other half.
                    float mx = a.X - bodyX, my = a.Y - bodyY;
                    a.BoundLeft -= (float)Math.Sqrt(mx * mx + my * my);
                    if (a.BoundLeft <= 0f) a.Holding = true;
                }
                if (crossed)
                {
                    float dmg = a.Def.LineDamage;
                    if (a.Passengers > 0 && units.TryGet(a.Def.CarriesUnit, out var p)) dmg += a.Passengers * p.LineDamage;
                    LineDamage += dmg;
                    var st = StatsFor(a.Def);
                    st.Crossed++;
                    st.LineDamage += dmg;
                    a.Crossed = true;
                    a.Alive = false;   // it has crossed the line and is gone
                }
            }
        }

        // ---- commander aura (#103) ------------------------------------------------------------------------------
        // A living attacker with an aura (units.csv aura_radius_m, aura_accuracy_pct, aura_speed_pct: the commander) gives
        // every other ground attacker within the radius its bonuses. Two commanders do not stack: a unit takes the best
        // bonus of the commanders around it. Aircraft in the air neither give nor get it; troops inside a carrier get
        // it when they are out. Worked out once a step, before anyone moves or shoots.

        void ApplyAuras()
        {
            bool any = false;
            foreach (var c in attackers)
                if (c.Alive && c.Def.HasAura && !c.InAir) { any = true; break; }
            foreach (var a in attackers) { a.AuraSpeedMult = 1f; a.AuraAccuracyMult = 1f; }
            if (!any) return;
            foreach (var c in attackers)
            {
                if (!c.Alive || !c.Def.HasAura || c.InAir) continue;
                float r2 = c.Def.AuraRadiusM * c.Def.AuraRadiusM;
                float sp = 1f + c.Def.AuraSpeedPct / 100f, acc = 1f + c.Def.AuraAccuracyPct / 100f;
                foreach (var a in attackers)
                {
                    if (a == c || !a.Alive || a.InAir) continue;
                    float dx = a.X - c.X, dy = a.Y - c.Y;
                    if (dx * dx + dy * dy > r2) continue;
                    if (sp > a.AuraSpeedMult) a.AuraSpeedMult = sp;
                    if (acc > a.AuraAccuracyMult) a.AuraAccuracyMult = acc;
                }
            }
        }

        // ---- enemy aircraft -------------------------------------------------------------------------------------
        // They fly straight over everything at their speed, from the top edge.
        //   spotter (recon UAV): flies to its spot (40% down the field), stays aviation_loiter_s, then flies out.
        //   strike_spotted_position (FPV): dives at the nearest defender its side sees (shared vision, its own camera
        //     included); with nothing seen it flies on down the field and is gone at the rear edge. Single use.
        //   fly_to_rear (one-way drone): straight to the rear edge, its line damage counts there.
        //   air_assault (helicopter): flies to its drop point (dismount_at_hp = share of the way down), drops its
        //     troops one every dismount_interval_s, then flies back out.

        void FlyAircraft(Attacker a, float dt)
        {
            float speed = Math.Max(0f, a.Def.SpeedMps);
            switch (a.Def.Behaviour)
            {
                case "strike_spotted_position":
                {
                    if (a.AirTarget == null || !a.AirTarget.Alive || a.AirTarget.SeenChance <= 0f) a.AirTarget = NearestSeenDefender(a);
                    if (a.AirTarget == null) { if (FlyTo(a, a.X, grid.Height, speed, dt)) Leave(a); return; }
                    if (!FlyTo(a, a.AirTarget.X, a.AirTarget.Y, speed, dt)) return;
                    GuidedImpact(a.Def, a.AirTarget.X, a.AirTarget.Y, out float ix, out float iy);
                    ExplodeOnDefenders(a, ix, iy, a.Def.Damage, a.Def.BlastRadiusM);
                    Leave(a);   // used up
                    return;
                }
                case "fly_to_rear":
                    if (FlyTo(a, a.X, grid.Height, speed, dt)) CrossLine(a);
                    return;
                case "air_assault":
                {
                    if (a.AirPhase == 0)
                    {
                        float dropY = grid.Height * (a.Def.DismountAtHp > 0f ? a.Def.DismountAtHp : 0.5f);
                        if (FlyTo(a, a.X, dropY, speed, dt)) { a.AirPhase = 1; a.DismountTimer = 0f; a.Dismounting = true; }
                        return;
                    }
                    if (a.AirPhase == 1)
                    {
                        a.DismountTimer -= dt;
                        while (a.DismountTimer <= 0f && a.Passengers > 0)
                        {
                            Dismount(a);
                            a.DismountTimer += Math.Max(0.05f, a.Def.DismountIntervalS);
                        }
                        if (a.Passengers == 0) { a.AirPhase = 2; a.Dismounting = false; }
                        return;
                    }
                    if (FlyTo(a, a.X, 0f, speed, dt)) Leave(a);
                    return;
                }
                default:   // spotter and anything else: fly to a spot, loiter, fly out
                {
                    if (a.AirPhase == 0) { if (FlyTo(a, a.X, grid.Height * 0.4f, speed, dt)) a.AirPhase = 1; return; }
                    if (a.AirPhase == 1) { a.AirTimer += dt; if (a.AirTimer >= rules.AviationLoiterS) a.AirPhase = 2; return; }
                    if (FlyTo(a, a.X, 0f, speed, dt)) Leave(a);
                    return;
                }
            }
        }

        // Moves towards (x, y); true on arrival.
        static bool FlyTo(Attacker a, float x, float y, float speed, float dt)
        {
            float dx = x - a.X, dy = y - a.Y, dist = (float)Math.Sqrt(dx * dx + dy * dy), step = speed * dt;
            if (dist <= step || dist < 1e-3f) { a.X = x; a.Y = y; return true; }
            a.X += dx / dist * step;
            a.Y += dy / dist * step;
            return false;
        }

        Defender NearestSeenDefender(Attacker a)
        {
            Defender best = null;
            float bestD = float.MaxValue;
            float sight = SightOf(a.Def);
            foreach (var d in defenders)
            {
                if (!d.Alive || d.Def.Type == "aviation") continue;
                float dx = d.X - a.X, dy = d.Y - a.Y, dist = dx * dx + dy * dy;
                if (d.SeenChance <= 0f && Seen(a.X, a.Y, sight, d.X, d.Y) <= 0f) continue;
                if (dist < bestD) { bestD = dist; best = d; }
            }
            return best;
        }

        // An aircraft leaves the field without crossing the line and without being destroyed.
        void Leave(Attacker a)
        {
            a.Crossed = true;   // not counted as killed
            a.Alive = false;
        }

        void CrossLine(Attacker a)
        {
            float dmg = a.Def.LineDamage;
            if (a.Passengers > 0 && units.TryGet(a.Def.CarriesUnit, out var p)) dmg += a.Passengers * p.LineDamage;
            LineDamage += dmg;
            var st = StatsFor(a.Def);
            st.Crossed++;
            st.LineDamage += dmg;
            a.Crossed = true;
            a.Alive = false;
        }

        // An enemy warhead (FPV) bursting among our defenders. From above: cover does not help.
        void ExplodeOnDefenders(Attacker shooter, float cx, float cy, float baseDamage, float radius)
        {
            foreach (var d in defenders)
            {
                if (!d.Alive || d.Def.Type == "aviation") continue;
                float dx = d.X - cx, dy = d.Y - cy;
                float dist = Math.Max(0f, (float)Math.Sqrt(dx * dx + dy * dy) - HitRadiusOf(d.Def));
                float scale = BlastFalloff(dist, radius);
                if (scale <= 0f) continue;
                Hit(shooter, d, baseDamage * ArmourFactor(shooter.Def.DamageType, d.Def.Armour) * scale);
            }
        }

        void Dismount(Attacker carrier)
        {
            carrier.Passengers--;
            if (!units.TryGet(carrier.Def.CarriesUnit, out var def)) return;
            var t = new Attacker
            {
                Id = nextId++, Def = def, Hp = def.Hp, Class = ClassOfUnit(def), Wave = carrier.Wave,
                X = carrier.X, Y = carrier.Y, Squad = carrier.Squad,
            };
            attackers.Add(t);
            StatsFor(def).Spawned++;
            JoinBand(t);
            PathFromHere(t);
        }

        static UnitClass ClassOfUnit(UnitDef d) => d.Type == "vehicle" ? UnitClass.Vehicle : UnitClass.Infantry;

        void SpawnDue()
        {
            while (nextSpawn < spawns.Count && spawns[nextSpawn].Time <= RoundTime)
            {
                var sp = spawns[nextSpawn++];
                var def = units.Get(sp.UnitId);
                if (def.Type == "aviation")
                {
                    float x = grid.SpawnXs != null && grid.SpawnXs.Length > 0
                        ? grid.SpawnXs[rng.Next(grid.SpawnXs.Length)] : (float)rng.NextDouble() * grid.Width;
                    attackers.Add(new Attacker
                    {
                        Id = nextId++, Def = def, Hp = def.Hp, Class = UnitClass.Infantry, Wave = sp.Wave, X = x, Y = 0.5f,
                        Passengers = def.CarriesCount > 0 && units.TryGet(def.CarriesUnit, out _) ? def.CarriesCount : 0,
                    });
                    StatsFor(def).Spawned++;
                    continue;
                }
                var route = RouteFor(def, sp.Wave);
                if (route.Starts.Length == 0) continue;   // no way across this field for this unit
                var squad = sp.Squad != null ? SquadFor(sp.Wave, sp.Squad, route) : null;
                bool onLane = squad != null && Passable(squad.Lane, route.MoveCost);
                int start = onLane ? squad.Start : route.Starts[rng.Next(route.Starts.Length)];
                var a = new Attacker
                {
                    Id = nextId++, Def = def, Hp = def.Hp, Class = ClassOfUnit(def), Wave = sp.Wave,
                    Mode = onLane ? squad.Mode : route.Mode, MoveCost = route.MoveCost, Squad = squad,
                    Passengers = def.CarriesCount > 0 && units.TryGet(def.CarriesUnit, out _) ? def.CarriesCount : 0,
                };
                a.Path = onLane ? new List<int>(squad.Lane) : route.Flow.Trace(start);
                a.X = grid.CenterX(start);
                a.Y = grid.CenterY(start);
                JoinBand(a);
                SetFormation(a);
                attackers.Add(a);
                StatsFor(def).Spawned++;
            }
        }

        // A new path from where the unit stands (after dismounting, or when a wreck changed the ground).
        void PathFromHere(Attacker a)
        {
            a.OffRoute = false;
            var route = RouteFor(a.Def, a.Wave);
            a.MoveCost = route.MoveCost;
            a.Mode = route.Mode;
            int cell = grid.CellAt(a.X, a.Y);
            // A squad member keeps to its squad's lane while that route is good for it (#153).
            var sq = a.Squad;
            if (sq != null && sq.Flow != null && sq.Flow.Reachable(cell))
            {
                var path = sq.Flow.Trace(cell);
                if (Passable(path, route.MoveCost))
                {
                    a.Mode = sq.Mode;
                    a.Stuck = false;
                    a.Path = path;
                    a.PathIndex = 0;
                    a.SegmentDone = 0f;
                    SetFormation(a);
                    a.CurrentOffset = 0f;
                    a.HasRoutePoint = false;
                    return;
                }
            }
            FlowField flow = route.Flow;
            if (!flow.Reachable(cell)) { flow = route.Fallback; a.Mode = RouteMode.Safest; }
            if (!flow.Reachable(cell)) cell = NearestReachable(flow, cell);
            a.Stuck = cell < 0;
            a.Path = a.Stuck ? null : flow.Trace(cell);
            a.PathIndex = 0;
            a.SegmentDone = 0f;
            SetFormation(a);
            a.CurrentOffset = 0f;   // the new route starts where it stands
            a.HasRoutePoint = false;
        }

        int NearestReachable(FlowField flow, int cell)
        {
            int c0 = cell % grid.Cols, r0 = cell / grid.Cols;
            for (int ring = 1; ring <= 4; ring++)
                for (int r = r0 - ring; r <= r0 + ring; r++)
                    for (int c = c0 - ring; c <= c0 + ring; c++)
                    {
                        if (r < 0 || c < 0 || r >= grid.Rows || c >= grid.Cols) continue;
                        if (Math.Abs(r - r0) != ring && Math.Abs(c - c0) != ring) continue;
                        int i = r * grid.Cols + c;
                        if (flow.Reachable(i)) return i;
                    }
            return -1;
        }

        void Reroute()
        {
            routes.Clear();
            // The ground changed: squads plan their lane again with the next member that enters (#153).
            foreach (var sq in squadOrder) { sq.Flow = null; sq.Lane = null; sq.Start = -1; }
            routesVersion = grid.Version;
            foreach (var a in attackers)
                if (a.Alive && !a.Dismounting) PathFromHere(a);
        }

        // ---- routes and threat memory ---------------------------------------------------------------------------

        void Record(Defender d)
        {
            for (int i = sightings.Count - 1; i >= 0; i--)
            {
                var s = sightings[i];
                if (s.Wave != WaveNumber) break;   // records are in wave order
                if (s.DefenderId != d.Id) continue;
                s.X = d.X; s.Y = d.Y;
                sightings[i] = s;
                return;
            }
            sightings.Add(new Sighting { DefenderId = d.Id, Def = d.Def, X = d.X, Y = d.Y, Wave = WaveNumber });
        }

        // What attackers of a wave with this lag remember: the latest sighting of each defender up to wave
        // (wave - lag), fading with every wave it was not seen again.
        List<Threat> Known(int wave, int lag)
        {
            var list = new List<Threat>();
            int asOf = wave - Math.Max(1, lag);
            if (asOf < 1) return list;
            var latest = new Dictionary<int, Sighting>();
            foreach (var s in sightings)
                if (s.Wave <= asOf) latest[s.DefenderId] = s;
            foreach (var s in latest.Values)
            {
                float w = (float)Math.Pow(1f - rules.MemoryDecayPerWave, asOf - s.Wave);
                if (w >= rules.MemoryForgetBelow) list.Add(new Threat { Def = s.Def, X = s.X, Y = s.Y, Weight = w });
            }
            return list;
        }

        float ArmourFactor(string damageType, string armourLevel) => armour != null ? armour.Factor(damageType, armourLevel) : 1f;

        // ---- squad styles (#153, Yaroslav 2026-12-06) -------------------------------------------------------------
        // units.csv squad_style says how the members of one wave that share a squad (waves.csv group; without a group:
        // the same unit type) move together. Empty = as before. Numbers in battle_rules.csv.

        void JoinBand(Attacker a)
        {
            var style = rules.SquadStyles ? a.Def.SquadStyle : SquadStyle.None;
            if (style == SquadStyle.None) return;
            string key = a.Wave + "|" + (a.Squad != null ? "s:" + a.Squad.Name : "u:" + a.Def.Id) + "|" + style;
            if (!bands.TryGetValue(key, out var b))
            {
                b = new Band { Key = key, Wave = a.Wave, Style = style };
                bands[key] = b;
                bandOrder.Add(b);
            }
            a.Band = b;
            a.BandIndex = b.Members.Count;
            b.Members.Add(a);
            if (b.Bounding) SetRun(a, a.BoundHalf == b.MovingHalf);
        }

        // Once a step, before anyone moves: who holds and how fast each member goes.
        void UpdateBands(float dt)
        {
            for (int i = bandOrder.Count - 1; i >= 0; i--)
            {
                var b = bandOrder[i];
                bool alive = false;
                foreach (var m in b.Members) if (m.Alive) { alive = true; break; }
                if (!alive && b.Wave < WaveNumber) { bands.Remove(b.Key); bandOrder.RemoveAt(i); continue; }
                if (!alive) continue;
                if (b.Style == SquadStyle.Column) UpdateColumn(b);
                else if (b.Style == SquadStyle.Herd) UpdateHerd(b, dt);
                else if (b.Style == SquadStyle.Bounding) UpdateBounding(b);
            }
        }

        // Column: a little faster, and a member waits while one ahead of it (spawned earlier) is closer than the spacing.
        // The first one never waits, so the column cannot lock up.
        void UpdateColumn(Band b)
        {
            float s2 = rules.ColumnSpacingM * rules.ColumnSpacingM;
            for (int i = 0; i < b.Members.Count; i++)
            {
                var m = b.Members[i];
                if (!m.Alive) continue;
                m.StyleSpeedMult = rules.ColumnSpeedMult;
                bool wait = false;
                for (int j = 0; j < i && !wait; j++)
                {
                    var o = b.Members[j];
                    if (!o.Alive || o.Stuck) continue;
                    float dx = o.X - m.X, dy = o.Y - m.Y;
                    if (dx * dx + dy * dy < s2) wait = true;
                }
                m.Holding = wait;
            }
        }

        // Herd: the clump is herd_radius_per_unit_m either side of the route per living member.
        float HerdRadius(Band b)
        {
            int n = 0;
            if (b != null) foreach (var m in b.Members) if (m.Alive) n++;
            return rules.HerdRadiusPerUnitM * Math.Max(1, n);
        }

        float HerdOffset(float radius) => (float)(styleRng.NextDouble() * 2.0 - 1.0) * radius;

        // Herd: every member now and then picks a new place in the clump (they jostle; PlaceBesideRoute walks it there
        // as far as the ground lets it), and one far ahead of the herd's middle slows down, one far behind hurries, so
        // they stay a clump instead of a file. Progress is the path left to walk.
        void UpdateHerd(Band b, float dt)
        {
            int n = 0;
            float sum = 0f;
            foreach (var m in b.Members)
                if (m.Alive && m.Path != null) { n++; sum += m.Path.Count - m.PathIndex; }
            if (n == 0) return;
            float mean = sum / n, radius = rules.HerdRadiusPerUnitM * n, cells = radius / NavGrid.CellSize;
            foreach (var m in b.Members)
            {
                if (!m.Alive || m.Path == null) continue;
                m.JostleTimer -= dt;
                if (m.JostleTimer <= 0f)
                {
                    m.Offset = HerdOffset(radius);
                    m.JostleTimer = Math.Max(0.05f, rules.HerdJostleS) * (0.5f + (float)styleRng.NextDouble());
                }
                float left = m.Path.Count - m.PathIndex;
                m.StyleSpeedMult = left < mean - cells ? 1f - rules.HerdGatherMult
                    : left > mean + cells ? 1f + rules.HerdGatherMult : 1f;
            }
        }

        // Bounding (regulars, Claude's proposal on #153): while the squad is in contact (a member fired or was hit within
        // bound_contact_s) it splits into two halves by spawn order. One half runs bound_distance_m while the other
        // stands and fires; when every runner has run its distance (or is down in cover), the halves swap. Out of
        // contact the squad moves as before. A runner that is hit drops into cover (TryCoverDash).
        void UpdateBounding(Band b)
        {
            if (RoundTime >= b.ContactUntil)
            {
                if (!b.Bounding) return;
                b.Bounding = false;
                foreach (var m in b.Members)
                {
                    if (!m.Alive) continue;
                    m.Holding = false;
                    m.CoverDash = false;
                    if (m.OffRoute) PathFromHere(m);
                }
                return;
            }
            if (!b.Bounding)
            {
                b.Bounding = true;
                b.MovingHalf = 0;
                foreach (var m in b.Members) if (m.Alive) SetRun(m, m.BoundHalf == 0);
            }
            bool running = false, other = false;
            foreach (var m in b.Members)
            {
                if (!m.Alive || m.Stuck) continue;
                if (m.BoundHalf == b.MovingHalf) { if (!m.Holding) running = true; }
                else other = true;
            }
            if (running) return;
            if (other) b.MovingHalf ^= 1;   // with the other half gone, the same half runs again
            foreach (var m in b.Members) if (m.Alive) SetRun(m, m.BoundHalf == b.MovingHalf);
        }

        void SetRun(Attacker m, bool run)
        {
            m.CoverDash = false;
            m.Holding = !run;
            if (!run) return;
            m.BoundLeft = rules.BoundDistanceM;
            if (m.OffRoute) PathFromHere(m);   // back from cover onto a route
        }

        // A bounding runner that is hit: if it already stands in cover from every side (tree belt, grove, trench, dugout)
        // it gets down there; otherwise it dashes to the nearest such cover within bound_cover_m, if the way there is
        // walkable, and waits there for its next run.
        void TryCoverDash(Attacker a)
        {
            if (vision == null || rules.BoundCoverM <= 0f || a.MoveCost == null) return;
            if (vision.InsideCoverAt(a.X, a.Y)) { a.Holding = true; a.BoundLeft = 0f; return; }
            int reach = (int)Math.Ceiling(rules.BoundCoverM / NavGrid.CellSize);
            int here = grid.CellAt(a.X, a.Y), c0 = here % grid.Cols, r0 = here / grid.Cols;
            float best = rules.BoundCoverM * rules.BoundCoverM, bx = 0f, by = 0f;
            bool found = false;
            for (int r = Math.Max(0, r0 - reach); r <= Math.Min(grid.Rows - 1, r0 + reach); r++)
                for (int c = Math.Max(0, c0 - reach); c <= Math.Min(grid.Cols - 1, c0 + reach); c++)
                {
                    int cell = r * grid.Cols + c;
                    float x = grid.CenterX(cell), y = grid.CenterY(cell);
                    float dx = x - a.X, dy = y - a.Y, d2 = dx * dx + dy * dy;
                    if (d2 > best || float.IsPositiveInfinity(a.MoveCost[cell]) || !vision.InsideCoverAt(x, y)) continue;
                    if (!WalkableLine(a, x, y)) continue;
                    best = d2; bx = x; by = y; found = true;
                }
            if (!found) return;
            a.CoverDash = true;
            a.CoverX = bx;
            a.CoverY = by;
        }

        bool WalkableLine(Attacker a, float x, float y)
        {
            float dx = x - a.X, dy = y - a.Y, d = (float)Math.Sqrt(dx * dx + dy * dy);
            for (float s = 1f; s < d; s += 1f)
                if (float.IsPositiveInfinity(a.MoveCost[grid.CellAt(a.X + dx / d * s, a.Y + dy / d * s)])) return false;
            return true;
        }

        // Straight at the cover; there it holds, off its route, until its half runs again.
        void DashToCover(Attacker a, float speed, float dt)
        {
            float dx = a.CoverX - a.X, dy = a.CoverY - a.Y, d = (float)Math.Sqrt(dx * dx + dy * dy), step = speed * dt;
            if (d > 1e-3f) a.Heading = (float)Math.Atan2(dy, dx);
            if (d <= step)
            {
                a.X = a.CoverX; a.Y = a.CoverY;
                a.CoverDash = false;
                a.Holding = true;
                a.BoundLeft = 0f;
                a.OffRoute = true;
                a.HasRoutePoint = false;
                return;
            }
            a.X += dx / d * step;
            a.Y += dy / d * step;
        }

        // ---- squads (#153) ---------------------------------------------------------------------------------------

        // The squad's route, planned by its first member: the member's own route mode and one entry point.
        Squad SquadFor(int wave, string name, Route route)
        {
            string key = wave + "|" + name;
            if (!squads.TryGetValue(key, out var sq))
            {
                sq = new Squad { Wave = wave, Name = name };
                squads[key] = sq;
                squadOrder.Add(sq);
            }
            if (sq.Flow != null) return sq;
            sq.Mode = route.Mode;
            sq.Flow = route.Flow;
            var spread = SpreadCost(sq, route);
            int[] starts = route.Starts;
            if (spread != null)
            {
                var flow = new FlowField(grid, spread);
                var best = BestStarts(flow, route.MoveCost);
                if (best.Length > 0) { sq.Flow = flow; starts = best; }
            }
            sq.Start = starts[rng.Next(starts.Length)];
            sq.Lane = sq.Flow.Trace(sq.Start);
            return sq;
        }

        // Two squads of one wave prefer different routes (#153): the route cost of the cells within group_route_spread_m
        // of an earlier squad's lane is multiplied by (1 + group_route_spread_cost). Still finite, so on a field with one
        // way they share it. Null when there is no earlier lane in this wave or the rule is off.
        float[] SpreadCost(Squad sq, Route route)
        {
            if (rules.GroupRouteSpreadCost <= 0f || route.FlowCost == null) return null;
            int reach = Math.Max(0, (int)Math.Ceiling(rules.GroupRouteSpreadM / NavGrid.CellSize));
            float r2 = rules.GroupRouteSpreadM * rules.GroupRouteSpreadM;
            bool[] near = null;
            foreach (var other in squadOrder)
            {
                if (other == sq || other.Wave != sq.Wave || other.Lane == null) continue;
                if (near == null) near = new bool[grid.Count];
                foreach (int cell in other.Lane)
                {
                    int c0 = cell % grid.Cols, r0 = cell / grid.Cols;
                    for (int r = Math.Max(0, r0 - reach); r <= Math.Min(grid.Rows - 1, r0 + reach); r++)
                        for (int c = Math.Max(0, c0 - reach); c <= Math.Min(grid.Cols - 1, c0 + reach); c++)
                        {
                            float dx = (c - c0) * NavGrid.CellSize, dy = (r - r0) * NavGrid.CellSize;
                            if (dx * dx + dy * dy <= r2) near[r * grid.Cols + c] = true;
                        }
                }
            }
            if (near == null) return null;
            var cost = (float[])route.FlowCost.Clone();
            for (int i = 0; i < cost.Length; i++)
                if (near[i] && !float.IsPositiveInfinity(cost[i])) cost[i] *= 1f + rules.GroupRouteSpreadCost;
            return cost;
        }

        // Every cell of the path can be crossed with these costs (a vehicle cannot follow infantry through a belt).
        static bool Passable(List<int> path, float[] move)
        {
            if (path == null || path.Count == 0) return false;
            foreach (int c in path) if (float.IsPositiveInfinity(move[c])) return false;
            return true;
        }

        Route RouteFor(UnitDef def, int wave)
        {
            int lag = Math.Max(1, def.AdaptationLagWaves);
            int asOf = Math.Max(0, wave - lag);
            // units.csv route_mode direct (#161): cannon fodder knows nothing, so one route for every wave.
            bool direct = def.RouteStyle == RouteStyle.Direct;
            string key = direct ? def.Id + "|direct" : def.Id + "|" + asOf;
            if (routes.TryGetValue(key, out var have)) return have;

            var cls = ClassOfUnit(def);
            float[] move = grid.CostFor(cls, def.TreeMoveCost);
            var route = new Route { MoveCost = move };
            // #90: routes keep off the field sides and obstacle contours (walking speed still uses 'move').
            float[] avoid = rules.EdgeAvoidM > 0f && rules.EdgeAvoidCost > 0f
                ? grid.AvoidPenalty(move, rules.EdgeAvoidM, rules.EdgeAvoidCost) : null;
            var pathCost = move;
            if (avoid != null)
            {
                pathCost = new float[move.Length];
                for (int i = 0; i < move.Length; i++) pathCost[i] = move[i] + avoid[i];
            }
            var baseFlow = new FlowField(grid, pathCost);

            // Known defenders that can hurt this unit, and how hard (per second, before cover and sight).
            var threats = direct ? new List<Threat>() : Known(wave, lag);
            var hurt = new List<Threat>();
            var rate = new List<float>();
            foreach (var t in threats)
            {
                if (t.Def.Damage <= 0f || t.Def.AttackSpeed <= 0f || t.Def.LaunchesDrones || !CanTarget(t.Def, def)) continue;
                float f = ArmourFactor(t.Def.DamageType, def.Armour);
                if (f <= 0f) continue;
                hurt.Add(t);
                rate.Add(t.Def.Damage * t.Def.AttackSpeed * t.Def.Accuracy * f * t.Weight);
            }

            if (hurt.Count == 0)
            {
                route.Mode = RouteMode.Fastest;
                route.Flow = route.Fallback = baseFlow;
                route.FlowCost = pathCost;
                route.Starts = AllStarts(baseFlow, move);
                routes[key] = route;
                return route;
            }

            // Expected damage per second in every cell. A defender hurts only where it can hit: inside its range
            // and where it sees (sight radius, obstacles, belts). Indirect fire hits wherever any known defender sees.
            int n = grid.Count;
            var danger = new float[n];
            var seenByAny = new float[n];
            var see = new float[hurt.Count][];
            foreach (var t in threats) SeeFrom(t, seenByAny, null);
            for (int k = 0; k < hurt.Count; k++) { see[k] = new float[n]; SeeFrom(hurt[k], null, see[k]); }
            for (int i = 0; i < n; i++)
            {
                float x = grid.CenterX(i), y = grid.CenterY(i);
                for (int k = 0; k < hurt.Count; k++)
                {
                    float range = RangeAt(hurt[k].Def, hurt[k].X, hurt[k].Y);
                    float dx = x - hurt[k].X, dy = y - hurt[k].Y;
                    if (dx * dx + dy * dy > range * range) continue;
                    float seen = hurt[k].Def.Behaviour == "indirect_fire" ? seenByAny[i] : see[k][i];
                    danger[i] += rate[k] * seen;
                }
            }
            float speed = Math.Max(0.1f, def.SpeedMps);

            // Safest: one point of expected damage weighs as much as DangerWeight metres; speed does not matter.
            var safeCost = new float[n];
            for (int i = 0; i < n; i++)
                safeCost[i] = float.IsPositiveInfinity(move[i]) ? float.PositiveInfinity
                    : 1f + rules.DangerWeight * danger[i] * move[i] / speed + (avoid != null ? avoid[i] : 0f);
            var safest = new FlowField(grid, safeCost);

            // Evade: travel time plus a little per metre, threat zones closed.
            var evadeCost = new float[n];
            for (int i = 0; i < n; i++)
                evadeCost[i] = float.IsPositiveInfinity(move[i]) || danger[i] > 0f ? float.PositiveInfinity
                    : move[i] / speed + rules.EvadeLengthWeight + (avoid != null ? avoid[i] / speed : 0f);
            var evade = new FlowField(grid, evadeCost);

            var evadeStarts = BestStarts(evade, move);
            if (evadeStarts.Length > 0)
            {
                route.Mode = RouteMode.Evade;
                route.Flow = evade;
                route.FlowCost = evadeCost;
                route.Starts = evadeStarts;
            }
            else
            {
                route.Mode = RouteMode.Safest;
                route.Flow = safest;
                route.FlowCost = safeCost;
                route.Starts = BestStarts(safest, move);
            }
            route.Fallback = safest;
            routes[key] = route;
            return route;
        }

        // How well a known defender sees each cell: max into 'max', or written into 'into'.
        void SeeFrom(Threat t, float[] max, float[] into)
        {
            float sight = SightOf(t.Def);
            float radius = vision != null ? vision.SightRadius(t.X, t.Y, sight) : sight;
            int c0 = Math.Max(0, (int)((t.X - radius) / NavGrid.CellSize)), c1 = Math.Min(grid.Cols - 1, (int)((t.X + radius) / NavGrid.CellSize));
            int r0 = Math.Max(0, (int)((t.Y - radius) / NavGrid.CellSize)), r1 = Math.Min(grid.Rows - 1, (int)((t.Y + radius) / NavGrid.CellSize));
            for (int r = r0; r <= r1; r++)
                for (int c = c0; c <= c1; c++)
                {
                    int i = r * grid.Cols + c;
                    float v = Seen(t.X, t.Y, sight, grid.CenterX(i), grid.CenterY(i));
                    if (into != null) into[i] = v;
                    if (max != null && v > max[i]) max[i] = v;
                }
        }

        float RangeAt(UnitDef d, float x, float y)
        {
            float r = d.RangeM;
            if (vision != null) { var o = vision.ObstacleAt(x, y); if (o != null) r *= o.OnRangeMult; }
            return r;
        }

        // Entry cells: the field's entry points, or the whole top edge.
        List<int> EntryCandidates(FlowField flow, float[] move)
        {
            var list = new List<int>();
            if (grid.SpawnXs.Length > 0)
            {
                foreach (float x in grid.SpawnXs)
                {
                    int c = grid.CellAt(x, 0f);
                    if (!float.IsPositiveInfinity(move[c]) && flow.Reachable(c)) list.Add(c);
                }
            }
            else
            {
                for (int c = 0; c < grid.Cols; c++)
                    if (!float.IsPositiveInfinity(move[c]) && flow.Reachable(c)) list.Add(c);
            }
            return list;
        }

        int[] AllStarts(FlowField flow, float[] move) => EntryCandidates(flow, move).ToArray();

        // With threats known, attackers enter where the route is best, give or take RouteChoiceSlack.
        int[] BestStarts(FlowField flow, float[] move)
        {
            var all = EntryCandidates(flow, move);
            if (all.Count == 0) return all.ToArray();
            double best = double.PositiveInfinity;
            foreach (int c in all) if (flow.Dist[c] < best) best = flow.Dist[c];
            var good = new List<int>();
            foreach (int c in all) if (flow.Dist[c] <= best * (1.0 + rules.RouteChoiceSlack) + 1e-9) good.Add(c);
            return good.ToArray();
        }

        // ---- sight ----------------------------------------------------------------------------------------------

        static float SightOf(UnitDef d) => d.SightRangeM > 0f ? d.SightRangeM : 30f;

        float Seen(float ox, float oy, float sight, float tx, float ty)
        {
            if (vision != null) return vision.SeeChance(ox, oy, tx, ty, sight);
            float dx = tx - ox, dy = ty - oy;
            return dx * dx + dy * dy <= sight * sight ? 1f : 0f;
        }

        // Shared vision: a unit is seen as well as its best observer on the other side sees it.
        void RefreshVision()
        {
            foreach (var a in attackers)
            {
                a.SeenChance = 0f;
                if (!a.Alive) continue;
                foreach (var d in defenders)
                {
                    if (!d.Alive) continue;
                    float c = Seen(d.X, d.Y, SightOf(d.Def), a.X, a.Y);
                    if (c > a.SeenChance) a.SeenChance = c;
                }
                // Airborne drones contribute their own (short) onboard sensor range to shared vision.
                foreach (var dr in drones)
                {
                    if (!dr.Alive || dr.Def.DroneSightRangeM <= 0f) continue;
                    float c = Seen(dr.X, dr.Y, dr.Def.DroneSightRangeM, a.X, a.Y);
                    if (c > a.SeenChance) a.SeenChance = c;
                }
            }
            foreach (var d in defenders)
            {
                d.SeenChance = 0f;
                if (!d.Alive) continue;
                foreach (var a in attackers)
                {
                    if (!a.Alive) continue;
                    float c = Seen(a.X, a.Y, SightOf(a.Def), d.X, d.Y);
                    if (c > d.SeenChance) d.SeenChance = c;
                }
                if (d.SeenChance > 0f) Record(d);   // the attackers will remember it
            }
            // Our drones in the air, seen by the attackers the same way we see theirs.
            foreach (var dr in drones)
            {
                dr.SeenChance = 0f;
                if (!dr.Alive || dr.Body == null) continue;
                foreach (var a in attackers)
                {
                    if (!a.Alive) continue;
                    float c = Seen(a.X, a.Y, SightOf(a.Def), dr.X, dr.Y);
                    if (c > dr.SeenChance) dr.SeenChance = c;
                }
            }
        }

        // ---- firing ---------------------------------------------------------------------------------------------

        static bool HasWord(string list, string word)
        {
            if (string.IsNullOrEmpty(list) || string.IsNullOrEmpty(word)) return false;
            int from = 0;
            while (true)
            {
                int i = list.IndexOf(word, from, StringComparison.OrdinalIgnoreCase);
                if (i < 0) return false;
                bool startOk = i == 0 || list[i - 1] == ' ';
                bool endOk = i + word.Length == list.Length || list[i + word.Length] == ' ';
                if (startOk && endOk) return true;
                from = i + 1;
            }
        }

        /// <summary>Can a defender with this weapon class shoot at this attacker?</summary>
        public static bool CanTarget(UnitDef shooter, UnitDef target)
        {
            string w = shooter.WeaponClass;
            if (target.Type == "aviation") return HasWord(target.TargetableBy, w);
            if (w == "air_defence") return false;
            if (w == "anti_tank") return target.Type == "vehicle";
            return true;
        }

        /// <summary>Can this defender shoot at this attacker now? As CanTarget, and a landed helicopter can also be shot by
        /// the weapon classes in targetable_landed_by (Yaroslav, 2026-11-29: the machine gun while it drops its troops).</summary>
        public static bool CanTarget(UnitDef shooter, Attacker a) =>
            CanTarget(shooter, a.Def) || (a.Landed && HasWord(a.Def.TargetableLandedBy, shooter.WeaponClass));

        /// <summary>The weapon class of a shooter: weapon_class, or for attackers (who have none) their damage_type.</summary>
        static string WeaponOf(UnitDef d) => string.IsNullOrEmpty(d.WeaponClass) ? d.DamageType : d.WeaponClass;

        /// <summary>Can this attacker shoot at our drone? By the drone body's targetable_by, as we shoot theirs.</summary>
        static bool CanShootDrone(UnitDef shooter, Drone dr) =>
            dr.Alive && dr.Body != null && HasWord(dr.Body.TargetableBy, WeaponOf(shooter));

        static ShooterClass ClassOf(UnitDef d)
        {
            switch (d.Type)
            {
                case "vehicle": return ShooterClass.Vehicle;
                case "aviation": return ShooterClass.Aviation;
                case "indirect": return ShooterClass.Indirect;
                default: return ShooterClass.Troops;
            }
        }

        // ---- shots (Ballistics.cs) -------------------------------------------------------------------------------
        // A bullet or tank round is a line: aimed where the target will be when the round gets there, turned by a
        // random angle from the weapon's spread, and it hits the first enemy it passes close enough to (target, a
        // neighbour, someone behind). Worked out at once; the damage counts when the round arrives.

        const float DefaultBulletMps = 800f, DefaultShellMps = 100f, DefaultMissileMps = 200f, DefaultGrenadeMps = 20f;

        static float HitRadiusOf(UnitDef d)
        {
            if (d.HitRadiusM > 0f) return d.HitRadiusM;
            switch (d.Type)
            {
                case "vehicle": return 2.5f;
                case "emplacement": return 1.5f;
                case "aviation": return d.Subtype == "helicopter" ? 4f : 0.3f;
                default: return Ballistics.ReferenceHitRadiusM;
            }
        }

        static bool IsInAir(Unit u) => u is Drone || (u is Attacker a && a.InAir);

        static float HitRadiusOfUnit(Unit u) =>
            u is Drone dr ? (dr.Body != null ? HitRadiusOf(dr.Body) : 0f) : HitRadiusOf(u.Def);

        double Gauss() => Ballistics.Gauss(rng);

        // Where to aim so the round meets a moving target, misjudging its speed a little.
        void Lead(Unit target, float flightS, out float x, out float y)
        {
            float judged = 1f + (float)Gauss() * rules.LeadError;
            x = target.X + target.VX * flightS * judged;
            y = target.Y + target.VY * flightS * judged;
        }

        // A target only half seen (forest belt, dusk): with chance 1 - seen the shooter does not really know where it
        // is and aims at a guess around it.
        void BlindAim(float seen, ref float x, ref float y)
        {
            if (rng.NextDouble() < seen) return;
            x += (float)Gauss() * rules.BlindAimErrorM;
            y += (float)Gauss() * rules.BlindAimErrorM;
        }

        // How far along the line from (sx, sy) in direction (ux, uy) the round meets u, or -1 if it passes by.
        float AlongIfHit(float sx, float sy, float ux, float uy, float speed, float range, Unit u)
        {
            float dx0 = u.X - sx, dy0 = u.Y - sy;
            float t = (float)Math.Sqrt(dx0 * dx0 + dy0 * dy0) / speed;
            float wx = dx0 + u.VX * t, wy = dy0 + u.VY * t;   // where it will be when the round gets there
            float along = wx * ux + wy * uy;
            if (along <= 0f || along > range) return -1f;
            float lateral = Math.Abs(wx * uy - wy * ux);
            return lateral <= HitRadiusOfUnit(u) ? along : -1f;
        }

        void FireLine(Unit s, Unit target, float aimSeen, bool moving)
        {
            var w = s.Def;
            float speed = w.ProjectileSpeedMps > 0f ? w.ProjectileSpeedMps : DefaultBulletMps;
            float range = RangeOf(s);
            float dist = (float)Math.Sqrt((target.X - s.X) * (target.X - s.X) + (target.Y - s.Y) * (target.Y - s.Y));
            Lead(target, dist / speed, out float px, out float py);
            BlindAim(aimSeen, ref px, ref py);
            if ((target is Attacker air && air.InAir) || target is Drone)
            {
                // Aircraft weave and change speed: the shooter's aim point is off by about aircraft_evasion_m.
                px += (float)Gauss() * rules.AircraftEvasionM;
                py += (float)Gauss() * rules.AircraftEvasionM;
            }
            // Accuracy is quoted at accuracy_ref_m (half the range before ranges were cut by 3, 2026-11-17), so cutting the
            // range does not make the weapon itself less accurate.
            float accuracy = s is Attacker led ? w.Accuracy * led.AuraAccuracyMult : w.Accuracy;   // commander aura (#103)
            float sigma = Ballistics.AngularSpread(accuracy, w.AccuracyRefM > 0f ? 2f * w.AccuracyRefM : w.RangeM);
            if (moving && w.MoveAccuracyMult > 0f) sigma /= w.MoveAccuracyMult;
            double ang = Math.Atan2(py - s.Y, px - s.X) + Gauss() * sigma;
            float ux = (float)Math.Cos(ang), uy = (float)Math.Sin(ang);

            // A shot up at an aircraft or drone can only hit something in the air (a miss goes into the sky), and a shot
            // at the ground passes under anything flying (Yaroslav, 2026-11-16).
            bool atAir = IsInAir(target);
            Unit victim = null;
            float best = float.MaxValue;
            if (s is Defender)
            {
                foreach (var a in attackers)
                {
                    if (!a.Alive || a.InAir != atAir || !CanTarget(w, a)) continue;
                    float along = AlongIfHit(s.X, s.Y, ux, uy, speed, range, a);
                    if (along >= 0f && along < best) { best = along; victim = a; }
                }
            }
            else
            {
                if (!atAir)
                    foreach (var d in defenders)
                    {
                        if (!d.Alive || d.Def.Type == "aviation") continue;   // recon drones: not targetable yet
                        float along = AlongIfHit(s.X, s.Y, ux, uy, speed, range, d);
                        if (along >= 0f && along < best) { best = along; victim = d; }
                    }
                foreach (var dr in drones)
                {
                    if (!atAir || !CanShootDrone(w, dr)) continue;
                    float along = AlongIfHit(s.X, s.Y, ux, uy, speed, range, dr);
                    if (along >= 0f && along < best) { best = along; victim = dr; }
                }
            }

            float endAlong = victim != null ? best : Math.Min(range, dist + 30f);
            float dmg = 0f;
            if (victim is Drone hitDrone)
                dmg = w.Damage * ArmourFactor(w.DamageType, hitDrone.Body.Armour);   // in the air: no cover
            else if (victim != null)
            {
                var cls = ClassOf(w);
                var cover = vision != null ? vision.CoverFor(s.X, s.Y, victim.X, victim.Y) : null;
                if (cover != null && rng.NextDouble() >= cover.CoverAcc[(int)cls]) victim = null;   // stopped by the cover
                else
                {
                    dmg = w.Damage * ArmourFactor(w.DamageType, victim.Def.Armour);
                    if (cover != null) dmg *= cover.CoverDmg[(int)cls];
                    var under = vision != null ? vision.ObstacleAt(victim.X, victim.Y) : null;
                    if (under != null) dmg *= under.OnCoverMult;
                }
            }
            float arrives = RoundTime + endAlong / speed;
            traces.Add(new ShotTrace
            {
                ShooterId = s.Id, FromX = s.X, FromY = s.Y, ToX = s.X + ux * endAlong, ToY = s.Y + uy * endAlong,
                FiredAt = RoundTime, ArrivesAt = arrives, Hit = victim != null, ByAttacker = s is Attacker
            });
            if (w.BlastRadiusM > 0f)
            {
                // An explosive round without guidance: it bursts where it ends.
                projectiles.Add(new Projectile
                {
                    Id = nextId++, Kind = ProjectileKind.Shell, Shooter = s, Weapon = w, X = s.X, Y = s.Y,
                    FromX = s.X, FromY = s.Y, ToX = s.X + ux * endAlong, ToY = s.Y + uy * endAlong,
                    LaunchedAt = RoundTime, LandsAt = arrives, Damage = w.Damage
                });
                return;
            }
            if (victim != null && dmg > 0f)
                pendingHits.Add(new PendingHit { Due = arrives, Shooter = s, Victim = victim, Damage = dmg });
        }

        // Mortar: the shell flies over everything to where the target will be, and lands with a spread that grows
        // with distance; it bursts there, whoever is near.
        void FireShell(Unit s, Unit target, float aimSeen)
        {
            var w = s.Def;
            float speed = w.ProjectileSpeedMps > 0f ? w.ProjectileSpeedMps : DefaultShellMps;
            float dist = (float)Math.Sqrt((target.X - s.X) * (target.X - s.X) + (target.Y - s.Y) * (target.Y - s.Y));
            float flight = dist / speed;
            Lead(target, flight, out float px, out float py);
            BlindAim(aimSeen, ref px, ref py);
            if (w.SpreadM > 0f)
            {
                // A zone around the aim point, rings with their own share of rounds (Yaroslav, 2026-11-15).
                Ballistics.SampleZone(rng, w.SpreadM, rules.SpreadRingShares, out float zx, out float zy);
                AddShell(s, w, s.X, s.Y, px + zx, py + zy, flight, w.Damage, false);
                return;
            }
            float dRef = Math.Max(1f, w.RangeM / 2f);
            float sigma = Ballistics.GroundSpread(w.Accuracy, w.BlastRadiusM) * dist / dRef;
            AddShell(s, w, s.X, s.Y, px + (float)Gauss() * sigma, py + (float)Gauss() * sigma, flight, w.Damage, false);
        }

        void AddShell(Unit s, UnitDef w, float fromX, float fromY, float toX, float toY, float flight, float damage, bool fromAbove)
        {
            projectiles.Add(new Projectile
            {
                Id = nextId++, Kind = ProjectileKind.Shell, Shooter = s, Weapon = w, X = fromX, Y = fromY,
                FromX = fromX, FromY = fromY, ToX = toX, ToY = toY, LaunchedAt = RoundTime, LandsAt = RoundTime + flight,
                Damage = damage, FromAbove = fromAbove
            });
        }

        // ATGM: flies at its speed and follows the target; at the end the guidance works with chance accuracy.
        void LaunchMissile(Unit s, Unit target)
        {
            projectiles.Add(new Projectile
            {
                Id = nextId++, Kind = ProjectileKind.Missile, Shooter = s, Weapon = s.Def, X = s.X, Y = s.Y,
                FromX = s.X, FromY = s.Y, ToX = target.X, ToY = target.Y, LaunchedAt = RoundTime, Target = target,
                Damage = s.Def.Damage
            });
        }

        // Where a guided round ends: on the target, or a few metres off when the guidance fails.
        void GuidedImpact(UnitDef w, float tx, float ty, out float x, out float y)
        {
            x = tx; y = ty;
            if (rng.NextDouble() < w.Accuracy) return;
            double a = rng.NextDouble() * 2.0 * Math.PI;
            float r = rules.GuidedMissM * (0.5f + (float)rng.NextDouble());
            x += (float)Math.Cos(a) * r;
            y += (float)Math.Sin(a) * r;
        }

        void FlyProjectiles(float dt)
        {
            foreach (var p in projectiles)
            {
                if (!p.Alive) continue;
                if (p.Kind == ProjectileKind.Shell)
                {
                    float f = p.LandsAt > p.LaunchedAt ? Math.Min(1f, (RoundTime - p.LaunchedAt) / (p.LandsAt - p.LaunchedAt)) : 1f;
                    p.X = p.FromX + (p.ToX - p.FromX) * f;
                    p.Y = p.FromY + (p.ToY - p.FromY) * f;
                    if (RoundTime + 1e-4f < p.LandsAt) continue;
                    Burst(p, p.ToX, p.ToY);
                    continue;
                }
                // Missile: head for the target while it lives, then for where it was.
                if (p.Target != null && p.Target.Alive) { p.ToX = p.Target.X; p.ToY = p.Target.Y; }
                float speed = p.Weapon.ProjectileSpeedMps > 0f ? p.Weapon.ProjectileSpeedMps : DefaultMissileMps;
                float dx = p.ToX - p.X, dy = p.ToY - p.Y, dist = (float)Math.Sqrt(dx * dx + dy * dy), step = speed * dt;
                if (dist > step) { p.X += dx / dist * step; p.Y += dy / dist * step; continue; }
                float ix = p.ToX, iy = p.ToY;
                if (p.Target != null && p.Target.Alive) GuidedImpact(p.Weapon, p.ToX, p.ToY, out ix, out iy);
                Burst(p, ix, iy);
            }
            projectiles.RemoveAll(p => !p.Alive);
        }

        void Burst(Projectile p, float x, float y)
        {
            p.X = x; p.Y = y; p.Alive = false;
            if (p.Shooter is Defender) Explode(p.Shooter, x, y, p.Damage, p.Weapon.BlastRadiusM, p.FromAbove, p.Weapon);
        }

        void ApplyArrivedHits()
        {
            for (int i = 0; i < pendingHits.Count; i++)
            {
                var h = pendingHits[i];
                if (h.Due > RoundTime + 1e-4f) continue;
                if (h.Victim.Alive) { StatsFor(h.Shooter.Def).ShotsHit++; Hit(h.Shooter, h.Victim, h.Damage); }
                pendingHits[i] = new PendingHit { Due = float.MinValue };
            }
            pendingHits.RemoveAll(h => h.Due == float.MinValue);
        }

        bool ReadyToShoot(Unit shooter, float dt)
        {
            shooter.ShotCooldown = Math.Max(0f, shooter.ShotCooldown - dt);
            return shooter.ShotCooldown <= 0f && shooter.Def.AttackSpeed > 0f && shooter.Def.Damage > 0f;
        }

        void BeginShot(Unit shooter)
        {
            shooter.ShotCooldown = 1f / shooter.Def.AttackSpeed;
            shooter.ShotsFired++;
            shooter.LastShotAt = RoundTime;
            StatsFor(shooter.Def).ShotsFired++;
        }

        float RangeOf(Unit u) => RangeAt(u.Def, u.X, u.Y);

        // Direct fire with the own-sight rule needs the shooter's own view; indirect fire always uses shared vision.
        bool OwnSightOnly(UnitDef d) => rules.DirectFireNeedsOwnSight && d.Behaviour != "indirect_fire";

        /// <summary>
        /// How well the shooter can aim at the target: with the own-sight rule, its own view; otherwise what its side
        /// sees (shared vision). With direct_fire_needs_line_of_sight (Yaroslav, 2026-11-17) direct fire also needs a clear
        /// line from the shooter to the target: a target the recon drone sees behind a forest belt cannot be shot until
        /// the shooter itself has it in view (any distance within range). Indirect fire (mortar) and shots at aircraft
        /// and drones (above the trees) do not need it.
        /// </summary>
        float AimAt(Unit shooter, Unit target, bool ownSight)
        {
            if (ownSight) return Seen(shooter.X, shooter.Y, SightOf(shooter.Def), target.X, target.Y);
            float c = target.SeenChance;
            if (c > 0f && rules.DirectFireNeedsLineOfSight && !shooter.Def.IndirectFire && !IsInAir(target))
                c = Math.Min(c, Seen(shooter.X, shooter.Y, RangeOf(shooter) + 1f, target.X, target.Y));
            return c;
        }

        /// <summary>
        /// One of the shooter's own side stands in its line of fire (within friendly_block_m of the line, between the
        /// two), so it holds fire (Yaroslav, 2026-11-17: a column cannot shoot over its own men's backs). Indirect fire
        /// and shots at aircraft and drones go over everyone.
        /// </summary>
        bool FriendBlocks(Unit shooter, Unit target)
        {
            float w = rules.FriendlyBlockM;
            if (w <= 0f || shooter.Def.IndirectFire || IsInAir(target)) return false;
            float dx = target.X - shooter.X, dy = target.Y - shooter.Y;
            float dist = (float)Math.Sqrt(dx * dx + dy * dy);
            if (dist < 2f) return false;
            float ux = dx / dist, uy = dy / dist;
            if (shooter is Attacker)
            {
                foreach (var o in attackers)
                    if (o != shooter && o.Alive && !o.InAir && Between(o, shooter, ux, uy, dist, w)) return true;
            }
            else
            {
                foreach (var o in defenders)
                    if (o != shooter && o.Alive && o.Def.Type != "aviation" && Between(o, shooter, ux, uy, dist, w)) return true;
            }
            return false;
        }

        static bool Between(Unit o, Unit s, float ux, float uy, float dist, float w)
        {
            float ox = o.X - s.X, oy = o.Y - s.Y;
            float along = ox * ux + oy * uy;
            if (along < 1f || along > dist - 1f) return false;
            float side = Math.Abs(ox * uy - oy * ux);
            return side < w;
        }

        static bool InRange(Unit a, Unit b, float range)
        {
            float dx = a.X - b.X, dy = a.Y - b.Y;
            return dx * dx + dy * dy <= range * range;
        }

        // weapon: the round that hit (null = the shooter's own weapon). blast: an explosion at (bx, by) with radius br.
        void Hit(Unit shooter, Unit target, float dmg, UnitDef weapon = null, bool blast = false,
            float bx = 0f, float by = 0f, float br = 0f)
        {
            if (dmg <= 0f || !target.Alive) return;
            float done = Math.Min(dmg, target.Hp);
            StatsFor(shooter.Def).DamageDealt += done;
            if (target is Drone dr)
            {
                // Shot down: same as the drone ending its flight, the operator's 1/attack_speed starts now.
                dr.Hp -= dmg;
                if (dr.Hp <= 0f) { StatsFor(dr.Def).DronesLost++; EndDroneFlight(dr); }
                return;
            }
            StatsFor(target.Def).DamageTaken += done;
            target.Hp -= dmg;
            if (target is Attacker hitA && hitA.Band != null)
            {
                // Squad styles (#153): a hit puts the squad in contact; a bounding runner drops into cover.
                hitA.Band.ContactUntil = RoundTime + rules.BoundContactS;
                if (hitA.Hp > 0f && hitA.Band.Bounding && !hitA.Holding && !hitA.CoverDash) TryCoverDash(hitA);
            }
            if (target.Hp <= 0f)
            {
                target.Alive = false;
                if (target is Defender victim)
                {
                    if (!victim.Reinforcement) losses.Add(new Loss
                    {
                        Time = RoundTime, Wave = WaveNumber, VictimId = target.Def.Id, KillerId = shooter.Def.Id,
                        X = target.X, Y = target.Y, KillerX = shooter.X, KillerY = shooter.Y,
                        Wounded = victim.VeteranLevel > 0, DefenderId = victim.Id,
                    });
                }
                else if (target is Attacker a)
                {
                    CreditKill(shooter, a);
                    RecordKill(shooter, a, weapon ?? shooter.Def, blast, bx, by, br);
                }
            }
        }

        // ---- death events (#158) -------------------------------------------------------------------------------------

        readonly List<DeathEvent> deaths = new List<DeathEvent>();
        /// <summary>Attackers that died in the last Step, in the order they died. Cleared at the start of every Step.</summary>
        public IReadOnlyList<DeathEvent> Deaths => deaths;

        /// <summary>The death cause a weapon gives: a blast is Explosive, otherwise by weapon_class (damage_type when empty).</summary>
        public static DeathCause CauseOf(UnitDef weapon)
        {
            if (weapon == null) return DeathCause.Other;
            if (weapon.BlastRadiusM > 0f) return DeathCause.Explosive;
            switch (WeaponOf(weapon))
            {
                case "sniper": return DeathCause.Sniper;
                case "machine_gun":
                case "air_defence": return DeathCause.MachineGun;
                case "explosive": return DeathCause.Explosive;
                default: return DeathCause.Rifle;
            }
        }

        void RecordKill(Unit shooter, Attacker a, UnitDef weapon, bool blast, float bx, float by, float br)
        {
            var cause = blast ? DeathCause.Explosive : CauseOf(weapon);
            float fx = blast ? bx : shooter.X, fy = blast ? by : shooter.Y;
            float dx = a.X - fx, dy = a.Y - fy, len = (float)Math.Sqrt(dx * dx + dy * dy);
            if (len > 1e-4f) { dx /= len; dy /= len; } else { dx = 0f; dy = 0f; }
            // Its own random stream: rolling the head shot must not change any combat roll (the battle result).
            // Sniper: head with chance = its accuracy. Other bullets: death_head_chance_bullet (death set, 2026-12-16).
            double headChance = cause == DeathCause.Sniper ? weapon.Accuracy
                : cause == DeathCause.Rifle || cause == DeathCause.MachineGun ? rules.DeathHeadChanceBullet : 0.0;
            var region = headChance > 0.0 && deathRng.NextDouble() < headChance ? DeathRegion.Head : DeathRegion.Body;
            if (cause == DeathCause.Explosive && !blast) { bx = a.X; by = a.Y; br = weapon.BlastRadiusM; }
            if (cause != DeathCause.Explosive) { bx = 0f; by = 0f; br = 0f; }
            AddDeath(a, cause, dx, dy, region, bx, by, br, weapon != null ? WeaponOf(weapon) ?? "" : "");
        }

        /// <summary>The blast zone for a victim at this distance from the blast point (battle_rules.csv).</summary>
        public static BlastZone ZoneOf(float distance, float radius, BattleRules rules)
        {
            if (radius <= 0f) return distance <= 0f ? BlastZone.Centre : BlastZone.Far;
            float share = Math.Max(0f, distance) / radius;
            if (share <= rules.DeathBlastCentreShare) return BlastZone.Centre;
            return share <= rules.DeathBlastNearShare ? BlastZone.Near : BlastZone.Far;
        }

        void AddDeath(Attacker a, DeathCause cause, float dirX, float dirY, DeathRegion region, float bx, float by, float br,
            string weapon)
        {
            var zone = BlastZone.None;
            if (cause == DeathCause.Explosive)
            {
                float zx = a.X - bx, zy = a.Y - by;
                zone = ZoneOf((float)Math.Sqrt(zx * zx + zy * zy), br, rules);
            }
            deaths.Add(new DeathEvent
            {
                Time = RoundTime, AttackerId = a.Id, UnitId = a.Def.Id, X = a.X, Y = a.Y, Cause = cause,
                DirX = dirX, DirY = dirY, Region = region, BlastX = bx, BlastY = by, BlastRadiusM = br,
                Zone = zone, Weapon = weapon
            });
        }

        // Radial linear falloff: at impact centre 100% damage, at radius 0%.
        // Armour applies per victim. Do not roll accuracy again for each unit caught in the blast.
        public static float BlastFalloff(float distance, float radius)
        {
            if (radius <= 0f) return distance <= 0f ? 1f : 0f;
            return Math.Max(0f, Math.Min(1f, 1f - Math.Max(0f, distance) / radius));
        }

        void Explode(Unit shooter, float cx, float cy, float baseDamage,
            float radius, bool fromAbove, UnitDef weapon = null)
        {
            weapon = weapon ?? shooter.Def;
            foreach (var a in attackers)
            {
                if (!a.Alive) continue;
                float dx = a.X - cx, dy = a.Y - cy;
                // Measured to its edge, not its centre: a shell landing on a tank's hull hits it in full.
                float dist = Math.Max(0f, (float)Math.Sqrt(dx * dx + dy * dy) - HitRadiusOf(a.Def));
                float scale = BlastFalloff(dist, radius);
                if (scale <= 0f) continue;
                float dmg = baseDamage * ArmourFactor(weapon.DamageType, a.Def.Armour) * scale;
                if (!fromAbove && vision != null)
                {
                    var cover = vision.CoverFor(shooter.X, shooter.Y, a.X, a.Y);
                    var cls = ClassOf(weapon);
                    if (cover != null) dmg *= cover.CoverDmg[(int)cls];
                    var obstacle = vision.ObstacleAt(a.X, a.Y);
                    if (obstacle != null && cls != ShooterClass.Indirect) dmg *= obstacle.OnCoverMult;
                }
                Hit(shooter, a, dmg, weapon, true, cx, cy, radius);
            }
        }

        void FireDefenders(float dt)
        {
            foreach (var d in defenders)
            {
                if (!d.Alive || d.State != DefenderState.Standing || d.Def.LaunchesDrones || !ReadyToShoot(d, dt)) continue;
                float range = RangeOf(d);
                // Retain a live visible target, otherwise pick nearest. Indirect fire uses shared sight.
                bool own = OwnSightOnly(d.Def);
                var target = d.Target as Attacker;
                float minRange = d.Def.MinRangeM;
                if (target == null || !target.Alive || AimAt(d, target, own) <= 0f || !InRange(d, target, range) ||
                    (minRange > 0f && InRange(d, target, minRange)))
                {
                    target = null;
                    float best = float.MaxValue;
                    foreach (var a in attackers)
                    {
                        if (!a.Alive || a.SeenChance <= 0f || !CanTarget(d.Def, a)) continue;
                        float dx = a.X - d.X, dy = a.Y - d.Y, dist = dx * dx + dy * dy;
                        if (dist > range * range || dist < minRange * minRange) continue;
                        if (dist >= best) continue;
                        if (AimAt(d, a, own) <= 0f) continue;
                        best = dist; target = a;
                    }
                    d.Target = target;
                }
                if (target == null) continue;
                Record(d);
                if (FriendBlocks(d, target)) continue;   // one of ours in the way: hold fire, stay ready
                BeginShot(d);
                float aim = AimAt(d, target, own);
                if (d.Def.IndirectFire) FireShell(d, target, aim);
                else if (d.Def.Guided) LaunchMissile(d, target);
                else FireLine(d, target, aim, false);
            }
        }

        void FireAttackers(float dt)
        {
            foreach (var a in attackers)
            {
                if (!a.Alive || !ReadyToShoot(a, dt)) continue;
                bool moving = !a.Dismounting && !a.Stuck && !a.Holding && a.Def.SpeedMps > 0f;
                if (moving && !a.Def.FireOnMove) continue;
                float range = RangeOf(a);
                bool own = OwnSightOnly(a.Def);
                Unit target = a.Target;
                if (target is Drone held && !CanShootDrone(a.Def, held)) target = null;
                if (target == null || !target.Alive || AimAt(a, target, own) <= 0f || !InRange(a, target, range))
                {
                    target = null;
                    float best = float.MaxValue;
                    // Our drones first (a drone coming at you is the threat), like our side puts aviation first.
                    foreach (var dr in drones)
                    {
                        if (!CanShootDrone(a.Def, dr) || dr.SeenChance <= 0f) continue;
                        float dx = a.X - dr.X, dy = a.Y - dr.Y, dist = dx * dx + dy * dy;
                        if (dist > range * range || dist >= best) continue;
                        if (AimAt(a, dr, own) <= 0f) continue;
                        best = dist; target = dr;
                    }
                    if (target == null)
                    {
                        foreach (var d in defenders)
                        {
                            if (!d.Alive || d.SeenChance <= 0f || d.Def.Type == "aviation") continue;   // recon drones: not targetable yet
                            float dx = a.X - d.X, dy = a.Y - d.Y, dist = dx * dx + dy * dy;
                            if (dist > range * range || dist >= best) continue;
                            if (AimAt(a, d, own) <= 0f) continue;
                            best = dist; target = d;
                        }
                    }
                    a.Target = target;
                }
                if (target != null && !FriendBlocks(a, target))
                {
                    if (a.Band != null) a.Band.ContactUntil = RoundTime + rules.BoundContactS;   // in contact (#153)
                    BeginShot(a);
                    FireLine(a, target, AimAt(a, target, own), moving);
                }
            }
        }

        // ---- drones ---------------------------------------------------------------------------------------------

        static string ClassOfTarget(UnitDef d)
        {
            if (!string.IsNullOrEmpty(d.TargetClass)) return d.TargetClass;
            return d.Type == "aviation" ? "aviation" : d.Type == "vehicle" ? "heavy" : "infantry";
        }

        // Position of a class in the operator's list; -1 when the operator never goes for it.
        static int PriorityOf(UnitDef op, UnitDef target)
        {
            string cls = ClassOfTarget(target);
            if (string.IsNullOrEmpty(op.TargetOrder)) return 0;
            int rank = 0, from = 0;
            while (from < op.TargetOrder.Length)
            {
                int space = op.TargetOrder.IndexOf(' ', from);
                if (space < 0) space = op.TargetOrder.Length;
                if (string.Equals(op.TargetOrder.Substring(from, space - from), cls, StringComparison.OrdinalIgnoreCase)) return rank;
                rank++;
                from = space + 1;
            }
            return -1;
        }

        // The best target for this operator right now: seen by anyone on our side, inside the operator's range, of a
        // class it goes for. Highest priority first; among equals the one furthest along (closest to the rear edge).
        Attacker PickDroneTarget(Defender op)
        {
            float range = RangeOf(op);
            bool single = op.Def.DroneAmmo == 1;
            Attacker best = null;
            int bestRank = int.MaxValue;
            foreach (var a in attackers)
            {
                if (!a.Alive || a.SeenChance <= 0f || !CanTarget(op.Def, a) || !InRange(op, a, range)) continue;
                int rank = PriorityOf(op.Def, a.Def);
                if (rank < 0) continue;
                if (single && TargetedByDrone(a)) continue;   // one single-use drone per target at a time
                if (rank < bestRank || (rank == bestRank && (a.Y > best.Y || (a.Y == best.Y && a.Id < best.Id))))
                {
                    best = a; bestRank = rank;
                }
            }
            return best;
        }

        bool TargetedByDrone(Attacker a)
        {
            foreach (var dr in drones) if (dr.Alive && dr.Target == a && dr.Def.DroneAmmo == 1) return true;
            return false;
        }

        bool ActiveDroneFor(Defender op)
        {
            foreach (var dr in drones) if (dr.Alive && dr.Owner == op) return true;
            return false;
        }

        Attacker PickNearbyFpvTarget(Drone dr)
        {
            if (dr.Def.DroneSightRangeM <= 0f) return null;
            Attacker best = null;
            int rank = int.MaxValue;
            foreach (var a in attackers)
            {
                if (!a.Alive || !CanTarget(dr.Def, a.Def) ||
                    Seen(dr.X, dr.Y, dr.Def.DroneSightRangeM, a.X, a.Y) <= 0f ||
                    TargetedByDrone(a)) continue;
                int candidate = PriorityOf(dr.Def, a.Def);
                if (candidate < 0) continue;
                if (candidate < rank || (candidate == rank && (best == null || a.Y > best.Y ||
                    (a.Y == best.Y && a.Id < best.Id))))
                {
                    best = a; rank = candidate;
                }
            }
            return best;
        }

        static void MoveDroneTowards(Drone dr, float x, float y, float dt)
        {
            float dx = x - dr.X, dy = y - dr.Y;
            float dist = (float)Math.Sqrt(dx * dx + dy * dy);
            float step = Math.Max(0f, dr.Def.DroneSpeedMps) * dt;
            float x0 = dr.X, y0 = dr.Y;
            if (dist <= step) { dr.X = x; dr.Y = y; }
            else if (dist > 0f) { dr.X += dx / dist * step; dr.Y += dy / dist * step; }
            if (dt > 0f) { dr.VX = (dr.X - x0) / dt; dr.VY = (dr.Y - y0) / dt; }   // they lead it like any target
        }

        // Launch uses attack_speed in shots/second. A drone in flight IS the active shot.
        // No cooldown starts until it detonates or is destroyed.
        void LaunchDrones(float dt)
        {
            foreach (var op in defenders)
            {
                if (!op.Alive || op.State != DefenderState.Standing || op.Def.DroneAmmo <= 0 ||
                    op.Def.AttackSpeed <= 0f) continue;
                if (op.ReloadLeft > 0f)
                {
                    op.ReloadLeft = Math.Max(0f, op.ReloadLeft - dt);
                    if (op.ReloadLeft > 0f) continue;
                }
                if (op.DroneInFlight || ActiveDroneFor(op)) continue;
                bool waypoint = op.Def.Behaviour == "fpv_launcher" && op.HasDroneWaypoint;
                var target = waypoint ? null : PickDroneTarget(op);
                if (!waypoint && target == null) continue;
                UnitDef body = null;
                if (!string.IsNullOrEmpty(op.Def.DroneUnit)) units.TryGet(op.Def.DroneUnit, out body);
                drones.Add(new Drone
                {
                    Id = nextId++, Owner = op, Def = op.Def, Body = body, Hp = body != null ? body.Hp : 0f, X = op.X, Y = op.Y,
                    Target = target, AmmoLeft = op.Def.DroneAmmo,
                    UsesWaypoint = waypoint, WaypointX = op.DroneWaypointX, WaypointY = op.DroneWaypointY
                });
                op.DroneInFlight = true;
                op.ShotsFired++;
                op.LastShotAt = RoundTime;
                StatsFor(op.Def).ShotsFired++;
            }
        }

        // Single lifecycle hook for either a successful explosion or the drone being shot down.
        void EndDroneFlight(Drone dr)
        {
            if (!dr.Alive) return;
            dr.Alive = false;
            dr.Owner.DroneInFlight = false;
            dr.Owner.ReloadLeft = dr.Def.AttackSpeed > 0f ? 1f / dr.Def.AttackSpeed : 0f;
        }

        /// <summary>Destroy an airborne drone (e.g., when it is shot down).
        /// Hostile AA interception is not yet simulated; this API is its future integration hook.</summary>
        public bool TryDestroyDrone(int droneId)
        {
            foreach (var dr in drones)
            {
                if (!dr.Alive || dr.Id != droneId) continue;
                EndDroneFlight(dr);
                return true;
            }
            return false;
        }

        void FlyDrones(float dt)
        {
            for (int i = 0; i < drones.Count; i++)
            {
                var dr = drones[i];
                if (!dr.Alive) continue;
                if (rules.DroneLostWithOperator && !dr.Owner.Alive) { EndDroneFlight(dr); continue; }

                if (dr.UsesWaypoint)
                {
                    // Its own camera first; otherwise anything the side sees (shared vision) within the operator's range.
                    if (dr.Target == null || !dr.Target.Alive)
                        dr.Target = PickNearbyFpvTarget(dr) ?? PickDroneTarget(dr.Owner);
                    if (dr.Target == null)
                    {
                        MoveDroneTowards(dr, dr.WaypointX, dr.WaypointY, dt);
                        dr.Target = PickNearbyFpvTarget(dr) ?? PickDroneTarget(dr.Owner);
                        if (dr.Target == null) continue;
                    }
                }
                else if (dr.Target == null || !dr.Target.Alive)
                {
                    dr.Target = PickDroneTarget(dr.Owner);
                    if (dr.Target == null) { EndDroneFlight(dr); continue; }
                }

                MoveDroneTowards(dr, dr.Target.X, dr.Target.Y, dt);
                if (!InRangeDrone(dr, dr.Target)) continue;

                if (dr.Def.DropIntervalS <= 0f)
                {
                    // FPV: guided to the target; the guidance works with chance accuracy, otherwise it hits a few
                    // metres off. Full damage at the point of impact, falling off to the blast radius.
                    GuidedImpact(dr.Def, dr.Target.X, dr.Target.Y, out float fx, out float fy);
                    Explode(dr.Owner, fx, fy, dr.Def.Damage, dr.Def.BlastRadiusM, true);
                    EndDroneFlight(dr); // starts 3-second reload AFTER the blast
                    continue;
                }

                // Bomber: six successive grenade drops before the drone returns / is consumed.
                dr.DropTimer -= dt;
                if (dr.DropTimer > 0f) continue;
                dr.DropTimer = dr.Def.DropIntervalS;
                // The grenade falls from the drone's height: aimed where the target will be, landing with a spread.
                float gSpeed = dr.Def.ProjectileSpeedMps > 0f ? dr.Def.ProjectileSpeedMps : DefaultGrenadeMps;
                float fall = rules.DroneAltitudeM / gSpeed;
                Lead(dr.Target, fall, out float gx, out float gy);
                float gs = Ballistics.GroundSpread(dr.Def.Accuracy, dr.Def.BlastRadiusM);
                AddShell(dr.Owner, dr.Def, dr.X, dr.Y, gx + (float)Gauss() * gs, gy + (float)Gauss() * gs, fall, dr.Def.Damage, true);
                if (--dr.AmmoLeft <= 0) EndDroneFlight(dr);
            }
            drones.RemoveAll(d => !d.Alive);
        }

        static bool InRangeDrone(Drone dr, Attacker target)
        {
            float dx = target.X - dr.X, dy = target.Y - dr.Y;
            return dx * dx + dy * dy < 0.0001f;
        }

        // ---- experience and veterans (#88, unit-progression.md sections 4 and 10) -------------------------------
        // A kill gives the defender that made it (an operator for its drone, a mortar for its shell) threat_value x
        // xp_per_threat points; a support call gives nothing. Every held wave gives each defender on the field
        // xp_per_wave_held. Passing a veteran_xp threshold makes it a veteran (levels 1..3). Experience does not change
        // unit numbers (decided: a discount only): a new level takes veteran_upgrade_discount off the next upgrade, and
        // a veteran at 0 hp is wounded instead of killed.

        readonly List<Defender> wounded = new List<Defender>();
        readonly List<Defender> fallen = new List<Defender>();
        /// <summary>Veterans wounded and resting off the field now.</summary>
        public IReadOnlyList<Defender> Wounded => wounded;
        /// <summary>Defenders killed in this battle (normal units at 0 hp), with their experience and kills.</summary>
        public IReadOnlyList<Defender> Fallen => fallen;

        void CreditKill(Unit shooter, Attacker a)
        {
            var d = shooter as Defender ?? (shooter as Drone)?.Owner;
            if (d == null || d.Def.IsSupportCall) return;
            d.Kills++;
            GiveXp(d, a.Def.ThreatValue * rules.XpPerThreat);
        }

        /// <summary>Add experience to a defender and raise its veteran level when it passes a threshold.</summary>
        public void GiveXp(Defender d, float xp)
        {
            if (d == null || !(xp > 0f) || d.Reinforcement) return;
            d.Xp += xp;
            if (!d.Def.CanBeVeteran) return;
            var t = rules.VeteranXp;
            int level = 0;
            if (t != null) while (level < t.Length && d.Xp >= t[level]) level++;
            if (level > d.VeteranLevel) d.VeteranLevel = level;
        }

        void ReturnWounded()
        {
            for (int i = wounded.Count - 1; i >= 0; i--)
            {
                var d = wounded[i];
                if (WaveNumber < d.BackAfterWave) continue;
                wounded.RemoveAt(i);
                d.Alive = true;
                d.Hp = d.Def.Hp;
                d.House = -1;
                d.Target = null;
                d.ReloadLeft = 0f;
                d.DroneInFlight = false;
                d.State = DefenderState.Standing;
                d.X = d.TargetX;
                d.Y = d.TargetY;
                defenders.Add(d);
            }
        }

        // ---- deaths ---------------------------------------------------------------------------------------------

        void Cleanup()
        {
            // Repeat: a carrier's blast can kill troops that were already checked.
            bool again = true;
            while (again)
            {
                again = false;
                foreach (var a in attackers)
                {
                    if (a.Alive || a.Crossed || a.Handled) continue;
                    a.Handled = true;
                    Destroyed(a);
                    again = true;
                }
            }
            foreach (var d in defenders)
            {
                if (d.Alive || d.Reinforcement) continue;   // a reinforcement just leaves (#184)
                if (d.VeteranLevel > 0)
                {
                    // A veteran is wounded, not killed (Yaroslav 2026-11-29): off the field for veteran_wounded_rest_waves
                    // held waves, then back on its spot with full hp, its experience kept.
                    StatsFor(d.Def).Wounded++;
                    d.BackAfterWave = WaveNumber + Math.Max(0, (int)rules.VeteranWoundedRestWaves);
                    wounded.Add(d);
                }
                else
                {
                    StatsFor(d.Def).Killed++;
                    fallen.Add(d);
                }
            }
            foreach (var e in defenders) if (!e.Alive) LeaveHouse(e);
            defenders.RemoveAll(e => !e.Alive);
            attackers.RemoveAll(e => !e.Alive);
        }

        void Destroyed(Attacker a)
        {
            StatsFor(a.Def).Killed++;
            float value = float.IsNaN(a.Def.RewardValue) ? a.Def.ThreatValue : a.Def.RewardValue;
            if (!float.IsNaN(value) && value > 0f)
            {
                waveKills.TryGetValue(a.Def.Id, out var had);
                waveKills[a.Def.Id] = new KeyValuePair<int, float>(had.Key + 1, value);
                PayKillsNow();
            }
            bool loaded = a.Passengers > 0;
            bool dismounting = a.Dismounting;

            // Troops still inside die with the vehicle.
            if (loaded && units.TryGet(a.Def.CarriesUnit, out var p))
            {
                var ps = StatsFor(p);
                ps.Spawned += a.Passengers;
                ps.Killed += a.Passengers;   // no reward of their own: the carrier's threat_value counts them
            }
            a.Passengers = 0;

            // A carrier blowing up with troops inside or getting out kills attacking troops next to it.
            if (rules.DismountBlastKills && a.Def.BlastRadiusM > 0f && (loaded || dismounting))
            {
                float r2 = a.Def.BlastRadiusM * a.Def.BlastRadiusM;
                foreach (var o in attackers)
                {
                    if (!o.Alive || o.Class != UnitClass.Infantry) continue;
                    float dx = o.X - a.X, dy = o.Y - a.Y;
                    if (dx * dx + dy * dy > r2) continue;
                    o.Hp = 0f;
                    o.Alive = false;
                    float len = (float)Math.Sqrt(dx * dx + dy * dy);
                    AddDeath(o, DeathCause.Explosive, len > 1e-4f ? dx / len : 0f, len > 1e-4f ? dy / len : 0f,
                        DeathRegion.Body, a.X, a.Y, a.Def.BlastRadiusM, "vehicle");
                }
            }

            // A destroyed vehicle stays as a wreck: it hides, gives cover and blocks vehicles.
            if (a.Class == UnitClass.Vehicle && a.Def.WreckRadiusM > 0f && vision != null &&
                vision.Table.TryGet("wreck", out var wreck))
            {
                vision.PlaceObject(wreck, a.X, a.Y, a.Def.WreckRadiusM);
                grid.PlaceObject(wreck, a.X, a.Y, a.Def.WreckRadiusM);
            }
        }
    }
}
