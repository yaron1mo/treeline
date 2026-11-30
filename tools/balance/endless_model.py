#!/usr/bin/env python3
"""Endless-wave balance model (issue #83, decided by Yaroslav 2026-11-30).

One command runs the whole model:

    python3 tools/balance/endless_model.py            # full run (waves, build, search, metrics, report)
    python3 tools/balance/endless_model.py --quick    # small test run (few runs, fewer waves)

What it does:
1. Makes the endless waves with the current wave generator (tools/balance/make_waves.py), past wave 20,
   into tools/balance/endless_waves.csv (fixed seed; waves 1-20 keep the target_curve.csv ratios, waves past
   20 grow the threat budget by target_growth_past_20 per wave; target_scale multiplies every wave
   target - the model's difficulty-curve lever, tuned so the scripted strategies reach about wave 15-25).
2. Builds the C# harness (tools/balance/EndlessModel.cs over Treeline.Sim; Mono mcs when available, else dotnet).
3. Runs the bots on the one main map (Forest belts): 4 scripted strategies, then a random search of
   random_runs random squads + node orders (fixed seeds), then evo_generations evolutionary generations
   (keep the best evo_keep_share, mix and mutate), then ablation pairs for every base node.
4. Writes every run to CSV and the imbalance metrics + report to docs/balance/endless-model/.

Rules of the model (issue #83): 1 map; endless waves, result = last wave held; base points per wave held;
base nodes bought every 5 waves from unity/Assets/Data/meta_nodes.csv through the Sim's MetaTree (#85;
cost = tier, costs are the balance parameters under test; unlock nodes gate units, stat nodes change the
live unit table); the howitzer support call from wave 1 (not a node; Battle.TryCallSupport); engineering
structures (trench, wire, hedgehogs) via Battle.TryBuild; defence units read from units.csv, so new units
join without a code change. Model parameters live in tools/balance/endless_rules.csv. No unit value is changed.
"""

import argparse
import csv
import math
import os
import random
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "unity", "Assets", "Data")
TOOLS = os.path.join(ROOT, "tools", "balance")
OUTDIR = os.path.join(ROOT, "docs", "balance", "endless-model")
BUILD = os.path.join(ROOT, "build", "endless")
WAVES_CSV = os.path.join(TOOLS, "endless_waves.csv")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_config():
    cfg = {}
    for r in read_csv(os.path.join(TOOLS, "endless_rules.csv")):
        v = r["value"]
        try:
            cfg[r["key"]] = float(v) if "." in v else int(v)
        except ValueError:
            cfg[r["key"]] = v
    return cfg


def reward_of(units, uid):
    u = units[uid]
    v = (u.get("reward_value") or "").strip()
    return float(v) if v else float(u.get("threat_value") or 0)


def load_nodes(path):
    """meta_nodes.csv (#85 format): one row per effect, a node may have several rows. Returns the unique
    node ids in file order and a dict id -> {branch, tier, requires, cost} (cost empty = tier)."""
    nodes, by_id = [], {}
    for r in read_csv(path):
        nid = r["node"].strip()
        if not nid or nid in by_id:
            continue
        cost = r["cost"].strip()
        by_id[nid] = {"branch": r["branch"].strip(), "tier": int(r["tier"]),
                      "requires": r["requires"].strip(),
                      "cost": float(cost) if cost else float(r["tier"])}
        nodes.append(nid)
    return nodes, by_id


