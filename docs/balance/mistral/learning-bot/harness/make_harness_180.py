#!/usr/bin/env python3
"""Build the issue #180 harness EndlessModel.cs from the #178 harness (mistral/issue-178):

make_harness_178.py output + the issue #180 model-only extension:

- runs.csv gains an optional `genome` column; strategy "evo" plays it. The genome holds one gene
  per test level (8 levels of 5 waves), segments joined by ';'. A segment's fields, joined by ',':
    sq=unit|unit            slot pool (buying order), applied at every wave of the level
    plan=node>node          node purchase order at the checkpoint before the level, saving (#176 semantics)
    fort=wire:2@F+trench:1@K  structure plan: type:count@zone, zone F = front (the coming wave's
                            direction third, always known), K = flank (the other two thirds)
    paths=unit|unit         upgrade priorities (WaveShop.Paths)
    uf=0|1                  upgrade before buying new units (WaveShop.UpgradeFirst)
    res=N                   money kept back (WaveShop.Reserve)
  An empty segment inherits the previous level's gene.
- at the checkpoint before a level the evo bot buys along the COMING level's plan with saving;
  at a level boundary it sells the fielded types the new pool does not need (as #178 SellOffMeta);
  structures are built and topped up per the level's fort plan, front or flank.

Usage: make_harness_180.py <path to the #178 EndlessModel.cs> <out EndlessModel.cs>
"""

import sys


