#!/usr/bin/env python3
"""Generate the 40 waves of issue #171 strictly by docs/design/waves.md (v1, 2026-12-06).

Rules implemented (waves.md):
- Section 1: every wave = the mass (recruits, herd style, direct route; group "main")
  + 0-3 threat packets (each with its own `group`).
- Section 3: blocks of 5 waves. A new threat type appears alone and small first, then mixes.
  Every 5th wave is a peak, the wave after it a short breather. Introduction order:
  recruits + regulars -> special forces -> light vehicles (buggy, motorbike) ->
  aircraft for a few waves (air defence; endless: air defence and Shahed raids from wave 16,
  1-2 raid waves in every 10) -> armour (van/MRAP/old tank, then IFV, helicopter/modern tank).
- Section 4: a wave lasts 20-40 s of game time at attacker_move_mult 2: all units leave the
  edge within the first ~10 s (the mass spawn window is capped at ~9 s), then the fight.
- Section 6: directions. Mass from one front (centre). No flank threats on waves 1-10
  (threats come with the mass, same side). From wave 11, by the 5-wave block:
  block waves 1-2 with the mass, 3-4 from the other flank, peak = front + 1-2 flanks,
  breather = one side. The `direction` column is read by the model harness only
  (WavePlan ignores unknown columns).

The mass count curve is the measured #162 curve (protected start: the starting defence kills
only ~2-3 attackers per wave in waves 1-6, so wave 1 starts at 2 recruits - "по одному,
по декілька" - and keeps 4-5 through wave 10), piecewise linear between the anchors.

Usage: make_waves_v1.py <out waves.csv> [waves=40] [seed=7]
Output columns: wave,unit,count,delay_s,interval_s,notes,group,direction
"""

import csv
import sys

# Mass count anchors (wave, recruits), #162 measured curve with a gentler intro start.
MASS_ANCHORS = [(1, 2), (2, 3), (3, 4), (10, 5), (15, 16), (20, 40),
                (25, 70), (30, 100), (35, 125), (40, 150)]

