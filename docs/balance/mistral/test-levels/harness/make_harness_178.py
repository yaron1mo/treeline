#!/usr/bin/env python3
"""Build the issue #178 harness EndlessModel.cs from the #174 harness (PR #176):

make_harness_171.py (which patches the #148 tools/balance/EndlessModel.cs) + make_harness_174.py
(loadout column, strategy "plan") + the issue #178 model-only extensions:

- levels: 5 waves each (mr.UpgradeIntervalWaves); a checkpoint ends every level.
- strategy "prepare": before each level the bot re-picks its slot types for the coming level.
  When it owns the next-wave node (next_wave_node, default i2) it sees the coming LEVEL's full
  make-up (all 5 waves aggregated); otherwise only the direction is known and it fields a
  balanced pool. At a level start it may also SELL the fielded types the new level does not
  need (half the build cost back) - the squad pool can change between levels.
- strategy "prepfixed": same level-aware saving buys, but the squad pool is never re-picked
  (the old fixed-pool bot) - measures the value of the re-pick.
- at the checkpoint before a level, "prepare"/"prepfixed" buy first the COUNTER nodes the coming
  level needs (Igla/Stugna school a2 before air/armour levels, Sniper i6 before special forces,
  EW d3 before enemy drones, machine-gun/fire-discipline for mass), then the base plan, with the
  saving semantics of #176 (stop at the first target the stars cannot afford).
- strategy "fixed" (the weak bot): the squad pool from the start (base units only), greedy buys.

Usage: make_harness_178.py <path to the #174 EndlessModel.cs> <out EndlessModel.cs>
"""

import sys