def endless_targets(cfg):
    """Target defence cost per wave: waves 1-20 keep the target_curve.csv ratio rule (money before the wave
    over wave cost, money = start_budget + wave_income + kill_reward_share x rewards of earlier waves);
    waves past 20 grow by target_growth_past_20."""
    units = {r["id"]: r for r in read_csv(os.path.join(DATA, "units.csv"))}
    rules = {}
    for r in read_csv(os.path.join(DATA, "battle_rules.csv")):
        try:
            rules[r["key"]] = float(r["value"])
        except ValueError:
            pass
    rewards = {}
    for r in read_csv(os.path.join(DATA, "waves.csv")):
        w = int(r["wave"])
        rewards[w] = rewards.get(w, 0.0) + int(r["count"]) * reward_of(units, r["unit"])
    curve = []
    for r in read_csv(os.path.join(TOOLS, "target_curve.csv")):
        if r["wave_from"].isdigit():
            curve.append((int(r["wave_from"]), int(r["wave_to"]), float(r["min_ratio"]), float(r["max_ratio"] or 0)))
    n = int(cfg["max_waves"])
    growth = float(cfg["target_growth_past_20"])
    scale = float(cfg.get("target_scale", 1.0))
    targets = {}
    money = rules["start_budget"]
    for w in range(1, min(20, n) + 1):
        ratio = None
        for a, b, lo, hi in curve:
            if a <= w <= b:
                ratio = (lo + hi) / 2 if hi else lo
        if ratio is None:
            sys.exit(f"target_curve.csv has no ratio for wave {w}")
        targets[w] = money / ratio
        money += rules["wave_income"] + rules["kill_reward_share"] * rewards.get(w, 0.0)
    for w in range(21, n + 1):
        targets[w] = targets[20] * growth ** (w - 20)
    if scale != 1.0:
        targets = {w: t * scale for w, t in targets.items()}
    return targets


def ensure_waves(cfg, force=False):
    if os.path.exists(WAVES_CSV) and not force:
        return
    targets = endless_targets(cfg)
    tl = ",".join(str(round(targets[w])) for w in sorted(targets))
    n = int(cfg["max_waves"])
    seed = int(cfg["wave_seed"])
    cmd = [sys.executable, os.path.join(TOOLS, "make_waves.py"),
           os.path.join(DATA, "units.csv"), WAVES_CSV,
           f"waves={n}", f"seed={seed}", f"targets={tl}"]
    print("making endless waves:", " ".join(cmd[:2]) + f" waves={n} seed={seed}", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit("make_waves.py failed:\n" + r.stdout + r.stderr)
    for line in r.stdout.strip().splitlines():
        print("  " + line, flush=True)


def build_harness(force=False):
    """Compile EndlessModel.cs with Mono when available (CI), else with the local dotnet SDK.
    Returns the command prefix that runs the harness."""
    sim = os.path.join(ROOT, "unity", "Assets", "Scripts", "Sim")
    srcs = [os.path.join(sim, f) for f in os.listdir(sim) if f.endswith(".cs")]
    srcs += [os.path.join(TOOLS, "Routes.cs"), os.path.join(TOOLS, "EndlessModel.cs")]
    os.makedirs(BUILD, exist_ok=True)
    mcs = shutil.which("mcs")
    mono = shutil.which("mono")
    if mcs and mono:
        exe = os.path.join(BUILD, "endless-model.exe")
        if force or not os.path.exists(exe) or any(os.path.getmtime(s) > os.path.getmtime(exe) for s in srcs):
            subprocess.run([mcs, "-langversion:latest", "-nowarn:0649,0169,0414", "-out:" + exe] + srcs, check=True)
        return [mono, exe]
    dotnet = shutil.which("dotnet") or (os.path.exists(r"C:\Program Files\dotnet\dotnet") and r"C:\Program Files\dotnet\dotnet")
    if not dotnet:
        sys.exit("no C# compiler found: need mcs+mono or dotnet")
    ver = subprocess.run([dotnet, "--version"], capture_output=True, text=True).stdout.strip()
    major, minor = ver.split(".")[:2]
    tfm = f"net{major}.{minor}"
    csproj = os.path.join(BUILD, "endless.csproj")
    with open(csproj, "w", encoding="utf-8") as fh:
        fh.write(f"""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>{tfm}</TargetFramework>
    <EnableDefaultCompileItems>false</EnableDefaultCompileItems>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <AssemblyName>endless-model</AssemblyName>
  </PropertyGroup>
  <ItemGroup>
    <Compile Include="../../unity/Assets/Scripts/Sim/*.cs" />
    <Compile Include="../../tools/balance/Routes.cs" />
    <Compile Include="../../tools/balance/EndlessModel.cs" />
  </ItemGroup>
</Project>
""")
    dll = os.path.join(BUILD, "bin", "Release", tfm, "endless-model.dll")
    if force or not os.path.exists(dll) or any(os.path.getmtime(s) > os.path.getmtime(dll) for s in srcs):
        subprocess.run([dotnet, "build", csproj, "-c", "Release", "-v", "q"], check=True, cwd=ROOT)
    return [dotnet, dll]


def run_harness(runner, rows, tag, cfg):
    """Write the run list, run the harness once, return the result rows (list of dicts)."""
    runs_path = os.path.join(BUILD, f"runs-{tag}.csv")
    out_prefix = os.path.join(BUILD, f"out-{tag}")
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort"])
        w.writerows(rows)
    cmd = runner + [ROOT, runs_path, out_prefix,
                    os.path.relpath(WAVES_CSV, ROOT),
                    os.path.relpath(os.path.join(DATA, "meta_nodes.csv"), ROOT),
                    os.path.relpath(os.path.join(TOOLS, "endless_rules.csv"), ROOT),
                    str(int(cfg.get("threads", 0)))]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)
    runs = read_csv(out_prefix + ".runs.csv")
    units = read_csv(out_prefix + ".units.csv")
    for rr in runs:
        rr["squad"] = rr["squad"]  # already there
    return runs, units


