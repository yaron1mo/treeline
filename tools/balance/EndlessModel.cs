// Endless-wave balance model (issue #83, decided by Yaroslav 2026-11-30): one map (Forest belts), endless waves
// from the current wave generator (tools/balance/endless_waves.csv, past wave 20, slow ramp from endless_rules.csv
// unlock=), base points per wave held, base nodes bought every 5 waves from unity/Assets/Data/meta_nodes.csv
// through the Sim's MetaTree (#84/#85), the howitzer support call from wave 1 (issue #83 rule 6: not a node).
// Yaroslav 2026-11-30: start from zero (no node bought at the start; 4 slots with the base units only), the battle
// economy of #88 (start_budget, Battle.PayWave after every held wave, the WaveShop bot buys slot types and upgrades
// along requires paths between waves with money, veterans), engineering structures in every strategy. Pure C#
// over Treeline.Sim, like the other tools: no Unity needed.
// Compile (Mono):  mcs -langversion:latest -nowarn:0649,0169,0414 -out:endless-model.exe unity/Assets/Scripts/Sim/*.cs tools/balance/Routes.cs tools/balance/WaveShop.cs tools/balance/EndlessModel.cs
// Run:     mono endless-model.exe <repo root> <runs.csv> <out prefix> [waves csv] [meta nodes csv] [model rules csv] [threads]
//   runs.csv: run_id,phase,strategy,seed,squad,node_order,fort
//     squad: defender ids joined by "|" (base units first; the rest are reserve and join when a slot node is bought
//            and the unit's unlock node is bought, or it is reached by an upgrade path; recon drones are limited by
//            the recon slots; support calls such as the howitzer are never in a squad)
//     node_order: meta node ids joined by ">" (bought in this order when points and requires allow)
//     fort: how many engineering structures (trench, wire, hedgehog, in this order) to build, topped up between waves
//   Writes <out prefix>.runs.csv (one row per run; nodes_bought and upgrades carry the wave: "id@wave|...") and
//   <out prefix>.units.csv (per-run unit stats).
// Model parameters (points per wave, upgrade interval, base units, the wave cap, ...) come from the model rules csv
// (tools/balance/endless_rules.csv), not from code. Units, obstacles and meta nodes are read from the data
// (unity/Assets/Data), so new units and nodes join without a code change.
// Issue #148: strategy "smart" - a bot that uses the units its nodes open (threat-based slot picks and upgrade
// paths), reads the next wave only when it owns a Radio intercepts node (i1/i2/i3), else reacts to the last wave;
// every wave's game time (first spawn to the last attacker dead or through) is logged to <out>.wave_times.csv
// and the run total to runs.csv game_time_s.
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
        public int PointsIntervalWaves = 1;  // #121: >1 = award points_per_wave only every that many held waves (+1 every 5 waves)
        public int UpgradeIntervalWaves = 5;
        public int BaseSlots = 4;
        public int BaseReconSlots = 1;
        public float WaveTimeCapS = 240f;
        public int HowitzerFromWave = 1;   // issue #83 rule 6: the support call is available from wave 1
        public float LineHealth = -1f;     // -1 = battle_rules.csv line_health
        public bool Economy;               // #88: start_budget, PayWave, WaveShop between waves
        public float EconomyWaveIncome = -1f;  // #88: -1 = battle_rules.csv wave_income
        public string Paths = "";          // #88: preferred next steps, "|"-joined
        public bool UpgradeFirst;
        public readonly List<string> BaseUnits = new List<string>();   // start from zero (Yaroslav 2026-11-30)
        public bool StarEconomy;                 // issue #140: stars at each checkpoint by the line damage of the window, not points per wave
        public float StarTestMult = 1f;          // issue #140: test multiplier on the stars (star_test_mult)
        public string NodeCostFormula = "";      // issue #140: "2*row-1" = cost from the row, the cost column is ignored
        public float HowitzerDamageMult = 1f;    // issue #140 test variant: model override of the support call damage (units.csv unchanged)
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
        public string NodesBought = "";    // "id@wave|id@wave"
        public float CostSpent;
        public float LineDamage;
        public int DefendersLeft;
        public float HowitzerDamage;
        public string Error = "";
        public float Earned;
        public int StarsEarned;
        public int Bought, Upgraded, Veterans, Wounded, Fallen;
        public string Upgrades = "";       // "unit@wave|unit@wave"
        public float GameTimeS;            // issue #148: sum of the wave durations (first spawn to the wave decided)
        public readonly List<string> WaveTimeRows = new List<string>();   // issue #148: one row per wave fought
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
    static HashSet<string> baseUnits;                      // start-from-zero base units (rules csv)
    static HashSet<string> unlockTargets;                  // units some meta node opens (MetaTree locks them at start)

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
        if (mr.Economy && mr.EconomyWaveIncome >= 0f) rules.WaveIncome = mr.EconomyWaveIncome;
        tree = MetaTree.Parse(File.ReadAllText(Path.Combine(root, nodesFile)));
        baseUnits = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var id in mr.BaseUnits) baseUnits.Add(id);
        unlockTargets = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (var n in tree.All)
            foreach (var e in n.Effects)
                if (e.Kind == "unlock") foreach (var t in e.Targets) unlockTargets.Add(t);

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

        var runs = new StringBuilder("run_id,phase,strategy,seed,squad,node_order,fort,last_wave,points_left,nodes_bought,cost_spent,line_damage,defenders_left,howitzer_damage,error,earned,stars_earned,bought,upgraded,veterans,wounded,fallen,upgrades,game_time_s\n");
        var units = new StringBuilder("run_id,unit,spawned,killed,crossed,line_damage,damage_dealt,damage_taken,shots_fired,shots_hit\n");
        var wtimes = new StringBuilder("run_id,wave,first_spawn_s,end_s,duration_s,spawned,killed,crossed,line_damage\n");
        foreach (var r in results)
        {
            var s = r.Spec;
            runs.Append(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2},{3},{4},{5},{6},{7},{8},{9},{10:0},{11:0.#},{12},{13},{14:0.#},{15},{16},{17},{18},{19},{20},{21},{22},{23:0.##}\n",
                s.RunId, s.Phase, s.Strategy, s.Seed, string.Join("|", s.Squad), string.Join(">", s.NodeOrder), s.Fort,
                r.LastWave, r.PointsLeft, r.NodesBought, r.CostSpent, r.LineDamage, r.DefendersLeft, r.HowitzerDamage,
                r.Error.Replace(',', ';'), r.Earned, r.StarsEarned, r.Bought, r.Upgraded, r.Veterans, r.Wounded, r.Fallen, r.Upgrades.Replace(',', ';'),
                r.GameTimeS));
            if (r.Stats != null)
                foreach (var kv in r.Stats)
                    units.Append(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2},{3},{4},{5:0.#},{6:0.#},{7:0.#},{8},{9}\n",
                        s.RunId, kv.Key, kv.Value.Spawned, kv.Value.Killed, kv.Value.Crossed, kv.Value.LineDamage,
                        kv.Value.DamageDealt, kv.Value.DamageTaken, kv.Value.ShotsFired, kv.Value.ShotsHit));
            foreach (var row in r.WaveTimeRows) wtimes.Append(row).Append('\n');
        }
        File.WriteAllText(outPrefix + ".runs.csv", runs.ToString());
        File.WriteAllText(outPrefix + ".units.csv", units.ToString());
        File.WriteAllText(outPrefix + ".wave_times.csv", wtimes.ToString());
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
            string k = c[0].Trim(), v = c[1].Trim().Trim('"');
            switch (k)
            {
                case "max_waves": m.MaxWaves = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "points_per_wave": m.PointsPerWave = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "points_interval_waves": m.PointsIntervalWaves = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "upgrade_interval_waves": m.UpgradeIntervalWaves = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "base_slots": m.BaseSlots = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "base_recon_slots": m.BaseReconSlots = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "wave_time_cap_s": m.WaveTimeCapS = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "howitzer_from_wave": m.HowitzerFromWave = int.Parse(v, CultureInfo.InvariantCulture); break;
                case "line_health": m.LineHealth = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "economy": m.Economy = v == "1" || v.Equals("true", StringComparison.OrdinalIgnoreCase); break;
                case "economy_wave_income": m.EconomyWaveIncome = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "paths": m.Paths = v; break;
                case "upgrade_first": m.UpgradeFirst = v == "1" || v.Equals("true", StringComparison.OrdinalIgnoreCase); break;
                case "star_economy": m.StarEconomy = v == "1" || v.Equals("true", StringComparison.OrdinalIgnoreCase); break;
                case "star_test_mult": m.StarTestMult = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "node_cost_formula": m.NodeCostFormula = v; break;
                case "howitzer_damage_mult": m.HowitzerDamageMult = float.Parse(v, CultureInfo.InvariantCulture); break;
                case "base_units":
                    foreach (var p in v.Split('|')) if (p.Trim().Length > 0) m.BaseUnits.Add(p.Trim());
                    break;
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

    // Start from zero (Yaroslav 2026-11-30): a base unit is placeable from wave 1; every other defender needs its
    // unlock node bought (MetaTree), so units with no unlock node and no base status are never placed by the bot.
    static bool Placeable(string id, MetaResult meta) =>
        baseUnits.Contains(id) || (unlockTargets.Contains(id) && meta.IsAvailable(id));

    static RunResult RunOne(RunSpec spec)
    {
        var res = new RunResult { Spec = spec };
        // Pristine table for MetaTree.Apply (it never changes the table it is given); the live copy goes to the
        // Battle, and bought node effects are synced into it, so live defenders see them. Runs are parallel.
        var unitsBase = UnitTable.Parse(File.ReadAllText(Path.Combine(root, "unity", "Assets", "Data", "units.csv")));
        // Issue #140 test variant: a model-side damage override of the support call (the howitzer).
        // units.csv itself is never changed.
        if (mr.HowitzerDamageMult != 1f && supportCallId != null && unitsBase.TryGet(supportCallId, out var hsRow))
            hsRow.Damage *= mr.HowitzerDamageMult;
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
        // Economy on (#88): the run starts with start_budget and pays for everything (TryPlace, TryBuild, TryUpgrade
        // all take from Budget). Economy off: the harness pre-pays the squad and the fortifications (old behaviour).
        // Issue #121 rule 1: the start roster (base_units: rifle_squad, grenadier, mortar, recon_drone) is placed
        // before wave 1 for free (the game gives the 4 start units in level 1), so its build cost is added on top.
        float startFree = 0f;
        if (mr.Economy)
            foreach (var id in mr.BaseUnits)
                if (units.TryGet(id, out var bu) && !bu.IsSupportCall) startFree += bu.BuildCost;
        float budget = mr.Economy ? rules.StartBudget + startFree : squadCost + fortCost;
        var b = new Battle(grid, units, budget, vision, armour, mr.LineHealth, spec.Seed, rules);
        b.PlacementMinY = rules.PlacementZoneStart * field.Height;
        var rng = new Random(unchecked(spec.Seed * 100003 + spec.RunId));

        int slots = mr.BaseSlots, reconSlots = mr.BaseReconSlots;
        var owned = new List<string>();
        var nodeWave = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
        var meta = tree.Apply(unitsBase, owned);   // nothing bought yet: all unlock targets are locked

        // Engineering structures first (trenches, wire, hedgehogs beside the lanes) - every strategy places them
        // (Yaroslav 2026-11-30) - then the squad through the WaveShop with the money it has.
        BuildFort(b, rng, spec.Fort);
        WaveShop shop = null;
        if (mr.Economy)
        {
            shop = new WaveShop(units, spec.Squad, id => Place(b, units, vision, id, rng, meta))
            {
                Slots = slots,
                ReconSlots = reconSlots,
                UpgradeFirst = mr.UpgradeFirst,
                AnyPath = false,   // upgrade only to steps a bought unlock node opened (never bypass the meta tree)
            };
            SyncShop(shop, spec, meta, owned, 0, units);
            shop.Spend(b);
        }
        else
        {
            int placed = 0, reconPlaced = 0;
            foreach (var id in spec.Squad)
            {
                if (placed >= slots) break;
                if (id == "recon_drone" && reconPlaced >= reconSlots) continue;
                if (!Placeable(id, meta)) continue;
                if (Place(b, units, vision, id, rng, meta)) { placed++; if (id == "recon_drone") reconPlaced++; }
            }
        }

        int points = 0, lastWave = 0;
        float checkpointDamage = 0f;   // issue #140: line damage at the last star checkpoint (start of the window)
        float howitzerDamage = 0f;
        var upgrades = new List<string>();
        int maxWaves = Math.Min(mr.MaxWaves, plan.WaveCount);
        for (int w = 1; w <= maxWaves; w++)
        {
            plan.Queue(b, w);
            b.StartRound();
            // The support call (the howitzer) is available from mr.HowitzerFromWave (issue #83 rule 6 was "wave 1,
            // not a node"; issue #121 rule 1: everything else comes through nodes, so the call needs its unlock
            // node i4 bought): call when the cooldown is over, aimed at the attacker closest to the line.
            bool canCall = w >= mr.HowitzerFromWave && supportCallId != null && meta.IsAvailable(supportCallId);
            float t0 = b.RoundTime;
            // Issue #148: game time of the wave, from the first attacker spawned to the wave decided.
            Totals(b, out int s0, out int k0, out int c0);
            float ld0 = b.LineDamage, firstSpawn = -1f;
            while (b.Outcome == BattleOutcome.Ongoing && b.RoundTime - t0 < mr.WaveTimeCapS)
            {
                b.Step(Dt);
                if (firstSpawn < 0f && b.Attackers.Count > 0) firstSpawn = b.RoundTime;
                if (canCall && b.SupportCooldownLeft(supportCallId) <= 0f)
                {
                    Attacker closest = null;
                    foreach (var a in b.Attackers) if (a.Alive && (closest == null || a.Y > closest.Y)) closest = a;
                    if (closest != null) b.TryCallSupport(supportCallId, closest.X, closest.Y, out _);
                }
            }
            float endT = b.RoundTime;
            Totals(b, out int s1, out int k1, out int c1);
            float waveDur = endT - (firstSpawn >= 0f ? firstSpawn : t0);
            res.GameTimeS += waveDur;
            res.WaveTimeRows.Add(string.Format(CultureInfo.InvariantCulture, "{0},{1},{2:0.##},{3:0.##},{4:0.##},{5},{6},{7},{8:0.#}",
                spec.RunId, w, firstSpawn >= 0f ? firstSpawn - t0 : -1f, endT - t0, waveDur, s1 - s0, k1 - k0, c1 - c0, b.LineDamage - ld0));
            if (b.Outcome != BattleOutcome.Won) break;   // lost, or the cap cut the wave with attackers left
            lastWave = w;
            if (mr.Economy) res.Earned += b.PayWave();   // #88: kill rewards + wave income, XP for the field
            // Points: #83 awards points_per_wave per held wave; points_interval_waves > 1 awards the same amount
            // only every that many held waves (issue #121 rule 2: +1 point every 5 waves).
            // Issue #140 star economy (replaces the points rule): at every upgrade_interval_waves checkpoint the
            // player earns stars by the line health lost in the checkpoint window, as a share of line_health
            // (Yaroslav's table, correction 2026-12-03 14:23): 0 -> 10, <=5% -> 8, <=10% -> 6, <=20% -> 4,
            // <=50% -> 2, >50% -> 0; and 0 when the line has under 50% of its health left. The test multiplier
            // star_test_mult pays the stars star_test_mult times (the x1 real-game pace is star_test_mult 1).
            if (mr.StarEconomy)
            {
                if (w % mr.UpgradeIntervalWaves == 0)
                {
                    float lost = b.LineDamage - checkpointDamage;
                    float share = b.LineHealth > 0f ? lost / b.LineHealth : 1f;
                    int stars = share <= 0f ? 10 : share <= 0.05f ? 8 : share <= 0.10f ? 6 : share <= 0.20f ? 4 : share <= 0.50f ? 2 : 0;
                    if (b.LineDamage > 0.5f * b.LineHealth) stars = 0;
                    res.StarsEarned += stars;
                    points += (int)Math.Round(stars * mr.StarTestMult);
                    checkpointDamage = b.LineDamage;
                }
            }
            else if (mr.PointsIntervalWaves <= 1 || w % mr.PointsIntervalWaves == 0) points += mr.PointsPerWave;
            if (w % mr.UpgradeIntervalWaves == 0)
            {
                points = BuyNodes(spec.NodeOrder, points, owned, w, nodeWave);
                meta = tree.Apply(unitsBase, owned);
                SyncStats(units, meta.Units);
                slots = mr.BaseSlots + meta.Slots("squad");
                reconSlots = mr.BaseReconSlots + meta.Slots("recon");
                if (shop != null) SyncShop(shop, spec, meta, owned, w, units);
            }
            if (!b.BackToPreparation()) break;
            if (shop != null)
            {
                shop.Slots = slots;
                shop.ReconSlots = reconSlots;
                SyncShop(shop, spec, meta, owned, w, units);   // issue #148: the smart bot re-reads the threat every wave
                // remember which type each defender was, to log the wave of every upgrade
                var before = new Dictionary<int, string>();
                foreach (var d in b.Defenders) before[d.Id] = d.Def.Id;
                shop.Spend(b);   // refill lost units, fill new slots, upgrade along the opened paths
                foreach (var d in b.Defenders)
                    if (before.TryGetValue(d.Id, out var old) && !old.Equals(d.Def.Id, StringComparison.OrdinalIgnoreCase))
                        upgrades.Add(d.Def.Id + "@" + w);
                BuildFort(b, rng, spec.Fort);   // top up engineering structures the attackers broke
            }
        }

        res.LastWave = lastWave;
        res.PointsLeft = points;
        var nb = new List<string>();
        foreach (var id in owned) nb.Add(id + "@" + (nodeWave.TryGetValue(id, out int nw) ? nw : 0));
        res.NodesBought = string.Join("|", nb);
        foreach (var id in owned) if (tree.TryGet(id, out var n)) res.CostSpent += NodeCost(n);
        res.LineDamage = b.LineDamage;
        res.DefendersLeft = b.Defenders.Count;
        res.Upgrades = string.Join("|", upgrades);
        if (shop != null) { res.Bought = shop.Bought; res.Upgraded = shop.Upgraded; }
        foreach (var d in b.Defenders) if (d.VeteranLevel > 0) res.Veterans++;
        foreach (var kv in b.Stats) res.Wounded += kv.Value.Wounded;
        res.Fallen = b.Fallen.Count;
        UnitStats hs;
        if (supportCallId != null && b.Stats.TryGetValue(supportCallId, out hs)) howitzerDamage = hs.DamageDealt;
        res.HowitzerDamage = howitzerDamage;
        res.Stats = new Dictionary<string, UnitStats>(b.Stats);
        return res;
    }

    // The shop's buying order: the run's squad filtered to what may be placed now (base units first in the squad,
    // so the early slots are base units), and its upgrade preferences filtered to the opened steps.
    // Issue #148 strategy "smart": the squad and the upgrade paths are picked from the threat of the next wave when
    // the bot owns a Radio intercepts node (i1/i2/i3), otherwise from the last wave, so every opened unit is used.
    static void SyncShop(WaveShop shop, RunSpec spec, MetaResult meta, List<string> owned, int curWave, UnitTable units)
    {
        if (spec.Strategy == "smart") { SyncShopSmart(shop, meta, owned, curWave, units); return; }
        shop.Squad.Clear();
        foreach (var id in spec.Squad)
            if (Placeable(id, meta)) shop.Squad.Add(id);
        shop.Paths.Clear();
        foreach (var p in mr.Paths.Split('|'))
            if (p.Trim().Length > 0 && Placeable(p.Trim(), meta)) shop.Paths.Add(p.Trim());
    }

    // ---- issue #148: the smart bot -------------------------------------------------

    sealed class ThreatProfile
    {
        public int Infantry, Special, Vehicle, Armoured, Air, EnemyDrones, Heli;
        public int Total => Infantry + Vehicle + Air;
    }

    // Composition of one wave of the plan, classified. wave <= 0 or past the plan = an empty wave.
    static ThreatProfile ProfileOf(int wave, UnitTable units)
    {
        var p = new ThreatProfile();
        if (wave < 1 || wave > plan.WaveCount) return p;
        foreach (var g in plan.WaveGroups(wave))
        {
            if (!units.TryGet(g.UnitId, out var u)) continue;
            if (u.Type == "aviation")
            {
                p.Air += g.Count;
                if (u.Subtype == "drone") p.EnemyDrones += g.Count; else p.Heli += g.Count;
            }
            else if (u.Type == "vehicle")
            {
                p.Vehicle += g.Count;
                if (u.Armour == "medium" || u.Armour == "high" || u.Subtype == "armoured") p.Armoured += g.Count;
            }
            else
            {
                p.Infantry += g.Count;
                if (u.Id == "special_forces" || u.Id == "commander" || u.Id == "armoured_recruit") p.Special += g.Count;
            }
        }
        return p;
    }

    static bool Owns(List<string> owned, string id) => owned.Exists(x => x.Equals(id, StringComparison.OrdinalIgnoreCase));

    // The smart bot's slot types and upgrade paths for the current wave. Base units first (the 4 start slots);
    // then role units by the threat, only those whose unlock node is bought (Placeable): Stugna against armour,
    // Igla when aircraft come, sniper against special forces and commanders, machine gunner on wide infantry
    // waves, then the drone branch and the UGVs. The upgrade paths follow the same threat so a marksman becomes a
    // machine gunner or a sniper and a grenadier an Igla or a Stugna as the waves demand.
    static void SyncShopSmart(WaveShop shop, MetaResult meta, List<string> owned, int curWave, UnitTable units)
    {
        // Radio intercepts (i1/i2/i3) show the next wave; without the node the bot reacts to the last wave.
        bool radio = Owns(owned, "i1") || Owns(owned, "i2") || Owns(owned, "i3");
        int threatWave = radio && curWave + 1 <= plan.WaveCount ? curWave + 1 : Math.Max(1, curWave);
        var p = ProfileOf(threatWave, units);

        shop.Squad.Clear();
        foreach (var id in new[] { "rifle_squad", "grenadier", "mortar", "recon_drone" })
            if (Placeable(id, meta)) shop.Squad.Add(id);
        // The slot list is ordered by the threat, because Types() fields only the first Slots ids: the direct
        // counters come before the drone branch and the UGVs, so every opened unit gets its chance.
        var picks = new List<string>();
        if (p.Armoured > 0) picks.Add("stugna");
        if (p.Air > 0) picks.Add("igla");
        if (Owns(owned, "d3") && p.EnemyDrones > 0) picks.Add("ew_station");
        if (p.Special > 0) picks.Add("sniper");
        if (p.Infantry >= 8 || (p.Total > 0 && p.Infantry * 2 >= p.Total)) { picks.Add("machine_gun"); if (Owns(owned, "a6")) picks.Add("ugv_mg"); }
        if (Owns(owned, "d1")) picks.Add("bomber_operator");
        if (Owns(owned, "d2")) picks.Add("fpv_operator");
        if (Owns(owned, "d5")) picks.Add("fpv_fibre_operator");
        if (Owns(owned, "a6")) picks.Add("ugv_grenade");
        foreach (var id in picks)
            if (Placeable(id, meta) && !shop.Squad.Exists(x => x.Equals(id, StringComparison.OrdinalIgnoreCase)))
                shop.Squad.Add(id);

        shop.Paths.Clear();
        var paths = new List<string>();
        if (p.Air > 0) paths.Add("igla");
        if (p.Armoured > 0) paths.Add("stugna");
        if (p.Special > 0) paths.Add("sniper");
        if (p.Infantry >= 8 || (p.Total > 0 && p.Infantry * 2 >= p.Total)) paths.Add("machine_gun");
        foreach (var q in mr.Paths.Split('|'))
            if (q.Trim().Length > 0 && !paths.Exists(x => x.Equals(q.Trim(), StringComparison.OrdinalIgnoreCase)))
                paths.Add(q.Trim());
        foreach (var q in paths)
            if (Placeable(q, meta)) shop.Paths.Add(q);
    }

    // Cumulative attacker totals of the battle (per-wave rows in wave_times.csv are deltas of these).
    static void Totals(Battle b, out int spawned, out int killed, out int crossed)
    {
        spawned = killed = crossed = 0;
        foreach (var kv in b.Stats) { spawned += kv.Value.Spawned; killed += kv.Value.Killed; crossed += kv.Value.Crossed; }
    }

    // Build engineering structures beside the lanes until the run's fort count is reached (paid from Budget);
    // called at the start and again after every held wave to top up what the attackers broke.
    static void BuildFort(Battle b, Random rng, int fort)
    {
        for (int n = b.Built.Count + b.Trenches.Count; n < fort; n++)
        {
            string ob = FortCycle[n % FortCycle.Length];
            float cost = b.BuildCostOf(ob);
            if (float.IsPositiveInfinity(cost) || cost > b.Budget) continue;
            for (int tries = 0; tries < 20; tries++)
            {
                Routes.Near(lanes[rng.Next(lanes.Count)], rng, field.Width, field.Height * 0.55f, field.Height * 0.9f, out float fx, out float fy);
                if (b.TryBuild(ob, fx, fy, out _)) break;
            }
        }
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

    // The cost of a node in this run: issue #140 node_cost_formula "2*row-1" prices the node by its row
    // (row 1 = 1, row 2 = 3, row 3 = 5, row 4 = 7) and ignores the cost column of meta_nodes.csv; otherwise the
    // cost column is used (the #121 behaviour).
    static int NodeCost(MetaNode n) =>
        mr.NodeCostFormula == "2*row-1" ? Math.Max(1, 2 * n.Tier - 1) : n.Cost;

    // Buy base nodes in the strategy's order while points and requires allow (MetaTree.CanBuy): if the bot has
    // enough points for 3 nodes, it buys 3. Records the wave each node was bought in. Returns the points left.
    static int BuyNodes(List<string> order, int points, List<string> owned, int wave, Dictionary<string, int> nodeWave)
    {
        bool changed = true;
        int passes = 0;
        while (changed && passes++ < 12)
        {
            changed = false;
            foreach (var id in order)
            {
                if (!tree.TryGet(id, out var n) || owned.Contains(n.Id)) continue;
                int cost = NodeCost(n);
                if (!tree.CanBuy(n.Id, owned) || points < cost) continue;
                points -= cost;
                owned.Add(n.Id);
                nodeWave[n.Id] = wave;
                changed = true;
            }
        }
        return points;
    }

    // Terrain spots (houses, hill tops) first when they suit the type, then points beside the lanes.
    static bool Place(Battle b, UnitTable units, VisionMap vision, string id, Random rng, MetaResult meta)
    {
        if (!Placeable(id, meta)) return false;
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