def main():
    src = open(sys.argv[1], encoding="utf-8").read()

    def rep(old, new, count=1):
        nonlocal src
        n = src.count(old)
        assert n == count, "expected %d occurrence(s), found %d: %r" % (count, n, old[:90])
        src = src.replace(old, new)

    rep("//     strategy \"plan\" (issue #174): save stars and buy only the next plan target - the first unowned\n"
        "//       node whose requires are owned - stopping at the first target the stars cannot afford\n",
        "//     strategy \"plan\" (issue #174): save stars and buy only the next plan target - the first unowned\n"
        "//       node whose requires are owned - stopping at the first target the stars cannot afford\n"
        "//     strategy \"prepare\" (issue #178): before each 5-wave level the bot re-picks its slot types for the\n"
        "//       coming level (full make-up when it owns the next-wave node, else a balanced pool - only the\n"
        "//       direction is known) and buys the counter nodes first; \"prepfixed\" = same buys, pool never\n"
        "//       re-picked; \"fixed\" = the pool from the start, greedy buys (the weak bot)\n")

    # SyncShop dispatch: route the new strategies
    rep('        if (spec.Strategy == "smart" || spec.Strategy == "plan") { SyncShopSmart(shop, meta, owned, curWave, units); return; }  // #174: the plan bot fields what its nodes open\n',
        '        if (spec.Strategy == "smart" || spec.Strategy == "plan") { SyncShopSmart(shop, meta, owned, curWave, units); return; }  // #174: the plan bot fields what its nodes open\n'
        '        if (spec.Strategy == "prepare" || spec.Strategy == "prepfixed") { SyncShopPrepare(shop, meta, owned, curWave, units); return; }  // #178: re-pick the pool before each level\n')

    # checkpoint buying: counter-first saving for the preparing bots
    rep("                points = spec.Strategy == \"plan\"\n"
        "                    ? BuyNodesPlan(spec.NodeOrder, points, owned, w, nodeWave)\n"
        "                    : BuyNodes(spec.NodeOrder, points, owned, w, nodeWave);\n",
        "                points = spec.Strategy == \"plan\"\n"
        "                    ? BuyNodesPlan(spec.NodeOrder, points, owned, w, nodeWave)\n"
        "                    : spec.Strategy == \"prepare\" || spec.Strategy == \"prepfixed\"\n"
        "                        ? BuyNodesPrepare(spec.NodeOrder, points, owned, w, nodeWave, units)   // #178: counters for the next level first\n"
        "                        : BuyNodes(spec.NodeOrder, points, owned, w, nodeWave);\n")

    # after the per-wave SyncShop: at a level start the pool may change - sell what the level does not need
    rep("                SyncShop(shop, spec, meta, owned, w, units);   // issue #148: the smart bot re-reads the threat every wave\n",
        "                SyncShop(shop, spec, meta, owned, w, units);   // issue #148: the smart bot re-reads the threat every wave\n"
        "                if (spec.Strategy == \"prepare\" && IsLevelBoundary(w)) SellOffMeta(b, shop, units);   // #178: drop a type, take the counter\n")

    # the #178 methods, inserted before the Totals helper
    rep("    // Cumulative attacker totals of the battle (per-wave rows in wave_times.csv are deltas of these).\n",
        """    // ---- issue #178: levels of 5 waves and the preparing bot ---------------------------------

    // The level a wave belongs to; every mr.UpgradeIntervalWaves waves a level ends (its checkpoint).
    static int MaxLevel() => (plan.WaveCount + mr.UpgradeIntervalWaves - 1) / mr.UpgradeIntervalWaves;
    static int LevelOf(int wave) => wave < 1 ? 1 : (wave - 1) / mr.UpgradeIntervalWaves + 1;
    // A level boundary: the start, or a checkpoint (every 5 held waves) - the bot re-picks there,
    // BEFORE the next level, not after its first wave.
    static bool IsLevelBoundary(int wave) => wave < 1 || wave % mr.UpgradeIntervalWaves == 0;

    // Aggregated threat profile of a whole level (all its waves summed).
    static ThreatProfile ProfileOfLevel(int level, UnitTable units)
    {
        var p = new ThreatProfile();
        int first = (level - 1) * mr.UpgradeIntervalWaves + 1;
        for (int w = first; w < first + mr.UpgradeIntervalWaves && w <= plan.WaveCount; w++)
        {
            var q = ProfileOf(w, units);
            p.Infantry += q.Infantry; p.Special += q.Special; p.Vehicle += q.Vehicle;
            p.Armoured += q.Armoured; p.Air += q.Air; p.EnemyDrones += q.EnemyDrones; p.Heli += q.Heli;
        }
        return p;
    }

    // #178 strategy "prepare"/"prepfixed": re-pick the slot types BEFORE EACH LEVEL (not every wave).
    // With the next-wave node owned, the coming level's full make-up is known; without it only the
    // direction is (the player sees the arrows), so the bot fields a balanced pool.
    static void SyncShopPrepare(WaveShop shop, MetaResult meta, List<string> owned, int curWave, UnitTable units)
    {
        if (!IsLevelBoundary(curWave)) return;   // the pool is re-picked between levels, then held for the level
        bool radio = Owns(owned, mr.NextWaveNode);
        int lvl = curWave < 1 ? 1 : curWave / mr.UpgradeIntervalWaves + 1;   // the level about to start
        ThreatProfile p = radio && lvl <= MaxLevel()
            ? ProfileOfLevel(lvl, units)
            : new ThreatProfile { Infantry = 10, Vehicle = 2, Armoured = 2, Special = 2, Air = 3, EnemyDrones = 1 };

        shop.Squad.Clear();
        foreach (var id in new[] { "rifle_squad", "grenadier", "mortar", "recon_drone" })
            if (Placeable(id, meta)) shop.Squad.Add(id);
        var picks = new List<string>();
        if (p.Armoured > 0) { picks.Add("stugna"); if (p.Armoured >= 3) picks.Add("stugna"); }   // armour counter (2 slots when heavy)
        if (p.Air >= 2 || p.Heli > 0) { picks.Add("igla"); if (p.Air >= 4 || p.Heli > 0) picks.Add("igla"); }  // the only counter vs Shahed
        if (Owns(owned, "d3") && p.EnemyDrones >= 2) picks.Add("ew_station");
        if (p.Special >= 1) picks.Add("sniper");                                    // special-forces counter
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

    // #178: at a level start the squad pool may change - sell the fielded types no slot wish of the
    // new pool meets (a wish is met by the type itself or any later step of its path), half the build
    // cost back, so the shop's money buys the counters of the coming level. Base units always stay.
    static void SellOffMeta(Battle b, WaveShop shop, UnitTable units)
    {
        var toSell = new List<int>();
        foreach (var d in b.Defenders)
        {
            if (d.Def.Id.Equals("recon_drone", StringComparison.OrdinalIgnoreCase)) continue;
            bool needed = false;
            foreach (var wish in shop.Squad)
            {
                string id = d.Def.Id;
                for (int g = 0; g < 8 && id.Length > 0 && !needed; g++)
                {
                    if (id.Equals(wish, StringComparison.OrdinalIgnoreCase)) needed = true;
                    else if (!units.TryGet(id, out var u)) break;
                    else id = u.Requires;
                }
                if (needed) break;
            }
            if (!needed) toSell.Add(d.Id);
        }
        foreach (var id in toSell) b.TrySell(id, 0.5f, out _);
    }

    // #178: the counter nodes the coming level needs, in priority order. Thresholds ignore the
    // odd packet (a single UAV is not a reason to buy the EW chain).
    static List<string> CounterNodes(ThreatProfile p)
    {
        var list = new List<string>();
        if (p.Air >= 2 || p.Heli > 0 || p.Armoured > 0) list.Add("a2");  // Grenadier school opens Igla (air) and Stugna (armour)
        if (p.Special >= 2) { list.Add("i6"); }                          // Sniper (needs the row-1 Recon node i2)
        if (p.EnemyDrones >= 2) list.Add("d3");                          // EW station (chain d1->d2->d3)
        if (p.Infantry >= 8) { list.Add("a5"); list.Add("a3"); }         // machine gunner, fire discipline for the mass
        list.Add("a7");                                                  // +1 squad slot for the counters
        return list;
    }

    // Requires closure of a node (requires first), as ids.
    static List<string> ClosureC(string id)
    {
        var list = new List<string>();
        Action<string> visit = null;
        visit = x =>
        {
            if (list.Contains(x) || !tree.TryGet(x, out var n)) return;
            foreach (var r in n.Requires) visit(r);
            list.Add(x);
        };
        visit(id);
        return list;
    }

    // #178 "prepare"/"prepfixed": at the checkpoint before a level, buy first the counters of the
    // COMING level (only when the next-wave node is owned and the make-up is known), then the base
    // plan; saving semantics of #176 (stop at the first target the stars cannot afford).
    static int BuyNodesPrepare(List<string> baseOrder, int points, List<string> owned, int wave, Dictionary<string, int> nodeWave, UnitTable units)
    {
        var order = new List<string>();
        // the row-1 Recon node first: without it the bot never sees the next level's make-up
        if (baseOrder.Exists(x => x.Equals(mr.NextWaveNode, StringComparison.OrdinalIgnoreCase)))
            order.Add(mr.NextWaveNode);
        int nextLevel = wave / mr.UpgradeIntervalWaves + 1;
        if (Owns(owned, mr.NextWaveNode) && nextLevel <= MaxLevel())
        {
            var p = ProfileOfLevel(nextLevel, units);
            foreach (var c in CounterNodes(p))
                foreach (var x in ClosureC(c))
                    if (!order.Contains(x)) order.Add(x);
        }
        foreach (var id in baseOrder)
            if (!order.Contains(id)) order.Add(id);
        return BuyNodesPlan(order, points, owned, wave, nodeWave);
    }

    // Cumulative attacker totals of the battle (per-wave rows in wave_times.csv are deltas of these).
""")

    open(sys.argv[2], "w", encoding="utf-8").write(src)
    print("harness written: %d lines -> %s" % (src.count("\n") + 1, sys.argv[2]))


if __name__ == "__main__":
    main()