# ---- strategies ---------------------------------------------------------------------------

SCRIPTED = {
    "infantry_fort": {
        "squad": ["rifle_squad", "rifle_squad", "grenadier", "anti_tank", "mortar", "air_defence",
                  "marksman", "stugna"],
        "fort": 3,
        "order_head": ["a1", "a2", "a3", "a4", "a5", "a6", "a7", "a8", "a9", "a10"],
    },
    "drones_fpv": {
        "squad": ["bomber_operator", "recon_drone", "fpv_operator", "ew_station", "rifle_squad",
                  "bomber_operator", "fpv_fibre_operator", "grenadier"],
        "fort": 0,
        "order_head": ["d1", "d2", "a1", "a5", "d5", "d6", "d7", "d8", "d9", "d10"],
    },
    "artillery_recon": {
        "squad": ["mortar", "mortar", "anti_tank", "recon_drone", "rifle_squad", "grenadier",
                  "marksman", "sniper"],
        "fort": 1,
        "order_head": ["i1", "i4", "i2", "a2", "a3", "a4", "i9", "i8", "i10", "i7"],
    },
    "mixed": {
        "squad": ["rifle_squad", "grenadier", "mortar", "bomber_operator", "recon_drone", "anti_tank",
                  "fpv_operator", "ew_station"],
        "fort": 1,
        "order_head": ["a2", "d1", "i1", "a1", "d2", "a5", "d5", "a3", "d8", "a4"],
    },
}


def node_order(head, all_nodes):
    seen = list(head)
    rest = [n for n in all_nodes if n not in seen]
    return seen + rest


def scripted_rows(all_nodes, defence_ids, cfg):
    rows = []
    rid = 1
    for name, s in SCRIPTED.items():
        for seed in range(1, int(cfg["scripted_seeds"]) + 1):
            rows.append([rid, "scripted", name, seed, "|".join(s["squad"]),
                         ">".join(node_order(s["order_head"], all_nodes)), s["fort"]])
            rid += 1
    return rows


def random_rows(all_nodes, defence_ids, cfg, start_rid, rng):
    rows = []
    rid = start_rid
    for i in range(int(cfg["random_runs"])):
        size = rng.randint(int(cfg["base_slots"]), int(cfg["base_slots"]) + 2)
        squad = [rng.choice(defence_ids) for _ in range(size)]
        order = all_nodes[:]
        rng.shuffle(order)
        fort = rng.choice([0, 0, 0, 1, 2, 3])
        rows.append([rid, "random", "random", 1000 + i, "|".join(squad), ">".join(order), fort])
        rid += 1
    return rows


