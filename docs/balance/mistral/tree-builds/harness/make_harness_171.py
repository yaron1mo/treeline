#!/usr/bin/env python3
"""Build harness/EndlessModel.cs from the #148 harness (branch mistral/issue-148,
tools/balance/EndlessModel.cs) plus the issue #171 model-only extensions:

- per-attacker-type per-wave rows (<out>.wave_types.csv) and wall-clock per Sim step
  per wave (<out>.step_times.csv);
- directions from the waves.csv `direction` column (needs the patched Battle.cs, see
  patch_battle.py): every packet spawns through its left/centre/right entry third;
- the smart bot reads the next wave's make-up only when it owns `next_wave_node`
  (test tree row-1 Recon node, default i2); the next wave's direction is always known;
- fort > 0 builds wire/hedgehogs/trenches on the lanes of the coming wave's direction,
  paid from the budget.

Usage: make_harness.py <path to the #148 EndlessModel.cs> <out EndlessModel.cs>
"""

import sys


def main():
    src = open(sys.argv[1], encoding="utf-8").read()

    def rep(old, new, count=1):
        nonlocal src
        n = src.count(old)
        assert n == count, "expected %d occurrence(s), found %d: %r" % (count, n, old[:80])
        src = src.replace(old, new)

    rep("// and the run total to runs.csv game_time_s.\n",
        "// and the run total to runs.csv game_time_s.\n"
        "// Issue #171 (waves.md v1): per-attacker-type per-wave rows (<out>.wave_types.csv), wall-clock ms per Sim step\n"
        "// per wave (<out>.step_times.csv); directions from the waves.csv direction column (model only: the patched\n"
        "// Battle.cs keeps every packet to its left/centre/right entry third); the smart bot reads the next wave's\n"
        "// make-up only when it owns the next_wave_node (test tree row-1 Recon node, default i2) - the next wave's\n"
        "// DIRECTION is always known; engineering structures (fort > 0) are built on the lanes of the coming wave's\n"
        "// direction, paid from the budget.\n")

    rep("        public float HowitzerDamageMult = 1f;    // issue #140 test variant: model override of the support call damage (units.csv unchanged)\n    }",
        "        public float HowitzerDamageMult = 1f;    // issue #140 test variant: model override of the support call damage (units.csv unchanged)\n"
        "        public string NextWaveNode = \"i2\";      // issue #171: the node that shows the next wave's make-up (test tree row 1)\n    }")

    rep("        public readonly List<string> WaveTimeRows = new List<string>();   // issue #148: one row per wave fought\n",
        "        public readonly List<string> WaveTimeRows = new List<string>();   // issue #148: one row per wave fought\n"
        "        public readonly List<string> WaveTypeRows = new List<string>();   // issue #171: one row per wave and attacker type\n"
        "        public readonly List<string> StepTimeRows = new List<string>();   // issue #171: one row per wave: steps, wall ms, peak alive\n")

    rep("    static HashSet<string> unlockTargets;                  // units some meta node opens (MetaTree locks them at start)\n",
        "    static HashSet<string> unlockTargets;                  // units some meta node opens (MetaTree locks them at start)\n"
        "    static readonly Dictionary<string, string> groupDir = new Dictionary<string, string>();  // #171: \"wave|group\" -> direction\n"
        "    static readonly Dictionary<int, string> waveDir = new Dictionary<int, string>();          // #171: wave -> mass direction\n"
        "    static readonly Dictionary<string, string> unitGroup = new Dictionary<string, string>();  // #171: \"wave|unit\" -> groups\n")

    rep("        plan = WavePlan.Parse(File.ReadAllText(Path.Combine(root, wavesFile)));\n",
        "        plan = WavePlan.Parse(File.ReadAllText(Path.Combine(root, wavesFile)));\n"
        "        LoadDirections(File.ReadAllText(Path.Combine(root, wavesFile)));\n")

    rep('        var wtimes = new StringBuilder("run_id,wave,first_spawn_s,end_s,duration_s,spawned,killed,crossed,line_damage\\n");\n',
        '        var wtimes = new StringBuilder("run_id,wave,first_spawn_s,end_s,duration_s,spawned,killed,crossed,line_damage\\n");\n'
        '        var wtypes = new StringBuilder("run_id,wave,unit,group,spawned,killed,crossed,line_damage\\n");\n'
        '        var stimes = new StringBuilder("run_id,wave,steps,wall_ms,ms_per_step,peak_alive\\n");\n')
    rep("            foreach (var row in r.WaveTimeRows) wtimes.Append(row).Append('\\n');\n        }\n",
        "            foreach (var row in r.WaveTimeRows) wtimes.Append(row).Append('\\n');\n"
        "            foreach (var row in r.WaveTypeRows) wtypes.Append(row).Append('\\n');\n"
        "            foreach (var row in r.StepTimeRows) stimes.Append(row).Append('\\n');\n        }\n")
    rep('        File.WriteAllText(outPrefix + ".wave_times.csv", wtimes.ToString());\n',
        '        File.WriteAllText(outPrefix + ".wave_times.csv", wtimes.ToString());\n'
        '        File.WriteAllText(outPrefix + ".wave_types.csv", wtypes.ToString());\n'
        '        File.WriteAllText(outPrefix + ".step_times.csv", stimes.ToString());\n')

    rep('                case "howitzer_damage_mult": m.HowitzerDamageMult = float.Parse(v, CultureInfo.InvariantCulture); break;\n',
        '                case "howitzer_damage_mult": m.HowitzerDamageMult = float.Parse(v, CultureInfo.InvariantCulture); break;\n'
        '                case "next_wave_node": m.NextWaveNode = v; break;\n')

    rep("            plan.Queue(b, w);\n            b.StartRound();\n",
        "            // #171: queue each packet with its own direction (waves.csv direction column, model only).\n"
        "            b.BeginWave();\n"
        "            foreach (var g in plan.WaveGroups(w))\n"
        "            {\n"
        "                b.QueueDir = groupDir.TryGetValue(w + \"|\" + (g.Squad ?? \"\"), out var d) ? d : null;\n"
        "                b.QueueWave(g.UnitId, g.Count, g.DelayS, g.IntervalS, g.Squad);\n"
        "            }\n"
        "            b.StartRound();\n")

    rep("            float t0 = b.RoundTime;\n"
        "            // Issue #148: game time of the wave, from the first attacker spawned to the wave decided.\n"
        "            Totals(b, out int s0, out int k0, out int c0);\n"
        "            float ld0 = b.LineDamage, firstSpawn = -1f;\n"
        "            while (b.Outcome == BattleOutcome.Ongoing && b.RoundTime - t0 < mr.WaveTimeCapS)\n"
        "            {\n"
        "                b.Step(Dt);\n",
        "            float t0 = b.RoundTime;\n"
        "            // Issue #148: game time of the wave, from the first attacker spawned to the wave decided.\n"
        "            float ld0 = b.LineDamage, firstSpawn = -1f;\n"
        "            var stats0 = Snapshot(b);   // #171: per-type rows and wave totals are deltas of these (attackers only)\n"
        "            int s0 = 0, k0 = 0, c0 = 0;\n"
        "            foreach (var kv in stats0)\n"
        "                if (units.TryGet(kv.Key, out var ud0) && !ud0.IsDefence) { s0 += kv.Value.Spawned; k0 += kv.Value.Killed; c0 += kv.Value.Crossed; }\n"
        "            var sw = System.Diagnostics.Stopwatch.StartNew();\n"
        "            int steps = 0, peakAlive = 0;\n"
        "            while (b.Outcome == BattleOutcome.Ongoing && b.RoundTime - t0 < mr.WaveTimeCapS)\n"
        "            {\n"
        "                b.Step(Dt);\n"
        "                steps++;\n"
        "                if (b.Attackers.Count > peakAlive) peakAlive = b.Attackers.Count;\n")

    rep("            float endT = b.RoundTime;\n            Totals(b, out int s1, out int k1, out int c1);\n",
        "            sw.Stop();\n"
        "            float endT = b.RoundTime;\n"
        "            // #171: wave totals count ATTACKERS only (Stats.Killed also counts fallen defenders).\n"
        "            int s1a = 0, k1a = 0, c1a = 0;\n"
        "            res.StepTimeRows.Add(string.Format(CultureInfo.InvariantCulture, \"{0},{1},{2},{3:0.###},{4:0.#####},{5}\",\n"
        "                spec.RunId, w, steps, sw.Elapsed.TotalMilliseconds, sw.Elapsed.TotalMilliseconds / Math.Max(1, steps), peakAlive));\n"
        "            var stats1 = Snapshot(b);\n"
        "            foreach (var kv in stats1)\n"
        "            {\n"
        "                stats0.TryGetValue(kv.Key, out var p);\n"
        "                int sp = kv.Value.Spawned - (p?.Spawned ?? 0), ki = kv.Value.Killed - (p?.Killed ?? 0),\n"
        "                    cr = kv.Value.Crossed - (p?.Crossed ?? 0);\n"
        "                float ld = kv.Value.LineDamage - (p?.LineDamage ?? 0f);\n"
        "                bool attacker = units.TryGet(kv.Key, out var ud) && !ud.IsDefence;\n"
        "                if (attacker) { s1a += kv.Value.Spawned; k1a += kv.Value.Killed; c1a += kv.Value.Crossed; }\n"
        "                if (!attacker || (sp == 0 && ki == 0 && cr == 0 && ld == 0f)) continue;\n"
        "                unitGroup.TryGetValue(w + \"|\" + kv.Key, out var grp);\n"
        "                res.WaveTypeRows.Add(string.Format(CultureInfo.InvariantCulture, \"{0},{1},{2},{3},{4},{5},{6},{7:0.#}\",\n"
        "                    spec.RunId, w, kv.Key, grp ?? \"\", sp, ki, cr, ld));\n"
        "            }\n"
        "            int s1 = s1a, k1 = k1a, c1 = c1a;\n")

    rep("        BuildFort(b, rng, spec.Fort);\n        WaveShop shop = null;",
        "        BuildFort(b, rng, spec.Fort, WaveDirOf(1));   // #171: structures on the lanes of the coming wave\n        WaveShop shop = null;")
    rep("                BuildFort(b, rng, spec.Fort);   // top up engineering structures the attackers broke",
        "                BuildFort(b, rng, spec.Fort, WaveDirOf(w + 1));   // top up on the lanes of the NEXT wave (direction always known)")

    rep("        // Radio intercepts (i1/i2/i3) show the next wave; without the node the bot reacts to the last wave.\n"
        "        bool radio = Owns(owned, \"i1\") || Owns(owned, \"i2\") || Owns(owned, \"i3\");\n",
        "        // #171 test tree: the bot reads the next wave's make-up only when it owns the row-1 Recon node\n"
        "        // (next_wave_node, default i2); without it the bot reacts to the last wave. The direction of the\n"
        "        // next wave is always known (the player sees the arrows at the edge).\n"
        "        bool radio = Owns(owned, mr.NextWaveNode);\n")

    old_fort = """    // Build engineering structures beside the lanes until the run's fort count is reached (paid from Budget);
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
"""
    new_fort = """    // #171: build engineering structures on the lanes of the coming wave (its direction, always known)
    // until the run's fort count is reached (paid from Budget); called at the start and again after every
    // held wave to top up what the attackers broke. dir = left|centre|right entry third of the enemy edge.
    static void BuildFort(Battle b, Random rng, int fort, string dir)
    {
        for (int n = b.Built.Count + b.Trenches.Count; n < fort; n++)
        {
            string ob = FortCycle[n % FortCycle.Length];
            float cost = b.BuildCostOf(ob);
            if (float.IsPositiveInfinity(cost) || cost > b.Budget) continue;
            float cx = dir == "left" ? field.Width / 6f : dir == "right" ? 5f * field.Width / 6f : field.Width / 2f;
            for (int tries = 0; tries < 20; tries++)
            {
                float fx = cx + (float)(rng.NextDouble() * 2 - 1) * 35f;
                float fy = field.Height * (0.55f + (float)rng.NextDouble() * 0.35f);
                if (b.TryBuild(ob, fx, fy, out _)) break;
            }
        }
    }

    // #171: direction helpers over the waves.csv direction column (model only).
    static void LoadDirections(string csv)
    {
        var rows = Csv.Parse(csv);
        if (rows.Count == 0) return;
        var head = rows[0];
        int cw = -1, cg = -1, cd = -1, cu = -1;
        for (int i = 0; i < head.Length; i++)
        {
            var h = head[i].Trim();
            if (h == "wave") cw = i; else if (h == "group") cg = i; else if (h == "direction") cd = i; else if (h == "unit") cu = i;
        }
        if (cw < 0 || cd < 0) return;
        for (int n = 1; n < rows.Count; n++)
        {
            var r = rows[n];
            if (r.Length <= cw || r[cw].Trim().Length == 0) continue;
            int w = int.Parse(r[cw].Trim(), CultureInfo.InvariantCulture);
            string dir = r.Length > cd ? r[cd].Trim().ToLowerInvariant() : "";
            if (dir.Length == 0) dir = "centre";
            string grp = cg >= 0 && r.Length > cg ? r[cg].Trim() : "";
            groupDir[w + "|" + grp] = dir;
            string unit = cu >= 0 && r.Length > cu ? r[cu].Trim() : "";
            string key = w + "|" + unit;
            unitGroup[key] = unitGroup.TryGetValue(key, out var old) && old.Length > 0 ? old + "+" + grp : grp;
            if (grp == "main" || !waveDir.ContainsKey(w)) waveDir[w] = dir;
        }
    }

    // The direction the next wave comes from (the mass front; the player always sees it).
    static string WaveDirOf(int wave) => waveDir.TryGetValue(wave, out var d) ? d : "centre";

    // Per-unit cumulative stats snapshot (deep copy: UnitStats is a class, the battle mutates the live rows).
    static Dictionary<string, UnitStats> Snapshot(Battle b)
    {
        var d = new Dictionary<string, UnitStats>(StringComparer.OrdinalIgnoreCase);
        foreach (var kv in b.Stats)
            d[kv.Key] = new UnitStats { Spawned = kv.Value.Spawned, Killed = kv.Value.Killed, Crossed = kv.Value.Crossed,
                LineDamage = kv.Value.LineDamage, DamageDealt = kv.Value.DamageDealt, DamageTaken = kv.Value.DamageTaken,
                ShotsFired = kv.Value.ShotsFired, ShotsHit = kv.Value.ShotsHit, DronesLost = kv.Value.DronesLost, Wounded = kv.Value.Wounded };
        return d;
    }
"""
    rep(old_fort, new_fort)

    open(sys.argv[2], "w", encoding="utf-8").write(src)
    print("harness written:", len(src.splitlines()), "lines ->", sys.argv[2])


if __name__ == "__main__":
    main()