# Threat packets per wave: (unit, count, group, delay_s, direction).
# Directions: waves 1-10 all centre (no flanks early). From wave 11 by the 5-wave block:
# block pos 1 (breather) and 2: with the mass (centre); pos 3-4: the other flank
# (alternating left/right per block); pos 5 (peak): centre + 1-2 flanks.
# Raid waves (one_way_drone, group "raid") at 16, 20, 26, 30, 36, 40: 1-2 raid waves per 10.
THREATS = {
    1: [],
    2: [("regular", 1, "reg", 0.0, "centre")],
    3: [("regular", 2, "reg", 0.0, "centre")],
    4: [("regular", 3, "reg", 0.0, "centre")],
    5: [("regular", 4, "reg", 0.0, "centre")],                                   # peak
    6: [],                                                                        # breather
    7: [("special_forces", 1, "sf", 0.0, "centre")],                              # SF alone, small
    8: [("special_forces", 2, "sf", 0.0, "centre"), ("regular", 1, "reg", 0.0, "centre")],
    9: [("special_forces", 2, "sf", 0.0, "centre"), ("regular", 2, "reg", 0.0, "centre")],
    10: [("special_forces", 3, "sf", 0.0, "centre"), ("regular", 3, "reg", 0.0, "centre")],  # peak
    11: [],                                                                       # breather, one side
    12: [("buggy", 1, "veh", 0.0, "centre")],                                     # buggy alone, small
    13: [("motorbike", 2, "veh", 0.0, "left")],
    14: [("buggy", 1, "veh", 0.0, "left"), ("motorbike", 2, "veh", 2.0, "left")],
    15: [("buggy", 2, "veh", 0.0, "centre"), ("motorbike", 2, "veh", 3.0, "left"),
         ("special_forces", 1, "sf", 5.0, "right")],                              # peak: front + 2 flanks
    16: [("one_way_drone", 1, "raid", 8.0, "centre"), ("recon_uav", 1, "air", 0.0, "centre")],  # raid wave
    17: [("fpv", 1, "air", 0.0, "centre"), ("recon_uav", 1, "air", 2.0, "centre")],
    18: [("fpv", 2, "air", 0.0, "right"), ("buggy", 1, "veh", 0.0, "centre")],
    19: [("recon_uav", 1, "air", 0.0, "right"), ("fpv", 2, "air", 2.0, "right"),
         ("motorbike", 1, "veh", 0.0, "centre")],
    20: [("one_way_drone", 2, "raid", 8.0, "centre"), ("fpv", 2, "air", 0.0, "centre"),
         ("buggy", 1, "veh", 4.0, "left")],                                       # peak + raid
    21: [("van", 1, "veh", 0.0, "centre")],                                       # breather
    22: [("old_tank", 1, "arm", 0.0, "centre")],                                  # armour alone, small
    23: [("mrap", 1, "veh", 0.0, "left"), ("motorbike", 2, "veh", 2.0, "left"),
         ("special_forces", 1, "sf", 0.0, "centre")],
    24: [("old_tank", 1, "arm", 0.0, "right"), ("mrap", 1, "veh", 3.0, "right")],
    25: [("old_tank", 2, "arm", 0.0, "centre"), ("mrap", 2, "veh", 2.0, "left"),
         ("special_forces", 2, "sf", 4.0, "right")],                              # peak
    26: [("one_way_drone", 2, "raid", 8.0, "centre"), ("ifv", 1, "arm", 0.0, "centre")],  # raid + IFV alone
    27: [("ifv", 1, "arm", 0.0, "centre"), ("special_forces", 1, "sf", 3.0, "centre")],
    28: [("old_tank", 1, "arm", 0.0, "right"), ("motorbike", 2, "veh", 2.0, "right")],
    29: [("ifv", 1, "arm", 0.0, "right"), ("special_forces", 2, "sf", 2.0, "right"),
         ("fpv", 1, "air", 0.0, "centre")],
    30: [("ifv", 2, "arm", 0.0, "centre"), ("old_tank", 2, "arm", 3.0, "left"),
         ("one_way_drone", 2, "raid", 8.0, "centre")],                            # peak + raid
    31: [("helicopter", 1, "air", 4.0, "centre")],                                # breather
    32: [("modern_tank", 1, "arm", 0.0, "centre"), ("helicopter", 1, "air", 5.0, "centre")],  # tank alone
    33: [("modern_tank", 1, "arm", 0.0, "left"), ("old_tank", 1, "arm", 2.0, "left"),
         ("fpv", 1, "air", 0.0, "centre")],
    34: [("special_forces", 2, "sf", 0.0, "right"), ("mrap", 1, "veh", 2.0, "right"),
         ("buggy", 1, "veh", 0.0, "centre")],
    35: [("modern_tank", 2, "arm", 0.0, "centre"), ("ifv", 2, "arm", 3.0, "left"),
         ("helicopter", 1, "air", 6.0, "right")],                                 # peak
    36: [("one_way_drone", 2, "raid", 8.0, "centre"), ("modern_tank", 1, "arm", 0.0, "centre")],  # raid
    37: [("special_forces", 2, "sf", 0.0, "centre")],                             # breather
    38: [("modern_tank", 1, "arm", 0.0, "left"), ("ifv", 1, "arm", 2.0, "left"),
         ("fpv", 2, "air", 0.0, "centre")],
    39: [("modern_tank", 2, "arm", 0.0, "right"), ("old_tank", 1, "arm", 3.0, "right"),
         ("special_forces", 2, "sf", 5.0, "right")],
    40: [("modern_tank", 3, "arm", 0.0, "centre"), ("ifv", 2, "arm", 3.0, "left"),
         ("one_way_drone", 2, "raid", 8.0, "centre")],                            # peak + raid
}

# Mass spawn window cap: all mass units leave the edge within about this many seconds (#4: ~10 s).
MASS_WINDOW_S = 9.0
THREAT_INTERVAL_S = 0.6
RAID_INTERVAL_S = 2.0


def mass_count(wave):
    a = MASS_ANCHORS
    if wave <= a[0][0]:
        return a[0][1]
    for i in range(len(a) - 1):
        (w0, c0), (w1, c1) = a[i], a[i + 1]
        if w0 <= wave <= w1:
            return int(round(c0 + (c1 - c0) * (wave - w0) / (w1 - w0)))
    return a[-1][1]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "waves.csv"
    n = 40
    for a in sys.argv[2:]:
        if a.startswith("waves="):
            n = int(a.split("=", 1)[1])
    rows = [["wave", "unit", "count", "delay_s", "interval_s", "notes", "group", "direction"]]
    for w in range(1, n + 1):
        m = mass_count(w)
        interval = min(1.0, MASS_WINDOW_S / m)
        rows.append([w, "recruit", m, 0.0, round(interval, 3), "mass", "main", "centre"])
        for unit, count, group, delay, direction in THREATS.get(w, []):
            interval = RAID_INTERVAL_S if group == "raid" else THREAT_INTERVAL_S
            rows.append([w, unit, count, delay, interval, "", group, direction])
    with open(out, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)
    print(f"wrote {out}: {n} waves, {len(rows)-1} rows")


if __name__ == "__main__":
    main()