def evolve(rng, parents, all_nodes, defence_ids, cfg, gen, start_rid):
    """Keep the best evo_keep_share of the last generation, mix and mutate the rest of the population."""
    keep = max(1, math.ceil(len(parents) * float(cfg["evo_keep_share"])))
    elites = sorted(parents, key=lambda r: (-int(r["last_wave"]), float(r["cost_spent"]), int(r["run_id"])))[:keep]
    pop = int(cfg["evo_population"])
    rows = []
    rid = start_rid
    # elites carry over unchanged
    for e in elites:
        rows.append([rid, f"evo{gen}", e["strategy"], int(e["seed"]) + 100 * gen, e["squad"], e["node_order"], int(e["fort"])])
        rid += 1
    while len(rows) < pop:
        a, b = rng.sample(elites, 2) if len(elites) >= 2 else (elites[0], elites[0])
        # mix the squads: length of one parent, each position from either parent
        la, lb = a["squad"].split("|"), b["squad"].split("|")
        if rng.random() < 0.5:
            la, lb = lb, la
        squad = [(la[i] if i < len(la) else lb[i]) if rng.random() < 0.5 else (lb[i] if i < len(lb) else la[i])
                 for i in range(len(la))]
        if rng.random() < 0.25:  # mutate: replace one unit
            squad[rng.randrange(len(squad))] = rng.choice(defence_ids)
        # mix the node orders: per position from either parent, then append the missing nodes
        oa, ob = a["node_order"].split(">"), b["node_order"].split(">")
        order = []
        for i in range(max(len(oa), len(ob))):
            pick = (oa[i] if i < len(oa) else None) if rng.random() < 0.5 else (ob[i] if i < len(ob) else None)
            if pick and pick not in order:
                order.append(pick)
        for n in all_nodes:
            if n not in order:
                order.append(n)
        if rng.random() < 0.25 and len(order) > 2:  # mutate: move one node
            i, j = rng.randrange(len(order)), rng.randrange(len(order))
            order[i], order[j] = order[j], order[i]
        fort = int(a["fort"]) if rng.random() < 0.5 else int(b["fort"])
        if rng.random() < 0.1:
            fort = max(0, min(3, fort + rng.choice([-1, 1])))
        rows.append([rid, f"evo{gen}", "evo", 2000 + gen * 1000 + len(rows), "|".join(squad), ">".join(order), fort])
        rid += 1
    return rows


def ablation_rows(base_row, all_nodes, nodes_by_id, cfg, start_rid):
    """For every node: the base strategy's order with the node (and its requires) first, vs the base order
    without the node. Same squad, same seeds."""
    rows = []
    rid = start_rid
    base_order = base_row[5].split(">")
    base_squad, base_fort, base_strategy = base_row[4], base_row[6], base_row[2]

    def requires_chain(nid):
        out = []
        stack = [nid]
        while stack:
            x = stack.pop()
            if x in out:
                continue
            out.append(x)
            stack.extend(nodes_by_id[x]["requires"].split() if nodes_by_id[x]["requires"] else [])
        return out

    for nid in all_nodes:
        chain = [c for c in requires_chain(nid) if c != nid]
        with_order = chain + [nid] + [n for n in base_order if n not in chain and n != nid]
        without_order = [n for n in base_order if n != nid]
        for seed in range(1, int(cfg["ablation_seeds"]) + 1):
            rows.append([rid, f"abl_with_{nid}", base_strategy, seed, base_squad, ">".join(with_order), base_fort])
            rid += 1
        for seed in range(1, int(cfg["ablation_seeds"]) + 1):
            rows.append([rid, f"abl_without_{nid}", base_strategy, seed, base_squad, ">".join(without_order), base_fort])
            rid += 1
    return rows


# ---- metrics -------------------------------------------------------------------------------

