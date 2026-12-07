#!/usr/bin/env python3
"""Issue #178: aggregate the raw runs in runs/ into runs/summary/*.csv and print the report tables.

    python3 docs/balance/mistral/test-levels/analyze.py [set ...]

Reads runs/<set>.{runs,wave_times,wave_types,units}.csv and waves.csv, writes runs/summary/:
  per_level_<set>.csv    per-level table: waves, make-up, reach%, held%, line damage, leaks by type
  per_wave_<set>.csv     per-wave table (same shape as #171 per_wave)
  progress_<set>.csv     distribution of the last wave held (how far the bot gets)
  leaks_<set>.csv        attacker types: spawned/killed/crossed/line damage per level
  defenders_<set>.csv    defender units: kills, damage dealt/taken (tier list input)
  compare.csv            paired by seed: prepare vs prepare_blind (value of knowing the next level),
                         prepare vs prepfixed (value of the re-pick), vs dumb/smart baselines
"""

import csv
import os
import statistics
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
SUM = os.path.join(RUNS, "summary")
WAVES = os.path.join(HERE, "waves.csv")

ABBR = {"recruit": "recr", "regular": "regu", "special_forces": "spec", "commander": "comm",
        "armoured_recruit": "armo", "motorbike": "moto", "buggy": "bugg", "van": "van",
        "mrap": "mrap", "ifv": "ifv", "old_tank": "oldt", "modern_tank": "mode",
        "recon_uav": "uav", "fpv": "fpv", "one_way_drone": "shahed", "helicopter": "heli"}

LEVEL_NAMES = {1: "recruits + regulars", 2: "+ buggies/motorbikes", 3: "+ special forces",
               4: "+ armour (old tank, IFV)", 5: "Shahed raid level", 6: "mixed ground peak",
               7: "mostly air: Shahed + FPV", 8: "everything"}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def level_of(wave):
    return (wave - 1) // 5 + 1


def wave_makeup():
    by_wave = defaultdict(list)
    for r in read_csv(WAVES):
        by_wave[int(r["wave"])].append(r)
    out = {}
    for w, rs in by_wave.items():
        parts, total = [], 0
        for r in rs:
            u, c = r["unit"], int(r["count"])
            total += c
            g = r["group"]
            parts.append(f"{c} {ABBR.get(u, u)}" + (f" ({g})" if g != "main" else ""))
        out[w] = (", ".join(parts), total)
    return out


