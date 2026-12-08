#!/usr/bin/env python3
"""Build the issue #201 harness EndlessModel.cs from the #180 harness (make_harness_180.py output,
which already includes #189: early call + reinforcements):

the rerun of the #180 self-learning bot on the current data (economy #183/#184, #197 settings:
early call 1/s, gap 45 s, test-level counts x1.3 — read from the current unity/Assets/Data and
test-levels/waves.csv). The only model change vs #180 is one more genome field:

    ec=0|1                  call the next wave early right after shopping (ec=1, the #189 policy)
                            or wait out the whole gap (ec=0, no early bonus, more real time)

The evo bot reads `ec` from the gene of the level the coming wave belongs to; the hand-written
bots keep the #189 policy (always call early).

Usage: make_harness_201.py <path to the #180 EndlessModel.cs> <out EndlessModel.cs>
"""


import sys


def main():
    src = open(sys.argv[1], encoding="utf-8").read()

    def rep(old, new, count=1):
        nonlocal src
        n = src.count(old)
        assert n == count, "expected %d occurrence(s), found %d: %r" % (count, n, old[:90])
        src = src.replace(old, new)

    # GenomeLevel: the early-call flag
    rep("        public bool UpgradeFirst;\n        public float Reserve;\n",
        "        public bool UpgradeFirst;\n        public float Reserve;\n"
        "        public bool EarlyCall = true;   // issue #201: ec=1 call the next wave early, ec=0 wait out the gap\n")

    # ParseGenome: the ec field
    rep("                else if (k == \"uf\") { g.UpgradeFirst = v == \"1\"; }\n",
        "                else if (k == \"uf\") { g.UpgradeFirst = v == \"1\"; }\n"
        "                else if (k == \"ec\") { g.EarlyCall = v == \"1\"; }   // #201\n")

    # genome comment: document ec
    rep("    //   uf=0|1                    upgrade before buying new units\n",
        "    //   uf=0|1                    upgrade before buying new units\n"
        "    //   ec=0|1                    call the next wave early (1) or wait out the gap (0)   // #201\n")

    # wave start: the evo bot consults the gene; the other bots keep the #189 policy
    rep("            b.TickGap(b.Attackers.Count == 0 ? 0f : b.SecondsToNextWave);\n",
        "            bool callEarly = spec.Strategy != \"evo\" || EvoGene(spec, LevelOf(w)).EarlyCall;   // #201: the evo gene may wait out the gap\n"
        "            b.TickGap(callEarly && b.Attackers.Count == 0 ? 0f : b.SecondsToNextWave);\n")

    open(sys.argv[2], "w", encoding="utf-8").write(src)
    print("harness written: %d lines -> %s" % (src.count("\n") + 1, sys.argv[2]))


if __name__ == "__main__":
    main()
