#!/usr/bin/env python3
"""Produce the model-only patched copy of unity/Assets/Scripts/Sim/Battle.cs for issue #171.

waves.md section 6: every map has 3 entry points on the enemy edge (left, centre, right).
The Sim itself is unchanged; this patched copy (used only by the waves-v1 harness build)
stamps every queued spawn with a direction and keeps it to that entry third:

- Spawn gains a Dir field; Battle gains a public QueueDir that QueueWave stamps on spawns.
- SpawnDue: ground units pick their entry cell inside the packet's direction window
  (PickStart); squads pick their lane start the same way (SquadFor takes the dir);
  aircraft enter at a random x inside the direction window (DirX).

Usage: patch_battle.py <repo Battle.cs> <out patched Battle.cs>
"""

import sys


def main():
    src = open(sys.argv[1], encoding="utf-8").read()

    def rep(old, new, count=1):
        nonlocal src
        n = src.count(old)
        assert n == count, "expected %d occurrence(s), found %d: %r" % (count, n, old[:90])
        src = src.replace(old, new)

    # Spawn struct gains Dir
    rep("        struct Spawn { public float Time; public string UnitId; public int Wave; public string Squad; }",
        "        struct Spawn { public float Time; public string UnitId; public int Wave; public string Squad; public string Dir; }  // #171 model: entry direction of the packet")

    # QueueDir field
    rep("        int nextSpawn;\n",
        "        int nextSpawn;\n        public string QueueDir;   // #171 model: direction (left|centre|right) stamped on the next queued spawns\n")

    # QueueWave stamps Dir
    rep("                spawns.Add(new Spawn { Time = RoundTime + delay + i * interval, UnitId = unitId, Wave = WaveNumber, Squad = squad });",
        "                spawns.Add(new Spawn { Time = RoundTime + delay + i * interval, UnitId = unitId, Wave = WaveNumber, Squad = squad, Dir = QueueDir });")

    # aviation spawn x inside the direction window
    rep("""                    float x = grid.SpawnXs != null && grid.SpawnXs.Length > 0
                        ? grid.SpawnXs[rng.Next(grid.SpawnXs.Length)] : (float)rng.NextDouble() * grid.Width;
""",
        """                    float x = grid.SpawnXs != null && grid.SpawnXs.Length > 0
                        ? grid.SpawnXs[rng.Next(grid.SpawnXs.Length)] : (float)rng.NextDouble() * grid.Width;
                    x = DirX(sp.Dir, x);   // #171 model: aircraft enter through the packet's direction
""")

    # ground start choice + squad call carry the direction
    rep("                var squad = sp.Squad != null ? SquadFor(sp.Wave, sp.Squad, route) : null;",
        "                var squad = sp.Squad != null ? SquadFor(sp.Wave, sp.Squad, route, sp.Dir) : null;")
    rep("                int start = onLane ? squad.Start : route.Starts[rng.Next(route.Starts.Length)];",
        "                int start = onLane ? squad.Start : PickStart(route.Starts, sp.Dir);")

    # SquadFor takes the direction and picks its start inside the window
    rep("        Squad SquadFor(int wave, string name, Route route)\n",
        "        Squad SquadFor(int wave, string name, Route route, string dir)\n")
    rep("            sq.Start = starts[rng.Next(starts.Length)];",
        "            sq.Start = PickStart(starts, dir);")

    # helpers, inserted before SpawnDue
    rep("        void SpawnDue()\n",
        """        // #171 model (waves.md section 6): the entry points are the left/centre/right thirds of the
        // enemy edge. FilterStarts keeps only the entry cells inside the packet's direction window;
        // an unknown or empty direction leaves every entry open, exactly as before.
        int[] FilterStarts(int[] starts, string dir)
        {
            if (dir == null || starts == null) return starts;
            float w = grid.Width;
            float lo = dir == "left" ? 0f : dir == "right" ? 2f * w / 3f : w / 3f;
            float hi = dir == "left" ? w / 3f : dir == "right" ? w : 2f * w / 3f;
            var list = new List<int>();
            foreach (int c in starts) { float x = grid.CenterX(c); if (x >= lo && x <= hi) list.Add(c); }
            return list.Count > 0 ? list.ToArray() : starts;
        }

        int PickStart(int[] starts, string dir)
        {
            var f = FilterStarts(starts, dir);
            return f[rng.Next(f.Length)];
        }

        float DirX(string dir, float fallback)
        {
            if (dir == null) return fallback;
            float w = grid.Width;
            float lo = dir == "left" ? 0f : dir == "right" ? 2f * w / 3f : w / 3f;
            float hi = dir == "left" ? w / 3f : dir == "right" ? w : 2f * w / 3f;
            return lo + (float)rng.NextDouble() * (hi - lo);
        }

        void SpawnDue()
""")

    open(sys.argv[2], "w", encoding="utf-8").write(src)
    print("patched Battle written:", len(src.splitlines()), "lines ->", sys.argv[2])


if __name__ == "__main__":
    main()
