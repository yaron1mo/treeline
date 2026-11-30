// Endless-wave balance model (issue #83, decided by Yaroslav 2026-11-30): one map (Forest belts), endless waves
// from the current wave generator (tools/balance/endless_waves.csv, waves past 20), base points per wave held,
// base nodes bought every 5 waves (unity/Assets/Data/meta_nodes.csv), the howitzer call from wave 1.
// Pure C# over Treeline.Sim, like the other tools: no Unity needed.
// Compile (Mono):  mcs -langversion:latest -nowarn:0649,0169,0414 -out:endless-model.exe unity/Assets/Scripts/Sim/*.cs tools/balance/Routes.cs tools/balance/EndlessModel.cs
// Run:     mono endless-model.exe <repo root> <runs.csv> <out prefix> [waves csv] [meta nodes csv] [model rules csv] [threads]
//   runs.csv: run_id,phase,strategy,seed,squad,node_order,fort
//     squad: defender ids joined by "|" (up to base_slots at the start, the rest are reserve and join when a
//            slot node is bought; recon drones are limited by base_recon_slots)
//     node_order: meta node ids joined by ">" (bought in this order when points and requires allow)
//     fort: how many trenches to dig at the start
//   Writes <out prefix>.runs.csv (one row per run) and <out prefix>.units.csv (per-run unit stats).
// Model parameters (points per wave, upgrade interval, the howitzer strike, ...) come from the model rules csv
// (tools/balance/endless_rules.csv), not from code. Units are read from units.csv (side=defence), so new
// defence units join without a code change.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Threading.Tasks;
using Treeline.Sim;

static class EndlessModel
{
    const float Dt = 0.05f;

    sealed class ModelRules
    {
        public int MaxWaves = 30;
        public int PointsPerWave = 1;
        public int UpgradeIntervalWaves = 5;
        public int BaseSlots = 6;
        public int BaseReconSlots = 1;
        public float WaveTimeCapS = 600f;
        public float HowitzerDamage = 150f;
        public float HowitzerRadiusM = 12f;
        public float HowitzerDelayS = 25f;
        public int HowitzerCooldownWaves = 1;
        public float RegenNoEnemyRadiusM = 60f;
        public float LineHealth = -1f;   // -1 = battle_rules.csv line_health
    }

    sealed class MetaNode
    {
        public string Id, Name, Branch, EffectType, ValueText;
        public int Tier;
        public float Cost;
        public List<string> Requires = new List<string>();
        public float Value;
    }

    sealed class RunSpec
    {
        public int RunId;
        public string Phase = "", Strategy = "";
        public int Seed;
        public List<string> Squad = new List<string>();
        public List<string> NodeOrder = new List<string>();
        public int Fort;
    }

    sealed class RunResult
    {
        public RunSpec Spec;
        public int LastWave;
        public int PointsLeft;
        public string NodesBought = "";
        public float CostSpent;
        public float LineDamage;
        public int DefendersLeft;
        public int HowitzerKills;
        public string Error = "";
        public Dictionary<string, UnitStats> Stats;
    }

    static string root;
    static ArmourTable armour;
    static ObstacleTable obstacles;
    static BattleRules rules;
    static WavePlan plan;
    static ModelRules mr;
    static Dictionary<string, MetaNode> nodeById;
    static Field field;
    static string fieldKey;
    static List<Routes.Lane> lanes;
    static List<string> defenceIds = new List<string>();

