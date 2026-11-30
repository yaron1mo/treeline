// Endless-wave balance model (issue #83, decided by Yaroslav 2026-11-30): one map (Forest belts), endless waves
// from the current wave generator (tools/balance/endless_waves.csv, waves past 20), base points per wave held,
// base nodes bought every 5 waves from unity/Assets/Data/meta_nodes.csv through the Sim's MetaTree (#84/#85),
// the howitzer support call from wave 1 (issue #83 rule 6: not a node). Pure C# over Treeline.Sim, like the other
// tools: no Unity needed.
// Compile (Mono):  mcs -langversion:latest -nowarn:0649,0169,0414 -out:endless-model.exe unity/Assets/Scripts/Sim/*.cs tools/balance/Routes.cs tools/balance/EndlessModel.cs
// Run:     mono endless-model.exe <repo root> <runs.csv> <out prefix> [waves csv] [meta nodes csv] [model rules csv] [threads]
//   runs.csv: run_id,phase,strategy,seed,squad,node_order,fort
//     squad: defender ids joined by "|" (up to base_slots at the start, the rest are reserve and join when a
//            slot node is bought and the unit is unlocked by a bought node; recon drones are limited by the
//            recon slots; support calls such as the howitzer are never in a squad)
//     node_order: meta node ids joined by ">" (bought in this order when points and requires allow)
//     fort: how many engineering structures (trench, wire, hedgehog, in this order) to build at the start
//   Writes <out prefix>.runs.csv (one row per run) and <out prefix>.units.csv (per-run unit stats).
// Model parameters (points per wave, upgrade interval, the wave cap, ...) come from the model rules csv
// (tools/balance/endless_rules.csv), not from code. Units, obstacles and meta nodes are read from the data
// (unity/Assets/Data), so new units and nodes join without a code change.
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

    // Engineering structures built by the "fort" runs, in this order (obstacles.csv buildable rows).
    static readonly string[] FortCycle = { "trench", "wire", "hedgehog" };

    sealed class ModelRules
    {
        public int MaxWaves = 30;
        public int PointsPerWave = 1;
        public int UpgradeIntervalWaves = 5;
        public int BaseSlots = 6;
        public int BaseReconSlots = 1;
        public float WaveTimeCapS = 240f;
        public int HowitzerFromWave = 1;   // issue #83 rule 6: the support call is available from wave 1
        public float LineHealth = -1f;     // -1 = battle_rules.csv line_health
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
        public float HowitzerDamage;
        public string Error = "";
        public Dictionary<string, UnitStats> Stats;
    }

    static string root;
    static ArmourTable armour;
    static ObstacleTable obstacles;
    static BattleRules rules;
    static WavePlan plan;
    static ModelRules mr;
    static MetaTree tree;
    static Field field;
    static string fieldKey;
    static List<Routes.Lane> lanes;
    static List<string> defenceIds = new List<string>();   // placeable defenders (no support calls)
    static string supportCallId;                           // the howitzer row, from the data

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
        foreach (var u in unitsBase.All)
        {
            if (!u.IsDefence) continue;
            if (u.IsSupportCall) supportCallId = u.Id;   // the howitzer call row
            else defenceIds.Add(u.Id);
        }
        armour = ArmourTable.Parse(File.ReadAllText(Path.Combine(data, "armour.csv")));
        obstacles = ObstacleTable.Parse(File.ReadAllText(Path.Combine(data, "obstacles.csv")));
        rules = BattleRules.Parse(File.ReadAllText(Path.Combine(data, "battle_rules.csv")));
        plan = WavePlan.Parse(File.ReadAllText(Path.Combine(root, wavesFile)));
        mr = LoadRules(Path.Combine(root, rulesFile));
        tree = MetaTree.Parse(File.ReadAllText(Path.Combine(root, nodesFile)));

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

        var runs = new StringBuilder("run_id,phase,strategy,seed,squad,node_order,fort,last_wave,points_left,nodes_bought,cost_spent,line_damage,defenders_left,howitzer_damage,error\n");
        var units = new StringBuilder("run_id,unit,spawned,killed,crossed,line_damage,damage_dealt,damage_taken,shots_fired,shots_hit\n");
        foreach (var r in results)
        {
            var s = r.Spec;
            runs.Append(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10:0},{11:0.#},{12},{13},{14:0.#}\n",
                s.RunId, s.Phase, s.Strategy, s.Seed, string.Join("|", s.Squad), string.Join(">", s.NodeOrder), s.Fort,
                r.LastWave, r.PointsLeft, r.NodesBought, r.CostSpent, r.LineDamage, r.DefendersLeft, r.HowitzerDamage,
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
                case "howitzer_from_wave": m.HowitzerFromWave = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "line_health": m.LineHealth = float.Parse(v, CultureInfo.InvariantCulture); break;
            }
        }
        return m;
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
        // Pristine table for MetaTree.Apply (it never changes the table it is given); the live copy goes to
        // the Battle, and bought node effects are synced into it, so live defenders see them. Runs are parallel.
        var unitsBase = UnitTable.Parse(File.ReadAllText(Path.Combine(root, "unity", "Assets", "Data", "units.csv")));
        var units = unitsBase.Copy();
        var grid = new NavGrid(field, obstacles);
        var vision = new VisionMap(field, obstacles);
        float squadCost = 0f;
        foreach (var id in spec.Squad) if (units.TryGet(id, out var sd)) squadCost += sd.BuildCost;
        float fortCost = 0f;
        for (int i = 0; i < spec.Fort; i++)
        {
            string ob = FortCycle[i % FortCycle.Length];
            float c = vision.Table.TryGet(ob, out var o) && o.Buildable ? o.BuildCost : 0f;
            fortCost += c;
        }
        var b = new Battle(grid, units, squadCost + fortCost, vision, armour, mr.LineHealth, spec.Seed, rules);
        b.PlacementMinY = rules.PlacementZoneStart * field.Height;
        var rng = new Random(unchecked(spec.Seed * 100003 + spec.RunId));

        int slots = mr.BaseSlots, reconSlots = mr.BaseReconSlots;
        int placed = 0, reconPlaced = 0;
        var owned = new List<string>();
        var meta = tree.Apply(unitsBase, owned);   // nothing bought yet: all unlock targets are locked

        // Fortifications first (trenches, wire, hedgehogs beside the lanes), then the squad in order while
        // slots and unlocks allow; the rest is reserve and joins at the upgrade waves.
        for (int i = 0; i < spec.Fort; i++)
            for (int tries = 0; tries < 20; tries++)
            {
                Routes.Near(lanes[rng.Next(lanes.Count)], rng, field.Width, field.Height * 0.55f, field.Height * 0.9f, out float fx, out float fy);
                if (b.TryBuild(FortCycle[i % FortCycle.Length], fx, fy, out _)) break;
            }
        foreach (var id in spec.Squad)
        {
            if (placed >= slots) break;
            if (id == "recon_drone" && reconPlaced >= reconSlots) continue;
            if (!meta.IsAvailable(id)) continue;   // locked until a bought node opens it
            if (Place(b, units, vision, id, rng)) { placed++; if (id == "recon_drone") reconPlaced++; }
        }

        int points = 0, lastWave = 0;
        float howitzerDamage = 0f;
        int maxWaves = Math.Min(mr.MaxWaves, plan.WaveCount);
        for (int w = 1; w <= maxWaves; w++)
        {
            plan.Queue(b, w);
            b.StartRound();
            // The support call (the howitzer) is available from mr.HowitzerFromWave (issue #83: wave 1, not a
            // node): call when the data cooldown is over, aimed at the attacker closest to the line.
            bool canCall = w >= mr.HowitzerFromWave && supportCallId != null;
            float t0 = b.RoundTime;
            while (b.Outcome == BattleOutcome.Ongoing && b.RoundTime - t0 < mr.WaveTimeCapS)
            {
                b.Step(Dt);
                if (canCall && b.SupportCooldownLeft(supportCallId) <= 0f)
                {
                    Attacker closest = null;
                    foreach (var a in b.Attackers) if (a.Alive && (closest == null || a.Y > closest.Y)) closest = a;
                    if (closest != null) b.TryCallSupport(supportCallId, closest.X, closest.Y, out _);
                }
            }
            if (b.Outcome != BattleOutcome.Won) break;   // lost, or the cap cut the wave with attackers left
            lastWave = w;
            points += mr.PointsPerWave;
            if (w % mr.UpgradeIntervalWaves == 0)
            {
                points = BuyNodes(spec.NodeOrder, points, owned);
                meta = tree.Apply(unitsBase, owned);
                SyncStats(units, meta.Units);
                slots = mr.BaseSlots + meta.Slots("squad");
                reconSlots = mr.BaseReconSlots + meta.Slots("recon");
                // Reserve units join when a slot node was bought and the unit is unlocked.
                for (int i = placed; i < spec.Squad.Count && placed < slots; i++)
                {
                    var id = spec.Squad[i];
                    if (id == "recon_drone" && reconPlaced >= reconSlots) continue;
                    if (!meta.IsAvailable(id)) continue;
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
        foreach (var id in owned) if (tree.TryGet(id, out var n)) res.CostSpent += n.Cost;
        res.LineDamage = b.LineDamage;
        res.DefendersLeft = b.Defenders.Count;
        UnitStats hs;
        if (supportCallId != null && b.Stats.TryGetValue(supportCallId, out hs)) howitzerDamage = hs.DamageDealt;
        res.HowitzerDamage = howitzerDamage;
        res.Stats = new Dictionary<string, UnitStats>(b.Stats);
        return res;
    }

    // Copy the stats a meta node may change from the MetaTree result into the live table (the Battle and its
    // defenders hold the live rows). MetaTree.Stats: hp, damage, accuracy, range_m, sight_range_m, build_cost,
    // drone_ammo, attack_speed.
    static void SyncStats(UnitTable live, UnitTable withEffects)
    {
        foreach (var u in live.All)
        {
            if (!withEffects.TryGet(u.Id, out var c)) continue;
            u.Hp = c.Hp; u.Damage = c.Damage; u.Accuracy = c.Accuracy; u.RangeM = c.RangeM;
            u.SightRangeM = c.SightRangeM; u.BuildCost = c.BuildCost; u.DroneAmmo = c.DroneAmmo; u.AttackSpeed = c.AttackSpeed;
        }
    }

    // Buy base nodes in the strategy's order while points and requires allow (MetaTree.CanBuy): if the bot has
    // enough points for 3 nodes, it buys 3. Returns the points left.
    static int BuyNodes(List<string> order, int points, List<string> owned)
    {
        bool changed = true;
        int passes = 0;
        while (changed && passes++ < 12)
        {
            changed = false;
            foreach (var id in order)
            {
                if (!tree.TryGet(id, out var n) || owned.Contains(n.Id)) continue;
                if (!tree.CanBuy(n.Id, owned) || points < n.Cost) continue;
                points -= n.Cost;
                owned.Add(n.Id);
                changed = true;
            }
        }
        return points;
    }

    // Terrain spots (houses, hill tops) first when they suit the type, then points beside the lanes.
    static bool Place(Battle b, UnitTable units, VisionMap vision, string id, Random rng)
    {
        if (!units.TryGet(id, out var def) || def.IsSupportCall) return false;
        if (b.Budget < b.CostOf(id)) return false;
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
