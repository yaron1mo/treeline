#!/usr/bin/env python3
"""Issue #171: aggregate the raw runs in runs/ into the report tables (runs/summary/*.csv).

    python3 docs/balance/mistral/waves-v1/analyze.py

Reads runs/<set>.{runs,wave_times,wave_types,step_times}.csv and the proposed waves.csv,
writes runs/summary/:
  per_wave_<pace>.csv      per-wave table of the base set (make-up, count, reach%, held%,
                           lost%, line, dMean, dP90, mass/threat leaked)
  level_time.csv           level time for 10 and 15 waves (game time + 10 s build per wave)
  tier_list_<pace>.csv     with/without node pairs, value per star, S-D tiers
  next_wave_value.csv      base (next-wave node first) vs nonext (never), paired by seed
  fort_value.csv           base (fort=6 on coming lanes) vs nofort (fort=0), paired by seed
  step_times.csv           ms/step at the largest peaks
"""

import csv
import os
import statistics
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
SUM = os.path.join(RUNS, "summary")
WAVES = os.path.join(HERE, "waves.csv")
NODES_TEST = os.path.join(HERE, "meta_nodes_test.csv")

ABBR = {"recruit": "recr", "regular": "regu", "special_forces": "spec", "commander": "comm",
        "armoured_recruit": "armo", "motorbike": "moto", "buggy": "bugg", "van": "van",
        "mrap": "mrap", "ifv": "ifv", "old_tank": "oldt", "modern_tank": "mode",
        "recon_uav": "uav", "fpv": "fpv", "one_way_drone": "one", "helicopter": "heli"}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def p90(xs):
    if not xs:
        return 0.0
    s = sorted(xs)
    return s[min(len(s) - 1, int(0.9 * len(s)))]


def wave_makeup():
    rows = read_csv(WAVES)
    by_wave = defaultdict(list)
    for r in rows:
        w = int(r["wave"])
        by_wave[w].append(r)
    out = {}
    for w, rs in by_wave.items():
        parts = []
        total = 0
        for r in rs:
            u, c = r["unit"], int(r["count"])
            total += c
            g = r["group"]
            label = ABBR.get(u, u)
            parts.append(f"{c} {label}" + (f" ({g})" if g != "main" else ""))
        out[w] = (", ".join(parts), total)
    return out


def per_wave(setname):
    runs = read_csv(os.path.join(RUNS, setname + ".runs.csv"))
    wt = read_csv(os.path.join(RUNS, setname + ".wave_times.csv"))
    wty = read_csv(os.path.join(RUNS, setname + ".wave_types.csv"))
    makeup = wave_makeup()
    n = len(runs)
    last = {int(r["run_id"]): int(r["last_wave"]) for r in runs}
    by_wave = defaultdict(list)
    for r in wt:
        by_wave[int(r["wave"])].append(r)
    types_by_wave = defaultdict(list)
    for r in wty:
        types_by_wave[int(r["wave"])].append(r)
    rows = []
    for w in sorted(by_wave):
        fought = by_wave[w]
        nfight = len(fought)
        lost_here = sum(1 for r in fought if last[int(r["run_id"])] < w)
        spawned = sum(int(r["spawned"]) for r in fought)
        killed = sum(int(r["killed"]) for r in fought)
        line = mean([float(r["line_damage"]) for r in fought])
        dur = [float(r["duration_s"]) for r in fought]
        mass_cross = sum(int(r["crossed"]) for r in types_by_wave[w] if r["group"] == "main")
        mass_ld = sum(float(r["line_damage"]) for r in types_by_wave[w] if r["group"] == "main")
        thr_cross = sum(int(r["crossed"]) for r in types_by_wave[w] if r["group"] != "main")
        thr_ld = sum(float(r["line_damage"]) for r in types_by_wave[w] if r["group"] != "main")
        mk, count = makeup.get(w, ("", 0))
        rows.append({
            "wave": w, "make-up": mk, "count": count,
            "reach%": round(100.0 * nfight / n, 1),
            "held%": round(100.0 * (nfight - lost_here) / nfight, 1),
            "lost here%": round(100.0 * lost_here / nfight, 1),
            "lost%": round(100.0 * (spawned - killed) / spawned, 1) if spawned else 0.0,
            "line": round(line, 2), "dMean s": round(mean(dur), 1), "dP90 s": round(p90(dur), 1),
            "mass crossed": mass_cross, "mass line": round(mass_ld, 1),
            "threat crossed": thr_cross, "threat line": round(thr_ld, 1),
        })
    return rows, runs, wt