    static int Main(string[] args)
    {
        root = args.Length > 0 ? args[0] : ".";
        string runsPath = args[1];
        string outPrefix = args[2];
        string wavesFile = args.Length > 3 && args[3].Length > 0 ? args[3] : Path.Combine("tools", "balance", "endless_waves.csv");
        string nodesFile = args.Length > 4 && args[4].Length > 0 ? args[4] : Path.Combine("unity", "Assets", "Data", "meta_nodes.csv");
        string rulesFile = args.Length > 5 && args[5].Length > 0 ? args[5] : Path.Combine("tools", "balance", "endless_rules.csv");
        int threads = args.Length > 6 && args[6].Length > 0 ? int.Parse(args[6]) : 0;

        string data = Path.Combine(root, "unity", "Assets", "Data");
        var unitsBase = UnitTable.Parse(File.ReadAllText(Path.Combine(data, "units.csv")));
        foreach (var u in unitsBase.All) if (u.IsDefence) defenceIds.Add(u.Id);
        armour = ArmourTable.Parse(File.ReadAllText(Path.Combine(data, "armour.csv")));
        obstacles = ObstacleTable.Parse(File.ReadAllText(Path.Combine(data, "obstacles.csv")));
        rules = BattleRules.Parse(File.ReadAllText(Path.Combine(data, "battle_rules.csv")));
        plan = WavePlan.Parse(File.ReadAllText(Path.Combine(root, wavesFile)));
        mr = LoadRules(Path.Combine(root, rulesFile));
        nodeById = new Dictionary<string, MetaNode>(StringComparer.OrdinalIgnoreCase);
        foreach (var n in LoadNodes(Path.Combine(root, nodesFile))) nodeById[n.Id] = n;

        // One map for all runs: Forest belts. Warm the Routes caches single-threaded before the parallel runs.
        field = FieldParser.Parse(File.ReadAllText(Path.Combine(root, "unity", "Assets", "Resources", "Fields", "forest-belts.json")));
        fieldKey = field.Name;
        var warmGrid = new NavGrid(field, obstacles);
        var warmVision = new VisionMap(field, obstacles);
        lanes = Routes.Of(fieldKey, warmGrid, field.Height * 0.55f, field.Height * 0.9f);
        foreach (var id in defenceIds)
            Routes.TerrainSpots(fieldKey, field, warmVision, lanes, unitsBase.Get(id), field.Height * 0.55f, field.Height * 0.9f);

        var specs = LoadRuns(runsPath);
        var results = new RunResult[specs.Count];
        int dop = threads > 0 ? threads : Math.Max(1, Environment.ProcessorCount);
        Parallel.For(0, specs.Count, new ParallelOptions { MaxDegreeOfParallelism = dop }, i =>
        {
            try { results[i] = RunOne(specs[i]); }
            catch (Exception ex) { results[i] = new RunResult { Spec = specs[i], Error = ex.GetType().Name + ": " + ex.Message }; }
        });

        var runs = new StringBuilder("run_id,phase,strategy,seed,squad,node_order,fort,last_wave,points_left,nodes_bought,cost_spent,line_damage,defenders_left,howitzer_kills,error\n");
        var units = new StringBuilder("run_id,unit,spawned,killed,crossed,line_damage,damage_dealt,damage_taken,shots_fired,shots_hit\n");
        foreach (var r in results)
        {
            var s = r.Spec;
            runs.Append(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10:0},{11:0.#},{12},{13},{14}\n",
                s.RunId, s.Phase, s.Strategy, s.Seed, string.Join("|", s.Squad), string.Join(">", s.NodeOrder), s.Fort,
                r.LastWave, r.PointsLeft, r.NodesBought, r.CostSpent, r.LineDamage, r.DefendersLeft, r.HowitzerKills,
                r.Error.Replace(',', ';')));
            if (r.Stats != null)
                foreach (var kv in r.Stats)
                    units.Append(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2},{3},{4},{5:0.#},{6:0.#},{7:0.#},{8},{9}\n",
                        s.RunId, kv.Key, kv.Value.Spawned, kv.Value.Killed, kv.Value.Crossed, kv.Value.LineDamage,
                        kv.Value.DamageDealt, kv.Value.DamageTaken, kv.Value.ShotsFired, kv.Value.ShotsHit));
        }
        File.WriteAllText(outPrefix + ".runs.csv", runs.ToString());
        File.WriteAllText(outPrefix + ".units.csv", units.ToString());
        Console.WriteLine("runs=" + results.Length);
        return 0;
    }

    static ModelRules LoadRules(string path)
    {
        var m = new ModelRules();
        foreach (var line in File.ReadAllLines(path))
        {
            var c = line.Split(',');
            if (c.Length < 2 || c[0].Trim().Length == 0 || c[0].Trim() == "key") continue;
            string k = c[0].Trim(), v = c[1].Trim();
            switch (k)
            {
                case "max_waves": m.MaxWaves = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "points_per_wave": m.PointsPerWave = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "upgrade_interval_waves": m.UpgradeIntervalWaves = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "base_slots": m.BaseSlots = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "base_recon_slots": m.BaseReconSlots = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "wave_time_cap_s": m.WaveTimeCapS = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "howitzer_damage": m.HowitzerDamage = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "howitzer_radius_m": m.HowitzerRadiusM = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "howitzer_delay_s": m.HowitzerDelayS = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "howitzer_cooldown_waves": m.HowitzerCooldownWaves = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "regen_no_enemy_radius_m": m.RegenNoEnemyRadiusM = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "line_health": m.LineHealth = float.Parse(v, CultureInfo.InvariantCulture); break;
            }
        }
        return m;
    }

    static List<MetaNode> LoadNodes(string path)
    {
        var list = new List<MetaNode>();
        var rows = Csv.Parse(File.ReadAllText(path));
        var head = rows[0];
        int ci = Col(head, "id"), cn = Col(head, "name"), cb = Col(head, "branch"), ct = Col(head, "tier"),
            cr = Col(head, "requires"), cc = Col(head, "cost"), ce = Col(head, "effect_type"), cv = Col(head, "value");
        for (int i = 1; i < rows.Count; i++)
        {
            var r = rows[i];
            if (r.Length <= cv || r[ci].Trim().Length == 0) continue;
            var n = new MetaNode
            {
                Id = r[ci].Trim(),
                Name = cn < r.Length ? r[cn].Trim() : "",
                Branch = cb < r.Length ? r[cb].Trim() : "",
                Tier = int.Parse(r[ct].Trim(), CultureInfo.InvariantCulture),
                Cost = float.Parse(r[cc].Trim(), CultureInfo.InvariantCulture),
                EffectType = ce < r.Length ? r[ce].Trim() : "",
                ValueText = cv < r.Length ? r[cv].Trim() : "",
            };
            float fv;
            if (float.TryParse(n.ValueText, NumberStyles.Float, CultureInfo.InvariantCulture, out fv)) n.Value = fv;
            string req = cr < r.Length ? r[cr].Trim() : "";
            if (req.Length > 0) foreach (var p in req.Split('|')) if (p.Trim().Length > 0) n.Requires.Add(p.Trim());
            list.Add(n);
        }
        return list;
        int Col(string[] h, string name)
        {
            for (int i = 0; i < h.Length; i++) if (string.Equals(h[i].Trim(), name, StringComparison.OrdinalIgnoreCase)) return i;
            throw new FormatException(path + ": no column " + name);
        }
    }

    static List<RunSpec> LoadRuns(string path)
    {
        var list = new List<RunSpec>();
        var rows = Csv.Parse(File.ReadAllText(path));
        var head = rows[0];
        int cid = Col(head, "run_id"), cph = Col(head, "phase"), cst = Col(head, "strategy"), csd = Col(head, "seed"),
            csq = Col(head, "squad"), cno = Col(head, "node_order"), cf = Col(head, "fort");
        for (int i = 1; i < rows.Count; i++)
        {
            var r = rows[i];
            if (r.Length <= cf || r[cid].Trim().Length == 0) continue;
            var s = new RunSpec
            {
                RunId = int.Parse(r[cid].Trim(), CultureInfo.InvariantCulture),
                Phase = r[cph].Trim(),
                Strategy = r[cst].Trim(),
                Seed = int.Parse(r[csd].Trim(), CultureInfo.InvariantCulture),
                Fort = r[cf].Trim().Length > 0 ? int.Parse(r[cf].Trim(), CultureInfo.InvariantCulture) : 0,
            };
            foreach (var p in r[csq].Split('|')) if (p.Trim().Length > 0) s.Squad.Add(p.Trim());
            foreach (var p in r[cno].Split('>')) if (p.Trim().Length > 0) s.NodeOrder.Add(p.Trim());
            list.Add(s);
        }
        return list;
        int Col(string[] h, string name)
        {
            for (int i = 0; i < h.Length; i++) if (string.Equals(h[i].Trim(), name, StringComparison.OrdinalIgnoreCase)) return i;
            throw new FormatException(path + ": no column " + name);
        }
    }

    // ---- one endless run ---------------------------------------------------------------------

    static RunResult RunOne(RunSpec spec)
    {
        var res = new RunResult { Spec = spec };
        // Fresh unit table per run: base node effects mutate the defs, and runs run in parallel.
        var units = UnitTable.Parse(File.ReadAllText(Path.Combine(root, "unity", "Assets", "Data", "units.csv")));
        var grid = new NavGrid(field, obstacles);
        var vision = new VisionMap(field, obstacles);
        float squadCost = 0f;
        foreach (var id in spec.Squad) squadCost += units.Get(id).BuildCost;
        float trenchCost = vision.Table.TryGet("trench", out var tr) && tr.Buildable ? tr.BuildCost : 0f;
        float budget = squadCost + spec.Fort * trenchCost;
        var b = new Battle(grid, units, budget, vision, armour, mr.LineHealth, spec.Seed, rules);
        b.PlacementMinY = rules.PlacementZoneStart * field.Height;
        var rng = new Random(unchecked(spec.Seed * 100003 + spec.RunId));

        int slots = mr.BaseSlots, reconSlots = mr.BaseReconSlots;
        int placed = 0, reconPlaced = 0;

        // Fortifications first (trenches beside the lanes), then the squad in order while slots last.
        for (int i = 0; i < spec.Fort; i++)
            for (int tries = 0; tries < 20; tries++)
            {
                Routes.Near(lanes[rng.Next(lanes.Count)], rng, field.Width, field.Height * 0.55f, field.Height * 0.9f, out float x, out float y);
                if (b.TryDig(x, y, out _)) break;
            }
        foreach (var id in spec.Squad)
        {
            if (placed >= slots) break;
            if (id == "recon_drone" && reconPlaced >= reconSlots) continue;
            if (Place(b, units, vision, id, rng)) { placed++; if (id == "recon_drone") reconPlaced++; }
        }

        int points = 0, lastWave = 0, howitzerKills = 0, lastCallWave = 0;
        float regen = 0f;
        var owned = new List<string>();
        int maxWaves = Math.Min(mr.MaxWaves, plan.WaveCount);
        bool debug = Environment.GetEnvironmentVariable("ENDLESS_DEBUG") != null;
        for (int w = 1; w <= maxWaves; w++)
        {
            plan.Queue(b, w);
            b.StartRound();
            // The howitzer call is available from wave 1 (not a node): one strike per cooldown waves,
            // aimed at the attacker closest to the line.
            bool howitzerReady = w - lastCallWave >= mr.HowitzerCooldownWaves;
            float t0 = b.RoundTime;
            float nextDbg = t0 + 20f;
            while (b.Outcome == BattleOutcome.Ongoing && b.RoundTime - t0 < mr.WaveTimeCapS)
            {
                var sw = debug ? System.Diagnostics.Stopwatch.StartNew() : null;
                b.Step(Dt);
                if (debug && sw != null && sw.ElapsedMilliseconds > 50)
                    Console.Error.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "    SLOWSTEP run {0} w{1} t{2:0.##}: one Step took {3} ms, attackers {4}, pending {5}, defs {6}",
                        spec.RunId, w, b.RoundTime - t0, sw.ElapsedMilliseconds, b.Attackers.Count, b.Pending, b.Defenders.Count));
                if (debug && b.RoundTime >= nextDbg)
                {
                    nextDbg = b.RoundTime + 20f;
                    int aliveA = 0, stuckA = 0;
                    foreach (var a in b.Attackers) if (a.Alive) { aliveA++; if (a.Stuck) stuckA++; }
                    Console.Error.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "    run {0} w{1} t{2:0} wall{3}s: alive {4} stuck {5} pending {6} line {7:0.#} outcome {8}",
                        spec.RunId, w, b.RoundTime - t0, Environment.TickCount64 / 1000, aliveA, stuckA, b.Pending, b.LineDamage, b.Outcome));
                }
                if (howitzerReady && b.RoundTime - t0 >= mr.HowitzerDelayS)
                {
                    lastCallWave = w;
                    howitzerReady = false;
                    howitzerKills += HowitzerStrike(b);
                }
                if (regen > 0f) ApplyRegen(b, regen);
            }
            if (debug)
            {
                int crossed = 0, alive = 0;
                foreach (var kv in b.Stats) crossed += kv.Value.Crossed;
                foreach (var a in b.Attackers) if (a.Alive) alive++;
                Console.Error.WriteLine(string.Format(CultureInfo.InvariantCulture,
                    "  run {0} w{1}: {2} line {3:0.#} defenders {4} crossed {5} attackers_left {6} money {7:0}",
                    spec.RunId, w, b.Outcome, b.LineDamage, b.Defenders.Count, crossed, alive, b.Budget));
            }
            if (b.Outcome == BattleOutcome.Lost) break;
            lastWave = w;
            points += mr.PointsPerWave;
            if (w % mr.UpgradeIntervalWaves == 0)
            {
                points = BuyNodes(b, units, spec.NodeOrder, points, owned, ref slots, ref reconSlots, ref regen);
                // Reserve units join when a slot node was bought (skip reserve units the slot rules exclude).
                for (int i = placed; i < spec.Squad.Count && placed < slots; i++)
                {
                    var id = spec.Squad[i];
                    if (id == "recon_drone" && reconPlaced >= reconSlots) continue;
                    if (!Place(b, units, vision, id, rng)) continue;
                    placed++;
                    if (id == "recon_drone") reconPlaced++;
                }
            }
            if (!b.BackToPreparation()) break;
        }

        res.LastWave = lastWave;
        res.PointsLeft = points;
        res.NodesBought = string.Join("|", owned);
        foreach (var id in owned) res.CostSpent += nodeById[id].Cost;
        res.LineDamage = b.LineDamage;
        res.DefendersLeft = b.Defenders.Count;
        res.HowitzerKills = howitzerKills;
        res.Stats = new Dictionary<string, UnitStats>(b.Stats);
        return res;
    }

    // One howitzer shell on the attacker closest to the line: explosive damage in a radius, armour applies.
    static int HowitzerStrike(Battle b)
    {
        Attacker best = null;
        foreach (var a in b.Attackers) if (a.Alive && (best == null || a.Y > best.Y)) best = a;
        if (best == null) return 0;
        int kills = 0;
        foreach (var a in b.Attackers)
        {
            if (!a.Alive) continue;
            float dx = a.X - best.X, dy = a.Y - best.Y;
            float d = (float)Math.Sqrt(dx * dx + dy * dy);
            if (d > mr.HowitzerRadiusM) continue;
            float dmg = mr.HowitzerDamage * Battle.BlastFalloff(d, mr.HowitzerRadiusM) * armour.Factor("explosive", a.Def.Armour);
            a.Hp -= dmg;
            if (a.Hp <= 0f) { a.Alive = false; kills++; }
        }
        return kills;
    }

    static void ApplyRegen(Battle b, float rate)
    {
        float r2 = mr.RegenNoEnemyRadiusM * mr.RegenNoEnemyRadiusM;
        foreach (var d in b.Defenders)
        {
            if (!d.Alive || d.Def.Type == "aviation") continue;
            bool enemyNear = false;
            foreach (var a in b.Attackers)
            {
                if (!a.Alive) continue;
                float dx = a.X - d.X, dy = a.Y - d.Y;
                if (dx * dx + dy * dy <= r2) { enemyNear = true; break; }
            }
            if (!enemyNear) d.Hp = Math.Min(d.Def.Hp, d.Hp + rate * Dt);
        }
    }

    // Buy base nodes in the strategy's order while points and requires allow; apply the effects at once.
    static int BuyNodes(Battle b, UnitTable units, List<string> order, int points, List<string> owned,
        ref int slots, ref int reconSlots, ref float regen)
    {
        bool changed = true;
        int passes = 0;
        while (changed && passes++ < 12)
        {
            changed = false;
            foreach (var id in order)
            {
                MetaNode n;
                if (!nodeById.TryGetValue(id, out n) || owned.Contains(n.Id)) continue;
                bool ok = true;
                foreach (var r in n.Requires) if (!owned.Contains(r)) { ok = false; break; }
                if (!ok || points < (int)n.Cost) continue;
                points -= (int)n.Cost;
                owned.Add(n.Id);
                changed = true;
                ApplyNode(b, units, n, ref slots, ref reconSlots, ref regen);
            }
        }
        return points;
    }

    static void ApplyNode(Battle b, UnitTable units, MetaNode n, ref int slots, ref int reconSlots, ref float regen)
    {
        switch (n.EffectType)
        {
            case "squad_slot":
                slots += (int)n.Value;
                break;
            case "recon_slot":
                reconSlots += (int)n.Value;
                break;
            case "hp_mult":
                foreach (var u in units.All)
                    if (u.IsDefence && u.Type != "aviation") u.Hp *= n.Value;
                foreach (var d in b.Defenders) if (d.Alive && d.Def.Type != "aviation") d.Hp *= n.Value;
                break;
            case "accuracy_mult":
                foreach (var u in units.All)
                    if (u.IsDefence && u.Type != "aviation") u.Accuracy = Math.Min(1f, u.Accuracy * n.Value);
                break;
            case "damage_mult":
                foreach (var u in units.All)
                    if (u.IsDefence && u.Type != "aviation") u.Damage *= n.Value;
                break;
            case "regen":
                regen = Math.Max(regen, n.Value);
                break;
            case "recon_sight_mult":
                foreach (var u in units.All)
                    if (u.IsDefence && u.Id == "recon_drone") { u.SightRangeM *= n.Value; u.DroneSightRangeM *= n.Value; }
                break;
            case "drone_ammo":
                foreach (var u in units.All)
                    if (u.IsDefence && u.DroneAmmo > 0) u.DroneAmmo += (int)n.Value;
                break;
            case "fpv_cost_mult":
                foreach (var u in units.All)
                    if (u.IsDefence && u.Behaviour == "fpv_launcher") u.BuildCost *= n.Value;
                break;
            case "fpv_damage_mult":
                foreach (var u in units.All)
                    if (u.IsDefence && u.Behaviour == "fpv_launcher") u.Damage *= n.Value;
                break;
            default:
                // unlock / info / support nodes: no effect in the Sim yet (unit path steps, EW, the other
                // support calls and the info UI are not in the Sim); bought and recorded, measured as no-ops.
                break;
        }
    }

    // Terrain spots (houses, hill tops) first when they suit the type, then points beside the lanes.
    static bool Place(Battle b, UnitTable units, VisionMap vision, string id, Random rng)
    {
        if (b.Budget < b.CostOf(id)) return false;
        var def = units.Get(id);
        var spots = Routes.TerrainSpots(fieldKey, field, vision, lanes, def, field.Height * 0.55f, field.Height * 0.9f);
        foreach (var s in spots)
        {
            if (s.Score <= Routes.LaneScore) break;
            if (s.House >= 0 && b.HouseOccupant(s.House) >= 0) continue;
            if (b.TryPlace(id, s.X, s.Y, out _, out _)) return true;
        }
        for (int tries = 0; tries < 20; tries++)
        {
            Routes.Near(lanes[rng.Next(lanes.Count)], rng, field.Width, field.Height * 0.55f, field.Height * 0.9f, out float x, out float y);
            if (b.TryPlace(id, x, y, out _, out _)) return true;
        }
        return false;
    }
}
