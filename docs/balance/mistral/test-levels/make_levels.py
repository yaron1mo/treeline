#!/usr/bin/env python3
"""Issue #178: generate the 8 test levels x 5 waves (waves.csv) from the brief of 2026-12-07.

Levels (each 5 waves, ramp inside the level, peak on wave 5):
  L1 (1-5)   recruits + a few regulars
  L2 (6-10)  + buggies/motorbikes
  L3 (11-15) + special forces (solo, squads)
  L4 (16-20) + armour (old tank, IFV)
  L5 (21-25) + Shahed raid level (one_way_drone)
  L6 (26-30) mixed ground peak
  L7 (31-35) mostly air: Shahed + FPV
  L8 (36-40) everything
Air waves otherwise ~1 in 10 (waves 10, 20, 30 carry a single recon_uav).

The mass always comes from the centre; flank packets enter left/right (waves.md section 6).

    python3 docs/balance/mistral/test-levels/make_levels.py [out waves.csv]
"""

import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# (wave, unit, count, delay_s, interval_s, group, direction)
# group "main" = the mass front (its direction is the wave direction), other groups are packets.
LEVELS = {
    1: [  # recruits + a few regulars (slow trickle: the base squad must hold with near-zero leaks)
        (1, "recruit", 1, 0.0, 1.5, "main", "centre"),
        (2, "recruit", 1, 0.0, 1.5, "main", "centre"),
        (3, "recruit", 2, 0.0, 1.5, "main", "centre"),
        (4, "recruit", 2, 0.0, 1.4, "main", "centre"), (4, "regular", 1, 0.0, 0.8, "reg", "centre"),
        (5, "recruit", 2, 0.0, 1.4, "main", "centre"), (5, "regular", 1, 0.0, 0.8, "reg", "centre"),
    ],
    2: [  # + buggies/motorbikes
        (6, "recruit", 2, 0.0, 1.4, "main", "centre"), (6, "buggy", 1, 0.0, 0.8, "veh", "left"),
        (7, "recruit", 2, 0.0, 1.4, "main", "centre"), (7, "motorbike", 1, 2.0, 0.8, "veh", "left"),
        (8, "recruit", 2, 0.0, 1.3, "main", "centre"), (8, "regular", 1, 0.0, 0.8, "reg", "centre"),
        (9, "recruit", 3, 0.0, 1.2, "main", "centre"), (9, "buggy", 1, 0.0, 0.8, "veh", "left"),
        (10, "recruit", 3, 0.0, 1.2, "main", "centre"), (10, "regular", 1, 0.0, 0.8, "reg", "centre"),
        (10, "motorbike", 1, 2.0, 0.8, "veh", "left"),
        (10, "recon_uav", 1, 0.0, 0.8, "air", "centre"),   # air ~1 in 10
    ],
    3: [  # + special forces (solo, squads)
        (11, "recruit", 3, 0.0, 1.2, "main", "centre"), (11, "special_forces", 1, 0.0, 0.8, "sf", "right"),
        (12, "recruit", 3, 0.0, 1.2, "main", "centre"), (12, "special_forces", 1, 0.0, 0.8, "sf", "right"),
        (13, "recruit", 3, 0.0, 1.1, "main", "centre"), (13, "special_forces", 1, 2.0, 0.8, "sf", "right"),
        (14, "recruit", 4, 0.0, 1.1, "main", "centre"), (14, "special_forces", 1, 0.0, 0.8, "sf", "right"),
        (15, "recruit", 4, 0.0, 1.1, "main", "centre"), (15, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (15, "buggy", 1, 2.0, 0.8, "veh", "centre"),
    ],
    4: [  # + armour (old tank, IFV)
        (16, "recruit", 4, 0.0, 1.1, "main", "centre"), (16, "old_tank", 1, 0.0, 0.8, "arm", "centre"),
        (17, "recruit", 4, 0.0, 1.0, "main", "centre"), (17, "special_forces", 1, 0.0, 0.8, "sf", "right"),
        (17, "old_tank", 1, 0.0, 0.8, "arm", "centre"),
        (18, "recruit", 5, 0.0, 1.0, "main", "centre"), (18, "ifv", 1, 0.0, 0.8, "arm", "right"),
        (19, "recruit", 5, 0.0, 0.95, "main", "centre"), (19, "special_forces", 1, 0.0, 0.8, "sf", "right"),
        (19, "ifv", 1, 0.0, 0.8, "arm", "centre"),
        (20, "recruit", 5, 0.0, 0.9, "main", "centre"), (20, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (20, "ifv", 1, 0.0, 0.8, "arm", "centre"), (20, "old_tank", 1, 2.0, 0.8, "arm", "right"),
        (20, "recon_uav", 1, 0.0, 0.8, "air", "centre"),
    ],
    5: [  # Shahed raid level
        (21, "recruit", 5, 0.0, 1.0, "main", "centre"), (21, "one_way_drone", 1, 6.0, 2.5, "raid", "centre"),
        (22, "recruit", 5, 0.0, 0.95, "main", "centre"), (22, "one_way_drone", 1, 6.0, 2.5, "raid", "centre"),
        (22, "fpv", 1, 0.0, 0.8, "air", "right"),
        (23, "recruit", 6, 0.0, 0.95, "main", "centre"), (23, "special_forces", 1, 0.0, 0.8, "sf", "right"),
        (23, "one_way_drone", 1, 6.0, 2.5, "raid", "centre"),
        (24, "recruit", 6, 0.0, 0.9, "main", "centre"),
        (24, "one_way_drone", 2, 6.0, 2.5, "raid", "centre"), (24, "fpv", 2, 0.0, 0.8, "air", "right"),
        (25, "recruit", 6, 0.0, 0.85, "main", "centre"), (25, "special_forces", 2, 2.0, 0.8, "sf", "right"),
        (25, "one_way_drone", 2, 6.0, 2.5, "raid", "centre"), (25, "fpv", 2, 0.0, 0.8, "air", "right"),
        (25, "recon_uav", 1, 2.0, 0.8, "air", "centre"),
    ],
    6: [  # mixed ground peak
        (26, "recruit", 6, 0.0, 0.9, "main", "centre"), (26, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (26, "ifv", 1, 0.0, 0.8, "arm", "centre"), (26, "buggy", 1, 0.0, 0.8, "veh", "left"),
        (27, "recruit", 7, 0.0, 0.85, "main", "centre"), (27, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (27, "old_tank", 1, 0.0, 0.8, "arm", "centre"),
        (28, "recruit", 7, 0.0, 0.8, "main", "centre"), (28, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (28, "ifv", 1, 0.0, 0.8, "arm", "right"), (28, "motorbike", 1, 2.0, 0.8, "veh", "right"),
        (29, "recruit", 8, 0.0, 0.8, "main", "centre"), (29, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (29, "old_tank", 1, 2.0, 0.8, "arm", "left"), (29, "recon_uav", 1, 0.0, 0.8, "air", "centre"),
        (30, "recruit", 8, 0.0, 0.75, "main", "centre"), (30, "special_forces", 3, 0.0, 0.8, "sf", "right"),
        (30, "ifv", 1, 0.0, 0.8, "arm", "centre"), (30, "old_tank", 1, 2.0, 0.8, "arm", "left"),
        (30, "buggy", 1, 3.0, 0.8, "veh", "left"), (30, "recon_uav", 1, 0.0, 0.8, "air", "centre"),
    ],
    7: [  # mostly air: Shahed + FPV
        (31, "recruit", 4, 0.0, 1.1, "main", "centre"),
        (31, "one_way_drone", 2, 4.0, 2.5, "raid", "centre"), (31, "fpv", 2, 0.0, 0.8, "air", "right"),
        (32, "recruit", 4, 0.0, 1.0, "main", "centre"), (32, "special_forces", 1, 0.0, 0.8, "sf", "right"),
        (32, "one_way_drone", 2, 4.0, 2.5, "raid", "centre"), (32, "fpv", 2, 0.0, 0.8, "air", "right"),
        (32, "recon_uav", 1, 0.0, 0.8, "air", "centre"),
        (33, "recruit", 5, 0.0, 0.95, "main", "centre"),
        (33, "one_way_drone", 2, 4.0, 2.5, "raid", "centre"), (33, "fpv", 3, 0.0, 0.8, "air", "right"),
        (34, "recruit", 5, 0.0, 0.95, "main", "centre"), (34, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (34, "one_way_drone", 3, 4.0, 2.5, "raid", "centre"), (34, "fpv", 3, 0.0, 0.8, "air", "right"),
        (34, "recon_uav", 1, 2.0, 0.8, "air", "centre"),
        (35, "recruit", 5, 0.0, 0.9, "main", "centre"),
        (35, "one_way_drone", 3, 4.0, 2.5, "raid", "centre"), (35, "fpv", 4, 0.0, 0.8, "air", "right"),
        (35, "recon_uav", 1, 0.0, 0.8, "air", "centre"),
    ],
    8: [  # everything
        (36, "recruit", 5, 0.0, 0.9, "main", "centre"), (36, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (36, "old_tank", 1, 0.0, 0.8, "arm", "centre"), (36, "ifv", 1, 2.0, 0.8, "arm", "left"),
        (36, "buggy", 1, 3.0, 0.8, "veh", "left"), (36, "one_way_drone", 2, 4.0, 2.5, "raid", "centre"),
        (36, "fpv", 2, 0.0, 0.8, "air", "right"),
        (37, "recruit", 6, 0.0, 0.85, "main", "centre"), (37, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (37, "old_tank", 1, 0.0, 0.8, "arm", "centre"), (37, "ifv", 1, 2.0, 0.8, "arm", "left"),
        (37, "one_way_drone", 2, 4.0, 2.5, "raid", "centre"), (37, "fpv", 3, 0.0, 0.8, "air", "right"),
        (37, "recon_uav", 1, 0.0, 0.8, "air", "centre"),
        (38, "recruit", 7, 0.0, 0.8, "main", "centre"), (38, "special_forces", 3, 0.0, 0.8, "sf", "right"),
        (38, "modern_tank", 1, 0.0, 0.8, "arm", "centre"), (38, "ifv", 1, 2.0, 0.8, "arm", "left"),
        (38, "one_way_drone", 2, 4.0, 2.5, "raid", "centre"), (38, "fpv", 3, 0.0, 0.8, "air", "right"),
        (38, "helicopter", 1, 6.0, 0.8, "air", "centre"),
        (39, "recruit", 7, 0.0, 0.8, "main", "centre"), (39, "special_forces", 2, 0.0, 0.8, "sf", "right"),
        (39, "modern_tank", 1, 0.0, 0.8, "arm", "left"), (39, "old_tank", 1, 2.0, 0.8, "arm", "centre"),
        (39, "ifv", 1, 3.0, 0.8, "arm", "left"),
        (39, "one_way_drone", 3, 4.0, 2.5, "raid", "centre"), (39, "fpv", 3, 0.0, 0.8, "air", "right"),
        (39, "recon_uav", 1, 0.0, 0.8, "air", "centre"), (39, "helicopter", 1, 6.0, 0.8, "air", "centre"),
        (40, "recruit", 8, 0.0, 0.75, "main", "centre"), (40, "special_forces", 3, 0.0, 0.8, "sf", "right"),
        (40, "modern_tank", 1, 0.0, 0.8, "arm", "centre"), (40, "old_tank", 1, 2.0, 0.8, "arm", "left"),
        (40, "ifv", 1, 3.0, 0.8, "arm", "left"), (40, "buggy", 1, 4.0, 0.8, "veh", "left"),
        (40, "one_way_drone", 3, 4.0, 2.5, "raid", "centre"), (40, "fpv", 4, 0.0, 0.8, "air", "right"),
        (40, "recon_uav", 1, 0.0, 0.8, "air", "centre"), (40, "helicopter", 1, 6.0, 0.8, "air", "centre"),
    ],
}

LEVEL_NAMES = {
    1: "recruits + regulars", 2: "+ buggies/motorbikes", 3: "+ special forces",
    4: "+ armour (old tank, IFV)", 5: "Shahed raid level", 6: "mixed ground peak",
    7: "mostly air: Shahed + FPV", 8: "everything",
}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "waves.csv")
    rows = []
    for lvl in sorted(LEVELS):
        for (w, unit, count, delay, interval, group, direction) in LEVELS[lvl]:
            assert (w - 1) // 5 + 1 == lvl, w
            rows.append([w, unit, count, f"{delay:.1f}", f"{interval:.1f}",
                         LEVEL_NAMES[lvl] if w == lvl * 5 else "", group, direction])
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["wave", "unit", "count", "delay_s", "interval_s", "notes", "group", "direction"])
        w.writerows(rows)
    print(f"wrote {len(rows)} packets, {len(LEVELS) * 5} waves -> {out}")


if __name__ == "__main__":
    main()