def write_rows(name, rows):
    os.makedirs(SUM, exist_ok=True)
    keys = list(rows[0].keys()) if rows else []
    with open(os.path.join(SUM, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def level_time(setname):
    runs = read_csv(os.path.join(RUNS, setname + ".runs.csv"))
    wt = read_csv(os.path.join(RUNS, setname + ".wave_times.csv"))
    dur = defaultdict(dict)
    for r in wt:
        dur[int(r["run_id"])][int(r["wave"])] = float(r["duration_s"])
    out = []
    for k in (10, 15):
        vals = []
        for r in runs:
            rid = int(r["run_id"])
            if max(dur[rid], default=0) >= k:   # the run reached wave k
                vals.append(sum(dur[rid][w] for w in range(1, k + 1)) + 10 * k)
        out.append({"set": setname, "waves": k, "runs": len(vals),
                    "game_time_mean_s": round(mean(vals), 1),
                    "min_mean": round(mean(vals) / 60, 2),
                    "p90_s": round(p90(vals), 1)})
    return out


def paired(set_a, set_b, phase_a="base"):
    a = {int(r["seed"]): r for r in read_csv(os.path.join(RUNS, set_a + ".runs.csv")) if r["phase"] == phase_a}
    b = {int(r["seed"]): r for r in read_csv(os.path.join(RUNS, set_b + ".runs.csv")) if r["phase"] == "base"}
    rows = []
    for s in sorted(set(a) & set(b)):
        rows.append({"seed": s, "last_wave_a": int(a[s]["last_wave"]), "last_wave_b": int(b[s]["last_wave"]),
                     "line_a": float(a[s]["line_damage"]), "line_b": float(b[s]["line_damage"]),
                     "game_time_a": float(a[s]["game_time_s"]), "game_time_b": float(b[s]["game_time_s"])})
    return rows


def tier_list(pace):
    nodes = []
    for r in read_csv(NODES_TEST):
        if r["node"] not in nodes:
            nodes.append(r["node"])
    by_id = {r["node"]: r for r in read_csv(NODES_TEST)}
    runs = read_csv(os.path.join(RUNS, pace + "_tier.runs.csv"))
    rows = []
    for nid in nodes:
        withr = {int(r["seed"]): int(r["last_wave"]) for r in runs if r["phase"] == f"with_{nid}"}
        witho = {int(r["seed"]): int(r["last_wave"]) for r in runs if r["phase"] == f"without_{nid}"}
        seeds = sorted(set(withr) & set(witho))
        diffs = [withr[s] - witho[s] for s in seeds]
        m = mean(diffs)
        var = sum((d - m) ** 2 for d in diffs) / (len(diffs) - 1) if len(diffs) > 1 else 0.0
        se = (var ** 0.5) / (len(diffs) ** 0.5) if diffs else 0.0
        effects = by_id[nid]["effect"]
        sim_effect = effects != "none"
        cost = max(1, 2 * int(by_id[nid]["tier"]) - 1)
        v = m if sim_effect else 0.0
        rows.append({"set": pace, "node": nid, "branch": by_id[nid]["branch"], "name": by_id[nid]["name"],
                     "row": by_id[nid]["tier"], "star_cost": cost, "effects": effects,
                     "sim_effect": sim_effect, "mean_with": round(mean([withr[s] for s in seeds]), 3),
                     "mean_without": round(mean([witho[s] for s in seeds]), 3),
                     "value_waves": round(m, 3), "value_per_star": round(v / cost, 4),
                     "paired_se": round(se, 3), "measurable": sim_effect})
    meas = sorted([r for r in rows if r["measurable"]], key=lambda x: (-x["value_per_star"], x["node"]))
    n = len(meas)
    for i, r in enumerate(meas):
        r["tier"] = "SABCD"[min(4, i * 5 // n)] if n else "D"
    for r in rows:
        if not r["measurable"]:
            r["tier"] = ""
    return rows


def step_summary():
    rows = []
    for pace in ("x1", "x5"):
        st = read_csv(os.path.join(RUNS, pace + "_base.step_times.csv"))
        by_wave = defaultdict(list)
        for r in st:
            by_wave[int(r["wave"])].append(r)
        for w in sorted(by_wave):
            rs = by_wave[w]
            rows.append({"set": pace + "_base", "wave": w, "runs": len(rs),
                         "peak_alive_max": max(int(r["peak_alive"]) for r in rs),
                         "ms_per_step_mean": round(mean([float(r["ms_per_step"]) for r in rs]), 4),
                         "ms_per_step_max": round(max(float(r["ms_per_step"]) for r in rs), 4)})
    return rows


def main():
    os.makedirs(SUM, exist_ok=True)
    for pace in ("x1", "x5"):
        pw, runs, wt = per_wave(pace + "_base")
        write_rows(f"per_wave_{pace}.csv", pw)
        lw = sum(int(r["last_wave"]) for r in runs) / len(runs)
        med = statistics.median(int(r["last_wave"]) for r in runs)
        print(f"{pace}_base: {len(runs)} runs, mean last wave {lw:.2f} (median {med}, max {max(int(r['last_wave']) for r in runs)})")
        write_rows(f"level_time_{pace}.csv", level_time(pace + "_base"))
        write_rows(f"tier_list_{pace}.csv", tier_list(pace))
    for pace in ("x1", "x5"):
        nw = paired(pace + "_base", pace + "_nonext")
        write_rows(f"next_wave_value_{pace}.csv", nw)
        d = [r["last_wave_a"] - r["last_wave_b"] for r in nw]
        print(f"{pace}: next-wave node bought first vs never: mean diff {mean(d):+.3f} waves over {len(d)} seeds")
        fv = paired(pace + "_base", pace + "_nofort")
        write_rows(f"fort_value_{pace}.csv", fv)
        d = [r["last_wave_a"] - r["last_wave_b"] for r in fv]
        print(f"{pace}: structures on coming lanes vs none: mean diff {mean(d):+.3f} waves over {len(d)} seeds")
    write_rows("step_times.csv", step_summary())
    print("summary written to", os.path.relpath(SUM, ROOT := os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))))


if __name__ == "__main__":
    main()