def analyze_set(setname):
    rpath = os.path.join(RUNS, setname + ".runs.csv")
    if not os.path.exists(rpath):
        return
    runs = read_csv(rpath)
    wt = read_csv(os.path.join(RUNS, setname + ".wave_times.csv"))
    wty = read_csv(os.path.join(RUNS, setname + ".wave_types.csv"))
    units = read_csv(os.path.join(RUNS, setname + ".units.csv"))
    ok = [r for r in runs if not r["error"]]
    n = len(ok)
    makeup = wave_makeup()

    # per-level and per-wave aggregation over wave_times
    lvl = {L: {"reach": 0, "held": 0, "line": [], "waves": []} for L in range(1, 9)}
    per_wave = defaultdict(lambda: {"fought": 0, "held": 0, "spawned": 0, "killed": 0, "crossed": 0,
                                    "line": [], "dur": []})
    for r in wt:
        w = int(r["wave"])
        L = level_of(w)
        pw = per_wave[w]
        pw["fought"] += 1
        pw["spawned"] += int(r["spawned"]); pw["killed"] += int(r["killed"]); pw["crossed"] += int(r["crossed"])
        pw["line"].append(float(r["line_damage"]))
        pw["dur"].append(float(r["duration_s"]))
        held = int(r["killed"]) >= 0 and int(r["crossed"]) * 0 == 0  # placeholder, replaced below
        lvl[L]["waves"].append(w)
    # held = the run reached the next wave (last_wave >= w)
    last = {int(r["run_id"]): int(r["last_wave"]) for r in ok}
    for r in wt:
        w = int(r["wave"])
        rid = int(r["run_id"])
        if last.get(rid, 0) >= w:
            per_wave[w]["held"] += 1
    for w in range(1, 41):
        L = level_of(w)
        pw = per_wave[w]
        lvl[L]["reach"] += 1 if pw["fought"] else 0
        lvl[L]["held"] += pw["held"]
        lvl[L]["line"].extend(pw["line"])

    # leaks by type per level
    leaks = {L: defaultdict(lambda: [0, 0, 0, 0.0]) for L in range(1, 9)}
    for r in wty:
        L = level_of(int(r["wave"]))
        a = leaks[L][r["unit"]]
        a[0] += int(r["spawned"]); a[1] += int(r["killed"]); a[2] += int(r["crossed"]); a[3] += float(r["line_damage"])

    os.makedirs(SUM, exist_ok=True)

    # per-level table
    with open(os.path.join(SUM, f"per_level_{setname}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["level", "waves", "make-up (peak wave)", "reach%", "held_waves", "mean_line_per_wave",
                    "spawned", "killed", "crossed", "line_damage", "top leaks (crossed/line)"])
        for L in range(1, 9):
            ws = sorted(set(lvl[L]["waves"]))
            if not ws:
                continue
            peak = ws[-1]
            mk, _ = makeup.get(peak, ("", 0))
            fought = sum(per_wave[x]["fought"] for x in ws)
            held = sum(per_wave[x]["held"] for x in ws)
            sp = sum(per_wave[x]["spawned"] for x in ws)
            ki = sum(per_wave[x]["killed"] for x in ws)
            cr = sum(per_wave[x]["crossed"] for x in ws)
            line = sum(sum(per_wave[x]["line"]) for x in ws)
            top = sorted(leaks[L].items(), key=lambda kv: -(kv[1][2] + kv[1][3]))[:4]
            top_s = "; ".join(f"{ABBR.get(u, u)} {a[2]}/{a[3]:.0f}" for u, a in top if a[2] or a[3])
            w.writerow([L, f"{ws[0]}-{ws[-1]}", mk, f"{100.0 * fought / (n * len(ws)):.0f}" if n else 0,
                        f"{held}/{fought}", f"{mean(lvl[L]['line']):.2f}", sp, ki, cr, f"{line:.1f}", top_s])

    # per-wave table
    with open(os.path.join(SUM, f"per_wave_{setname}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["wave", "level", "make-up", "count", "reach%", "held%", "lost%", "line", "dMean_s"])
        for wv in range(1, 41):
            pw = per_wave[wv]
            if not pw["fought"]:
                continue
            mk, cnt = makeup.get(wv, ("", 0))
            lost = (pw["spawned"] - pw["killed"]) / pw["spawned"] if pw["spawned"] else 0
            w.writerow([wv, level_of(wv), mk, cnt, f"{100.0 * pw['fought'] / n:.0f}",
                        f"{100.0 * pw['held'] / pw['fought']:.0f}", f"{100 * lost:.1f}",
                        f"{mean(pw['line']):.2f}", f"{mean(pw['dur']):.1f}"])

    # progress distribution
    lasts = [int(r["last_wave"]) for r in ok]
    with open(os.path.join(SUM, f"progress_{setname}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["metric", "value"])
        w.writerow(["n", n])
        w.writerow(["mean_last_wave", f"{mean(lasts):.2f}"])
        w.writerow(["median_last_wave", statistics.median(lasts)])
        w.writerow(["min", min(lasts)])
        w.writerow(["max", max(lasts)])
        w.writerow(["reached_40", sum(1 for x in lasts if x >= 40)])
        by_level = defaultdict(int)
        for x in lasts:
            by_level[min(8, level_of(x + 1) if x < 40 else 8)] += 1
        for L in range(1, 9):
            w.writerow([f"died_in_L{L}", by_level.get(L, 0)])

    # leaks per level per type (long format)
    with open(os.path.join(SUM, f"leaks_{setname}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["level", "unit", "spawned", "killed", "crossed", "line_damage"])
        for L in range(1, 9):
            for u, a in sorted(leaks[L].items()):
                if a[0]:
                    w.writerow([L, u, a[0], a[1], a[2], f"{a[3]:.1f}"])

    # defenders (tier list input)
    defs = defaultdict(lambda: [0, 0, 0.0, 0.0, 0.0])
    for r in units:
        if r["run_id"] not in {str(x) for x in last}:
            continue
        a = defs[r["unit"]]
        a[0] += int(r["spawned"]); a[1] += int(r["killed"])
        a[2] += float(r["damage_dealt"]); a[3] += float(r["damage_taken"]); a[4] += float(r["line_damage"])
    with open(os.path.join(SUM, f"defenders_{setname}.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["unit", "placed", "kills", "damage_dealt", "damage_taken", "line_damage_dealt"])
        for u, a in sorted(defs.items(), key=lambda kv: -kv[1][2]):
            w.writerow([u, a[0], a[1], f"{a[2]:.0f}", f"{a[3]:.0f}", f"{a[4]:.1f}"])


def compare():
    """Paired-by-seed comparison of the sets."""
    sets = {}
    for f in os.listdir(RUNS):
        if f.endswith(".runs.csv"):
            sets[f[:-9]] = read_csv(os.path.join(RUNS, f))
    os.makedirs(SUM, exist_ok=True)
    pairs = [("prepare_x1", "prepare_blind_x1"), ("prepare_x5", "prepare_blind_x5"),
             ("prepare_x1", "prepfixed_x1"), ("prepare_x5", "prepfixed_x5"),
             ("prepare_x1", "dumb_x1"), ("prepare_x1", "smart_x1"),
             ("prepare_x5", "dumb_x5"), ("prepare_x5", "smart_x5"),
             ("prepare_rich200_x1", "prepare_x1"), ("prepare_rich400_x1", "prepare_x1")]

    def by_seed(rows):
        return {int(r["seed"]): int(r["last_wave"]) for r in rows if not r["error"]}

    with open(os.path.join(SUM, "compare.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["a", "b", "n_pairs", "mean_a", "mean_b", "mean_diff", "paired_se", "reached40_a", "reached40_b"])
        for a, b in pairs:
            if a not in sets or b not in sets:
                continue
            A, B = by_seed(sets[a]), by_seed(sets[b])
            common = sorted(set(A) & set(B))
            if not common:
                continue
            diffs = [A[s] - B[s] for s in common]
            se = statistics.stdev(diffs) / len(diffs) ** 0.5 if len(diffs) > 1 else 0.0
            w.writerow([a, b, len(common), f"{mean([A[s] for s in common]):.2f}",
                        f"{mean([B[s] for s in common]):.2f}", f"{mean(diffs):+.2f}", f"{se:.2f}",
                        sum(1 for s in common if A[s] >= 40), sum(1 for s in common if B[s] >= 40)])


def main():
    args = sys.argv[1:]
    sets = args or sorted(f[:-9] for f in os.listdir(RUNS)
                          if f.endswith(".runs.csv") and os.path.exists(os.path.join(RUNS, f)))
    for s in sets:
        analyze_set(s)
        print("analyzed", s)
    compare()
    print("compare.csv written")


if __name__ == "__main__":
    main()