def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def metrics(cfg, all_runs, all_units, all_nodes, nodes_by_id, defence_ids, units_csv):
    build_cost = {r["id"]: float(r["build_cost"] or 0) for r in units_csv}
    non_abl = [r for r in all_runs if not r["phase"].startswith("abl_")]

    # 1. spread of the last wave between the 4 scripted strategies
    spread = []
    for name in SCRIPTED:
        lw = [int(r["last_wave"]) for r in non_abl if r["phase"] == "scripted" and r["strategy"] == name]
        if lw:
            spread.append({"strategy": name, "runs": len(lw), "mean_last_wave": round(mean(lw), 2),
                           "max_last_wave": max(lw), "mean_cost_spent": round(mean([float(r["cost_spent"]) for r in non_abl if r["phase"] == "scripted" and r["strategy"] == name]), 1)})
    best = max(spread, key=lambda s: s["mean_last_wave"]) if spread else None
    if best:
        for s in spread:
            s["ratio_to_best"] = round(s["mean_last_wave"] / best["mean_last_wave"], 3) if best["mean_last_wave"] else 0
        others = [s["mean_last_wave"] for s in spread if s is not best]
        spread_flag = bool(others) and all(best["mean_last_wave"] > 1.3 * o for o in others)
    else:
        spread_flag = False

    # 2. pick rate of each unit and each node in the top 10% runs
    n_top = max(1, math.ceil(0.10 * len(non_abl)))
    top = sorted(non_abl, key=lambda r: (-int(r["last_wave"]), float(r["cost_spent"]), int(r["run_id"])))[:n_top]
    pick = []
    for u in defence_ids:
        rate = mean([1 if u in r["squad"].split("|") else 0 for r in top])
        pick.append({"kind": "unit", "id": u, "pick_rate_top10": round(rate, 3),
                     "flag": "always" if rate > 0.90 else ("never" if rate < 0.05 else "")})
    for n in all_nodes:
        rate = mean([1 if n in r["nodes_bought"].split("|") else 0 for r in top])
        pick.append({"kind": "node", "id": n, "pick_rate_top10": round(rate, 3),
                     "flag": "always" if rate > 0.90 else ("never" if rate < 0.05 else "")})

    # 3. node value per point (ablation: last wave with the node minus without it, divided by its cost)
    node_value = []
    for nid in all_nodes:
        cost = float(nodes_by_id[nid]["cost"])
        withr = [int(r["last_wave"]) for r in all_runs if r["phase"] == f"abl_with_{nid}"]
        without = [int(r["last_wave"]) for r in all_runs if r["phase"] == f"abl_without_{nid}"]
        bought = mean([1 if nid in r["nodes_bought"].split("|") else 0 for r in all_runs if r["phase"] == f"abl_with_{nid}"]) if withr else 0
        if withr and without:
            v = (mean(withr) - mean(without)) / cost if cost else 0.0
            node_value.append({"node": nid, "branch": nodes_by_id[nid]["branch"], "cost": cost,
                               "mean_with": round(mean(withr), 2), "mean_without": round(mean(without), 2),
                               "value_per_point": round(v, 3), "bought_in_with_runs": round(bought, 2)})
    vals = sorted(v["value_per_point"] for v in node_value)
    med = vals[len(vals) // 2] if vals else 0.0
    for v in node_value:
        # ablation noise: at ablation_seeds seeds a difference of one wave is within noise; flag only
        # clearly harmful (< -0.5 wave per point) or, when the median is positive, > 3x the median
        v["flag"] = ""
        if v["value_per_point"] < -0.5:
            v["flag"] = "too_weak_for_cost"
        elif med > 0 and v["value_per_point"] > 3 * med:
            v["flag"] = "too_strong_for_cost"

    # 4. unit damage per cost (all runs): damage dealt by the unit type / build cost of the units placed
    dmg, cost, shots = {}, {}, {}
    for r in all_units:
        u = r["unit"]
        if u not in build_cost:
            continue
        dmg[u] = dmg.get(u, 0.0) + float(r["damage_dealt"])
        cost[u] = cost.get(u, 0.0) + int(r["spawned"]) * build_cost[u]
        shots[u] = shots.get(u, 0) + int(r["shots_fired"])
    dpc = []
    for u in defence_ids:
        if cost.get(u, 0) > 0:
            dpc.append({"unit": u, "damage_dealt": round(dmg[u], 1), "cost_placed": round(cost[u], 1),
                        "shots_fired": shots.get(u, 0),
                        "damage_per_cost": round(dmg[u] / cost[u], 3)})
    dvals = sorted(d["damage_per_cost"] for d in dpc)
    dmed = dvals[len(dvals) // 2] if dvals else 0.0
    for d in dpc:
        r = d["damage_per_cost"] / dmed if dmed else 0
        d["ratio_to_median"] = round(r, 2)
        # a unit that never fired (no target in the waves reached, e.g. air defence before the first
        # helicopter) is not an imbalance candidate, only a table row
        d["flag"] = ("outlier_high" if r > 2 else ("outlier_low" if r < 0.5 else "")) if d["shots_fired"] > 0 else ""

    # 5. the ONE largest imbalance: the flagged item with the largest relative deviation
    cands = []
    if spread_flag and best:
        others = [s["mean_last_wave"] for s in spread if s is not best]
        cands.append(("strategy_spread", best["mean_last_wave"] / max(mean(others), 1e-9), best["strategy"],
                      f"best scripted strategy {best['strategy']} mean last wave {best['mean_last_wave']} vs "
                      f"{round(mean(others), 2)} for the others (ratio {best['mean_last_wave']/max(mean(others),1e-9):.2f})"))
    for v in node_value:
        if v["flag"] == "too_strong_for_cost":
            cands.append(("node_strong", v["value_per_point"] / max(med, 1e-9), v["node"],
                          f"node {v['node']} value per point {v['value_per_point']} vs median {med} (cost {v['cost']:.0f})"))
        if v["flag"] == "too_weak_for_cost":
            cands.append(("node_weak", abs(v["value_per_point"]) + 1, v["node"],
                          f"node {v['node']} value per point {v['value_per_point']} (below -0.5, cost {v['cost']:.0f})"))
    for d in dpc:
        if d["flag"] == "outlier_high":
            cands.append(("unit_high", d["ratio_to_median"], d["unit"],
                          f"unit {d['unit']} damage per cost {d['damage_per_cost']} = {d['ratio_to_median']}x the median {dmed}"))
        elif d["flag"] == "outlier_low":
            cands.append(("unit_low", dmed / max(d["damage_per_cost"], 0.1 * dmed), d["unit"],
                          f"unit {d['unit']} damage per cost {d['damage_per_cost']} = {d['ratio_to_median']}x the median {dmed}"))
    largest = max(cands, key=lambda c: c[1]) if cands else None

    return {"spread": spread, "spread_flag": spread_flag, "best_strategy": best,
            "top_n": n_top, "top_total": len(non_abl), "pick": pick, "node_value": node_value, "node_median": round(med, 3),
            "unit_dpc": dpc, "unit_median": round(dmed, 3), "largest": largest}


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_report(cfg, m, elapsed, all_runs):
    os.makedirs(OUTDIR, exist_ok=True)
    L = []
    L.append("# Endless-wave balance model — first report (issue #83)\n")
    n_waves_file = len({g["wave"] for g in read_csv(WAVES_CSV)}) if os.path.exists(WAVES_CSV) else 0
    L.append(f"Generated by `python3 tools/balance/endless_model.py` in {elapsed:.0f}s. "
             f"Map: Forest belts. Waves: endless_waves.csv has {n_waves_file} waves (past wave 20), runs capped at "
             f"max_waves={int(cfg['max_waves'])}, fixed wave seed {int(cfg['wave_seed'])}. "
             f"Wave curve (model only): every wave target x target_scale={cfg.get('target_scale', 1.0)}, "
             f"growth past wave 20 {cfg['target_growth_past_20']} per wave; ablation_seeds={int(cfg['ablation_seeds'])}. "
             f"Runs: see runs.csv. No unit value was changed.\n")

    L.append("## 0. Search progress (mean last wave per phase)\n")
    L.append("| phase | runs | mean last wave | max |")
    L.append("| --- | --- | --- | --- |")
    import collections
    by = collections.defaultdict(list)
    for r in all_runs:
        if not r["phase"].startswith("abl_"):
            by[r["phase"]].append(int(r["last_wave"]))
    for ph in sorted(by):
        L.append(f"| {ph} | {len(by[ph])} | {round(mean(by[ph]), 2)} | {max(by[ph])} |")
    L.append("")

    L.append("## 1. Spread of the last wave between the 4 scripted strategies\n")
    L.append("| strategy | runs | mean last wave | max | mean points spent | ratio to best |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for s in m["spread"]:
        L.append(f"| {s['strategy']} | {s['runs']} | {s['mean_last_wave']} | {s['max_last_wave']} | {s['mean_cost_spent']} | {s['ratio_to_best']} |")
    L.append(f"\nFlag (>30% above the others): **{'YES' if m['spread_flag'] else 'no'}**\n")

    L.append("## 2. Pick rate in the top 10% runs (top {0} of {1} runs)\n".format(m["top_n"], m["top_total"]))
    L.append("| kind | id | pick rate | flag |")
    L.append("| --- | --- | --- | --- |")
    for p in m["pick"]:
        if p["flag"] or p["pick_rate_top10"] >= 0.5:
            L.append(f"| {p['kind']} | {p['id']} | {p['pick_rate_top10']} | {p['flag']} |")
    L.append("")
    L.append("(rows with no flag and rate < 0.5 are omitted; all rows are in pick_rates.csv)\n")

    L.append("## 3. Node value per point (ablation / cost)\n")
    L.append("| node | branch | cost | mean last wave with | without | value per point | bought in with-runs | flag |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for v in sorted(m["node_value"], key=lambda x: -x["value_per_point"]):
        L.append(f"| {v['node']} | {v['branch']} | {v['cost']:.0f} | {v['mean_with']} | {v['mean_without']} | {v['value_per_point']} | {v['bought_in_with_runs']} | {v['flag']} |")
    L.append(f"\nMedian value per point: {m['node_median']}\n")

    L.append("## 4. Unit damage per cost\n")
    L.append("| unit | damage dealt | cost placed | damage per cost | ratio to median | flag |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for d in sorted(m["unit_dpc"], key=lambda x: -x["damage_per_cost"]):
        L.append(f"| {d['unit']} | {d['damage_dealt']} | {d['cost_placed']} | {d['damage_per_cost']} | {d['ratio_to_median']} | {d['flag']} |")
    L.append(f"\nMedian damage per cost: {m['unit_median']}\n")

    L.append("## 5. The ONE largest imbalance\n")
    if m["largest"]:
        kind, score, ident, desc = m["largest"]
        L.append(f"**{desc}** (deviation score {score:.2f})\n")
        if kind == "strategy_spread":
            L.append("Proposed single change: rebalance the weakest strategy's core, not the waves — "
                     "raise the wave-1..5 target growth is a wave change, so instead: give the weakest squad's "
                     "core unit one step in the next unit PR, or lower the cheapest node of its branch by 1 point "
                     "(measured again next run).")
        elif kind == "node_strong":
            L.append(f"Proposed single change: raise the cost of node {ident} by 1 point (from its tier value) "
                     "in unity/Assets/Data/meta_nodes.csv and re-run; the test then tells if it is still picked.")
        elif kind == "node_weak":
            L.append(f"Proposed single change: lower the cost of node {ident} by 1 point in "
                     "unity/Assets/Data/meta_nodes.csv and re-run.")
        else:
            L.append(f"Proposed single change: adjust {ident} in the next duel/balance pass (one value: damage or "
                     "build_cost in units.csv) and re-measure with this model. Not changed in this task.")
    else:
        L.append("No flagged imbalance: all metrics inside the thresholds.\n")
    L.append("")
    with open(os.path.join(OUTDIR, "report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="small test run")
    ap.add_argument("--regen-waves", action="store_true", help="regenerate endless_waves.csv")
    ap.add_argument("--skip-search", action="store_true", help="only scripted strategies + ablation")
    ap.add_argument("--scripted-only", action="store_true", help="only the 4 scripted strategies (curve tuning)")
    args = ap.parse_args()

    cfg = load_config()
    if args.quick:
        cfg.update({"max_waves": 12, "scripted_seeds": 2, "random_runs": 20, "evo_generations": 1,
                    "evo_population": 20, "ablation_seeds": 2})

    t0 = time.time()
    os.makedirs(OUTDIR, exist_ok=True)
    ensure_waves(cfg, force=args.regen_waves)
    runner = build_harness()
    print("harness:", " ".join(runner), flush=True)

    all_nodes, nodes_by_id = load_nodes(os.path.join(DATA, "meta_nodes.csv"))
    units_csv = read_csv(os.path.join(DATA, "units.csv"))
    defence_ids = [r["id"] for r in units_csv
                   if r["side"] == "defence" and r.get("behaviour", "") != "support_call"]

    rng = random.Random(83)   # fixed seed of the search itself
    all_runs, all_units = [], []
    rid = 1

    rows = scripted_rows(all_nodes, defence_ids, cfg)
    rid += len(rows)
    runs, units = run_harness(runner, rows, "scripted", cfg)
    all_runs += runs
    all_units += units

    if args.scripted_only:
        write_csv(os.path.join(OUTDIR, "runs.csv"), all_runs, list(all_runs[0].keys()))
        write_csv(os.path.join(OUTDIR, "units.csv"), all_units, list(all_units[0].keys()))
        by = {}
        for r in all_runs:
            by.setdefault(r["strategy"], []).append(int(r["last_wave"]))
        for k in sorted(by):
            print(f"  {k}: mean last wave {mean(by[k]):.2f} max {max(by[k])} (n={len(by[k])})", flush=True)
        print(f"done in {time.time()-t0:.0f}s: {len(all_runs)} runs -> {OUTDIR}")
        return

    if not args.skip_search:
        rows = random_rows(all_nodes, defence_ids, cfg, rid, rng)
        rid += len(rows)
        runs, units = run_harness(runner, rows, "random", cfg)
        all_runs += runs
        all_units += units
        parents = runs
        for gen in range(1, int(cfg["evo_generations"]) + 1):
            rows = evolve(rng, parents, all_nodes, defence_ids, cfg, gen, rid)
            rid += len(rows)
            runs, units = run_harness(runner, rows, f"evo{gen}", cfg)
            all_runs += runs
            all_units += units
            parents = runs

    # ablation on the best scripted strategy (mean last wave over its seeds)
    scripted = [r for r in all_runs if r["phase"] == "scripted"]
    by_strat = {}
    for r in scripted:
        by_strat.setdefault(r["strategy"], []).append(int(r["last_wave"]))
    best_strat = max(by_strat, key=lambda s: mean(by_strat[s]))
    base = next(r for r in scripted if r["strategy"] == best_strat)
    base_row = [int(base["run_id"]), base["phase"], base["strategy"], int(base["seed"]), base["squad"], base["node_order"], int(base["fort"])]
    rows = ablation_rows(base_row, all_nodes, nodes_by_id, cfg, rid)
    rid += len(rows)
    runs, units = run_harness(runner, rows, "ablation", cfg)
    all_runs += runs
    all_units += units

    # outputs
    write_csv(os.path.join(OUTDIR, "runs.csv"), all_runs,
              list(all_runs[0].keys()))
    write_csv(os.path.join(OUTDIR, "units.csv"), all_units, list(all_units[0].keys()))
    m = metrics(cfg, all_runs, all_units, all_nodes, nodes_by_id, defence_ids, units_csv)
    write_csv(os.path.join(OUTDIR, "strategy_spread.csv"), m["spread"],
              ["strategy", "runs", "mean_last_wave", "max_last_wave", "mean_cost_spent", "ratio_to_best"])
    write_csv(os.path.join(OUTDIR, "pick_rates.csv"), m["pick"], ["kind", "id", "pick_rate_top10", "flag"])
    write_csv(os.path.join(OUTDIR, "node_value.csv"), m["node_value"],
              ["node", "branch", "cost", "mean_with", "mean_without", "value_per_point", "bought_in_with_runs", "flag"])
    write_csv(os.path.join(OUTDIR, "unit_damage_per_cost.csv"), m["unit_dpc"],
              ["unit", "damage_dealt", "cost_placed", "shots_fired", "damage_per_cost", "ratio_to_median", "flag"])
    write_report(cfg, m, time.time() - t0, all_runs)
    print(f"done in {time.time()-t0:.0f}s: {len(all_runs)} runs -> {OUTDIR}")
    if m["largest"]:
        print("largest imbalance:", m["largest"][3])


if __name__ == "__main__":
    main()