def main():
    src = open(sys.argv[1], encoding="utf-8").read()

    def rep(old, new, count=1):
        nonlocal src
        n = src.count(old)
        assert n == count, "expected %d occurrence(s), found %d: %r" % (count, n, old[:90])
        src = src.replace(old, new)

    # RunSpec: the genome column
    rep("        public List<string> Loadout = new List<string>();   // issue #174: nodes granted free at wave 1\n        public int Fort;\n",
        "        public List<string> Loadout = new List<string>();   // issue #174: nodes granted free at wave 1\n        public int Fort;\n"
        "        public string Genome = \"\";   // issue #180: strategy \"evo\" plays this genome (one gene per level)\n")

    # LoadRuns: parse the optional genome column
    rep("            csq = Col(head, \"squad\"), cno = Col(head, \"node_order\"), cf = Col(head, \"fort\");\n"
        "            int clo = -1; for (int i = 0; i < head.Length; i++) if (string.Equals(head[i].Trim(), \"loadout\", StringComparison.OrdinalIgnoreCase)) clo = i;  // #174: optional\n",
        "            csq = Col(head, \"squad\"), cno = Col(head, \"node_order\"), cf = Col(head, \"fort\");\n"
        "            int clo = -1; for (int i = 0; i < head.Length; i++) if (string.Equals(head[i].Trim(), \"loadout\", StringComparison.OrdinalIgnoreCase)) clo = i;  // #174: optional\n"
        "            int cg = -1; for (int i = 0; i < head.Length; i++) if (string.Equals(head[i].Trim(), \"genome\", StringComparison.OrdinalIgnoreCase)) cg = i;  // #180: optional\n")
    rep("            if (clo >= 0 && r.Length > clo) foreach (var p in r[clo].Split('>')) if (p.Trim().Length > 0) s.Loadout.Add(p.Trim());  // #174\n            list.Add(s);\n",
        "            if (clo >= 0 && r.Length > clo) foreach (var p in r[clo].Split('>')) if (p.Trim().Length > 0) s.Loadout.Add(p.Trim());  // #174\n"
        "            if (cg >= 0 && r.Length > cg) s.Genome = r[cg].Trim();   // #180: the evo genome\n"
        "            list.Add(s);\n")

    # start: structures per the level-1 fort plan for evo
    rep("        BuildFort(b, rng, spec.Fort, WaveDirOf(1));   // #171: structures on the lanes of the coming wave\n",
        "        if (spec.Strategy == \"evo\") BuildFortEvo(b, rng, spec, 1);   // #180: level-1 structure plan (front/flank)\n"
        "        else BuildFort(b, rng, spec.Fort, WaveDirOf(1));   // #171: structures on the lanes of the coming wave\n")

    # checkpoint: the evo bot buys along the COMING level's plan, with saving
    rep("                points = spec.Strategy == \"plan\"\n"
        "                    ? BuyNodesPlan(spec.NodeOrder, points, owned, w, nodeWave)\n"
        "                    : spec.Strategy == \"prepare\" || spec.Strategy == \"prepfixed\"\n"
        "                        ? BuyNodesPrepare(spec.NodeOrder, points, owned, w, nodeWave, units)   // #178: counters for the next level first\n"
        "                        : BuyNodes(spec.NodeOrder, points, owned, w, nodeWave);\n",
        "                points = spec.Strategy == \"plan\"\n"
        "                    ? BuyNodesPlan(spec.NodeOrder, points, owned, w, nodeWave)\n"
        "                    : spec.Strategy == \"evo\"\n"
        "                        ? BuyNodesPlan(EvoGene(spec, w / mr.UpgradeIntervalWaves + 1).Plan, points, owned, w, nodeWave)   // #180: the coming level's plan, saving\n"
        "                        : spec.Strategy == \"prepare\" || spec.Strategy == \"prepfixed\"\n"
        "                        ? BuyNodesPrepare(spec.NodeOrder, points, owned, w, nodeWave, units)   // #178: counters for the next level first\n"
        "                        : BuyNodes(spec.NodeOrder, points, owned, w, nodeWave);\n")

    # SyncShop dispatch: route "evo"
    rep("        if (spec.Strategy == \"prepare\" || spec.Strategy == \"prepfixed\") { SyncShopPrepare(shop, meta, owned, curWave, units); return; }  // #178: re-pick the pool before each level\n",
        "        if (spec.Strategy == \"prepare\" || spec.Strategy == \"prepfixed\") { SyncShopPrepare(shop, meta, owned, curWave, units); return; }  // #178: re-pick the pool before each level\n"
        "        if (spec.Strategy == \"evo\") { SyncShopEvo(shop, spec, meta, curWave, units); return; }   // #180: the current level's gene\n")

    # wave loop: at a level boundary the pool may change - sell what the new level does not need
    rep("                if (spec.Strategy == \"prepare\" && IsLevelBoundary(w)) SellOffMeta(b, shop, units);   // #178: drop a type, take the counter\n",
        "                if (spec.Strategy == \"prepare\" && IsLevelBoundary(w)) SellOffMeta(b, shop, units);   // #178: drop a type, take the counter\n"
        "                if (spec.Strategy == \"evo\" && IsLevelBoundary(w)) SellOffMeta(b, shop, units);   // #180: drop types the new level's pool does not need\n")

    # wave loop: top up the structure plan for evo
    rep("                BuildFort(b, rng, spec.Fort, WaveDirOf(w + 1));   // top up on the lanes of the NEXT wave (direction always known)\n",
        "                if (spec.Strategy == \"evo\") BuildFortEvo(b, rng, spec, w + 1);   // #180: top up the level's structure plan (front/flank)\n"
        "                else BuildFort(b, rng, spec.Fort, WaveDirOf(w + 1));   // top up on the lanes of the NEXT wave (direction always known)\n")

    # the #180 methods, inserted before the Totals helper
    rep("    // Cumulative attacker totals of the battle (per-wave rows in wave_times.csv are deltas of these).\n",
        """    // ---- issue #180: the self-learning bot (strategy "evo") ------------------------------
    //
    // The genome (runs.csv column `genome`) holds one gene per test level (8 levels of 5 waves),
    // segments joined by ';'. A segment's fields are joined by ',':
    //   sq=unit|unit              slot pool (buying order), applied at every wave of the level
    //   plan=node>node            node purchase order at the checkpoint before the level, with saving
    //   fort=wire:2@F+trench:1@K  structure plan: type:count@zone, zone F = front (the coming wave's
    //                             direction third, always known), K = flank (the other two thirds)
    //   paths=unit|unit           upgrade priorities (WaveShop.Paths)
    //   uf=0|1                    upgrade before buying new units
    //   res=N                     money kept back (WaveShop.Reserve)
    // An empty segment inherits the previous level's gene.

    sealed class FortEntry { public string Type = ""; public int Count; public char Zone; }   // Zone: 'F' front, 'K' flank

    sealed class GenomeLevel
    {
        public readonly List<string> Squad = new List<string>();
        public readonly List<string> Plan = new List<string>();
        public readonly List<FortEntry> Fort = new List<FortEntry>();
        public readonly List<string> Paths = new List<string>();
        public bool UpgradeFirst;
        public float Reserve;
        public bool Empty = true;
    }

    static GenomeLevel[] ParseGenome(string genome)
    {
        var genes = new GenomeLevel[8];
        for (int i = 0; i < genes.Length; i++) genes[i] = new GenomeLevel();
        if (string.IsNullOrEmpty(genome)) return genes;
        var segs = genome.Split(';');
        for (int i = 0; i < genes.Length && i < segs.Length; i++)
        {
            var g = genes[i];
            if (segs[i].Trim().Length == 0) continue;   // empty segment: inherits the previous level's gene
            g.Empty = false;
            foreach (var f in segs[i].Split(','))
            {
                var kv = f.Trim().Split(new[] { '=' }, 2);
                if (kv.Length < 2) continue;
                string k = kv[0].Trim(), v = kv[1].Trim();
                if (k == "sq") { foreach (var xs in v.Split('|')) if (xs.Trim().Length > 0) g.Squad.Add(xs.Trim()); }
                else if (k == "plan") { foreach (var xp in v.Split('>')) if (xp.Trim().Length > 0) g.Plan.Add(xp.Trim()); }
                else if (k == "paths") { foreach (var xh in v.Split('|')) if (xh.Trim().Length > 0) g.Paths.Add(xh.Trim()); }
                else if (k == "fort") foreach (var e in v.Split('+'))
                {
                    var parts = e.Trim().Split('@');
                    if (parts.Length < 2 || parts[1].Trim().Length == 0) continue;
                    var tc = parts[0].Split(':');
                    if (tc.Length < 2 || !int.TryParse(tc[1].Trim(), out int cnt) || cnt < 0) continue;
                    g.Fort.Add(new FortEntry { Type = tc[0].Trim(), Count = cnt, Zone = char.ToUpperInvariant(parts[1].Trim()[0]) });
                }
                else if (k == "uf") { g.UpgradeFirst = v == "1"; }
                else if (k == "res") { if (float.TryParse(v, NumberStyles.Float, CultureInfo.InvariantCulture, out float r)) g.Reserve = r; }
            }
        }
        return genes;
    }

    // The gene of a level, walking back to the last non-empty segment (memory across levels).
    static GenomeLevel EvoGene(RunSpec spec, int level)
    {
        var genes = ParseGenome(spec.Genome);
        if (level < 1) level = 1;
        if (level > genes.Length) level = genes.Length;
        for (int i = level - 1; i >= 0; i--) if (!genes[i].Empty) return genes[i];
        return genes[0];
    }

    // #180 strategy "evo": the shop follows the current level's gene - slot pool, upgrade priorities,
    // upgrade-first and the reserve are set from the genome at every wave; saving for the next wish.
    static void SyncShopEvo(WaveShop shop, RunSpec spec, MetaResult meta, int curWave, UnitTable units)
    {
        var g = EvoGene(spec, LevelOf(curWave < 1 ? 1 : curWave));
        shop.Squad.Clear();
        foreach (var id in g.Squad)
            if (Placeable(id, meta) && !shop.Squad.Exists(x => x.Equals(id, StringComparison.OrdinalIgnoreCase)))
                shop.Squad.Add(id);
        shop.Paths.Clear();
        foreach (var p in g.Paths)
            if (Placeable(p, meta) && !shop.Paths.Exists(x => x.Equals(p, StringComparison.OrdinalIgnoreCase)))
                shop.Paths.Add(p);
        shop.UpgradeFirst = g.UpgradeFirst;
        shop.Reserve = g.Reserve;
        shop.SaveForNext = true;   // save for the next wish instead of buying a cheaper later one
    }

    // Entry third of a wave direction ("left"/"centre"/"right") as a zone letter.
    static char ZoneOfDir(string dir) => dir == "left" ? 'L' : dir == "right" ? 'R' : 'C';
    // Zone letter of an x position: the left, centre or right third of the field.
    static char ZoneOf(float x) => x < field.Width / 3f ? 'L' : x < 2f * field.Width / 3f ? 'C' : 'R';

    // #180: build/top up the structure plan of the level the coming wave belongs to. Front = the entry
    // third of the coming wave's direction (always known); flank = the other two thirds (random).
    static void BuildFortEvo(Battle b, Random rng, RunSpec spec, int nextWave)
    {
        var g = EvoGene(spec, LevelOf(nextWave < 1 ? 1 : nextWave));
        if (g.Fort.Count == 0) return;
        char front = ZoneOfDir(WaveDirOf(nextWave));
        foreach (var e in g.Fort)
        {
            float cost = b.BuildCostOf(e.Type);
            if (float.IsPositiveInfinity(cost)) continue;
            bool isTrench = e.Type.Equals("trench", StringComparison.OrdinalIgnoreCase);
            int have = 0;
            foreach (var o in b.Built)
                if (!isTrench && o.ObstacleId.Equals(e.Type, StringComparison.OrdinalIgnoreCase) && (ZoneOf(o.X) == front) == (e.Zone == 'F')) have++;
            if (isTrench)
                foreach (var t in b.Trenches)
                    if ((ZoneOf(t.X) == front) == (e.Zone == 'F')) have++;
            for (int n = have; n < e.Count; n++)
            {
                if (cost > b.Budget) break;
                char z;
                if (e.Zone == 'F') z = front;
                else
                {
                    var others = new List<char> { 'L', 'C', 'R' };
                    others.Remove(front);
                    z = others[rng.Next(others.Count)];
                }
                float cx = z == 'L' ? field.Width / 6f : z == 'R' ? 5f * field.Width / 6f : field.Width / 2f;
                for (int tries = 0; tries < 20; tries++)
                {
                    float fx = cx + (float)(rng.NextDouble() * 2 - 1) * 35f;
                    float fy = field.Height * (0.55f + (float)rng.NextDouble() * 0.35f);
                    if (b.TryBuild(e.Type, fx, fy, out _)) break;
                }
            }
        }
    }

    // Cumulative attacker totals of the battle (per-wave rows in wave_times.csv are deltas of these).
""")

    open(sys.argv[2], "w", encoding="utf-8").write(src)
    print("harness written: %d lines -> %s" % (src.count("\n") + 1, sys.argv[2]))


if __name__ == "__main__":
    main()
