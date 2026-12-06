#!/usr/bin/env python3
"""Build harness/EndlessModel.cs for issue #174 from the #171 harness:
make_harness_171.py (which patches the #148 tools/balance/EndlessModel.cs) plus the
issue #174 model-only extensions:

- runs.csv gains an optional `loadout` column: meta node ids joined by ">" that are
  GRANTED FREE at wave 1 (owned from the start, not bought, not counted in cost_spent).
  Loadout test: measure the value of a fixed set of nodes without the star economy.
- strategy "plan": the saving bot. At every checkpoint it buys only along the plan
  (node_order): it walks the plan and buys the next target whose requires are owned,
  but STOPS at the first target it cannot afford (stars are saved for it) - no greedy
  spending on later cheap nodes. Strategy "smart" keeps the greedy BuyNodes.
  The plan strategy uses the same smart WaveShop as "smart" (it fields the units its
  nodes open).

Usage: make_harness_174.py <path to the #171 EndlessModel.cs> <out EndlessModel.cs>
"""

import sys


def main():
    src = open(sys.argv[1], encoding="utf-8").read()

    def rep(old, new, count=1):
        nonlocal src
        n = src.count(old)
        assert n == count, "expected %d occurrence(s), found %d: %r" % (count, n, old[:80])
        src = src.replace(old, new)

    rep("//     node_order: meta node ids joined by \">\" (bought in this order when points and requires allow)\n",
        "//     node_order: meta node ids joined by \">\" (bought in this order when points and requires allow)\n"
        "//     loadout: meta node ids joined by \">\" granted FREE at wave 1 (issue #174 loadout test; optional column)\n"
        "//     strategy \"plan\" (issue #174): save stars and buy only the next plan target - the first unowned\n"
        "//       node whose requires are owned - stopping at the first target the stars cannot afford\n")

    rep("        public List<string> NodeOrder = new List<string>();\n        public int Fort;\n",
        "        public List<string> NodeOrder = new List<string>();\n        public List<string> Loadout = new List<string>();   // issue #174: nodes granted free at wave 1\n        public int Fort;\n")

    rep('            csq = Col(head, "squad"), cno = Col(head, "node_order"), cf = Col(head, "fort");\n',
        '            csq = Col(head, "squad"), cno = Col(head, "node_order"), cf = Col(head, "fort");\n'
        '            int clo = -1; for (int i = 0; i < head.Length; i++) if (string.Equals(head[i].Trim(), "loadout", StringComparison.OrdinalIgnoreCase)) clo = i;  // #174: optional\n')

    rep("            foreach (var p in r[cno].Split('>')) if (p.Trim().Length > 0) s.NodeOrder.Add(p.Trim());\n            list.Add(s);\n",
        "            foreach (var p in r[cno].Split('>')) if (p.Trim().Length > 0) s.NodeOrder.Add(p.Trim());\n"
        "            if (clo >= 0 && r.Length > clo) foreach (var p in r[clo].Split('>')) if (p.Trim().Length > 0) s.Loadout.Add(p.Trim());  // #174\n"
        "            list.Add(s);\n")

    rep("        var owned = new List<string>();\n"
        "        var nodeWave = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);\n"
        "        var meta = tree.Apply(unitsBase, owned);   // nothing bought yet: all unlock targets are locked\n",
        "        var owned = new List<string>();\n"
        "        var nodeWave = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);\n"
        "        // Issue #174 loadout test: these nodes are granted free at wave 1 (not bought, not in cost_spent).\n"
        "        var loadoutSet = new HashSet<string>(StringComparer.OrdinalIgnoreCase);\n"
        "        foreach (var id in spec.Loadout) { owned.Add(id); nodeWave[id] = 1; loadoutSet.Add(id); }\n"
        "        var meta = tree.Apply(unitsBase, owned);   // nothing bought yet (loadout aside): unowned unlock targets stay locked\n")

    rep("        foreach (var id in owned) if (tree.TryGet(id, out var n)) res.CostSpent += NodeCost(n);\n",
        "        foreach (var id in owned) if (!loadoutSet.Contains(id) && tree.TryGet(id, out var n)) res.CostSpent += NodeCost(n);  // #174: loadout is free\n")

    rep('        if (spec.Strategy == "smart") { SyncShopSmart(shop, meta, owned, curWave, units); return; }\n',
        '        if (spec.Strategy == "smart" || spec.Strategy == "plan") { SyncShopSmart(shop, meta, owned, curWave, units); return; }  // #174: the plan bot fields what its nodes open\n')

    rep("                points = BuyNodes(spec.NodeOrder, points, owned, w, nodeWave);\n",
        "                // Issue #174: strategy \"plan\" saves stars for the next plan target; \"smart\" buys greedily.\n"
        "                points = spec.Strategy == \"plan\"\n"
        "                    ? BuyNodesPlan(spec.NodeOrder, points, owned, w, nodeWave)\n"
        "                    : BuyNodes(spec.NodeOrder, points, owned, w, nodeWave);\n")

    rep("        return points;\n    }\n\n    // Terrain spots (houses, hill tops) first when they suit the type, then points beside the lanes.\n",
        "        return points;\n    }\n\n"
        "    // Issue #174, strategy \"plan\" (build plans with saving): walk the plan in order and buy the next\n"
        "    // target whose requires are already owned, but STOP at the first target the stars cannot afford:\n"
        "    // the stars are saved for that target instead of being spent greedily on later cheap nodes.\n"
        "    // Nodes whose requires are not owned yet are skipped (they become the next target once the\n"
        "    // requires are bought), so any node order works as a plan.\n"
        "    static int BuyNodesPlan(List<string> order, int points, List<string> owned, int wave, Dictionary<string, int> nodeWave)\n"
        "    {\n"
        "        foreach (var id in order)\n"
        "        {\n"
        "            if (!tree.TryGet(id, out var n) || owned.Contains(n.Id)) continue;\n"
        "            if (!tree.CanBuy(n.Id, owned)) continue;   // requires not owned yet: not the next target\n"
        "            int cost = NodeCost(n);\n"
        "            if (points < cost) break;                  // save for the next target, no greedy spending\n"
        "            points -= cost;\n"
        "            owned.Add(n.Id);\n"
        "            nodeWave[n.Id] = wave;\n"
        "        }\n"
        "        return points;\n"
        "    }\n\n"
        "    // Terrain spots (houses, hill tops) first when they suit the type, then points beside the lanes.\n")

    open(sys.argv[2], "w", encoding="utf-8").write(src)
    print("harness written: %d lines -> %s" % (src.count("\n") + 1, sys.argv[2]))


if __name__ == "__main__":
    main()
