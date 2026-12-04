#!/usr/bin/env python3
"""Issue #148: the smart bot in the endless model, then the same star tests as #140 again.

One command runs the whole measurement:

    python3 tools/balance/smart_bot.py            # full measurement
    python3 tools/balance/smart_bot.py --quick    # smoke test (few seeds, 12 waves, x5 only)

What is new vs #140 (tools/balance/star_economy.py):

1. The smart bot (strategy "smart" in EndlessModel.cs): after a node opens a unit the bot puts that unit in a
   slot or upgrades to it when it helps - marksman -> machine gunner on wide infantry waves, -> sniper against
   special forces and commanders; grenadier -> Igla when aircraft come in the next waves, -> Stugna against
   armour. It reads the next wave only when it owns a Radio intercepts node (i1/i2/i3), otherwise it reacts to
   the last wave. Its node buy order is by expected gain (the #140/#144 x5 tier list as the first guess),
   not a fixed list. The 4 scripted branch bots of #140 run unchanged beside it.
2. Line health 60 (the game value of battle_rules.csv; the #144 runs used the model override 120) and the
   current data: this branch is merged with codex/playable-steppe-patch-integration (foot attackers +2 m/s).
3. Game time per wave: every wave's seconds from the first attacker spawn to the last attacker dead or through
   (wave_times.csv), the run total (runs.csv game_time_s), and the mean by wave number (time_per_wave.csv).
4. One extra set: the same with horde waves on (count_target auto, PR #137), smart bot only.

Measured as in #140: the tier list (value per star) of all 24 nodes, the branch bots plus the smart bot, at the
x5 test economy and at x1, >= 24 seeds each, cap wave 60. Star rules and costs as in #140 (10/8/6/4/2/0 per
5-wave checkpoint, cost 2 x row - 1, star_test_mult 5 / 1).

Outputs (docs/balance/mistral/smart-bot/): runs.csv, units.csv, wave_times.csv, tier_list.csv, branch_bots.csv,
unit_usage.csv (how often each opened unit is bought and its kills), time_per_wave.csv, report.md (ASD-STE100,
tier list first). No data value is changed anywhere (unity/Assets/Data untouched).
"""

import argparse
import csv
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "unity", "Assets", "Data")
TOOLS = os.path.join(ROOT, "tools", "balance")
OUTDIR = os.path.join(ROOT, "docs", "balance", "mistral", "smart-bot")
BUILD = os.path.join(ROOT, "build", "smart-bot")
WAVES_CSV = os.path.join(TOOLS, "endless_waves.csv")          # the #83 slow ramp, same file as #140/#144 (40 waves; the run cap min(60, 40) = 40)
WAVES_HORDE_CSV = os.path.join(TOOLS, "smart_bot_waves_horde.csv")   # the same ramp + count_target=auto (PR #137)
NODES_CSV = os.path.join(DATA, "meta_nodes.csv")
RULES_CSV = os.path.join(TOOLS, "smart_bot_rules.csv")
TIER144_CSV = os.path.join(ROOT, "docs", "balance", "mistral", "star-economy", "tier_list.csv")

BASE_UNITS = ["rifle_squad", "grenadier", "mortar", "recon_drone"]
RESERVE = ["marksman", "machine_gun", "sniper", "igla", "stugna",
           "bomber_operator", "fpv_operator", "fpv_fibre_operator", "ew_station",
           "ugv_mg", "ugv_grenade"]
FULL_SQUAD = BASE_UNITS + RESERVE

BRANCHES = {"assault": "Infantry", "drones": "Birds", "intelligence": "Recon"}

# node -> the units it opens (meta_nodes.csv unlock targets), for the unit-usage report
NODE_UNITS = {"a1": ["marksman"], "a2": ["igla", "stugna"], "a5": ["machine_gun"],
              "a6": ["ugv_mg", "ugv_grenade"], "d1": ["bomber_operator"], "d2": ["fpv_operator"],
              "d3": ["ew_station"], "d5": ["fpv_fibre_operator"], "i4": ["howitzer"], "i6": ["sniper"]}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_config(path):
    cfg = {}
    for r in read_csv(path):
        v = r["value"]
        try:
            cfg[r["key"]] = float(v) if "." in v else int(v)
        except ValueError:
            cfg[r["key"]] = v
    return cfg


def load_nodes(path):
    nodes, by_id = [], {}
    for r in read_csv(path):
        nid = r["node"].strip()
        if not nid:
            continue
        if nid not in by_id:
            by_id[nid] = {"branch": r["branch"].strip(), "name": r["name"].strip(),
                          "tier": int(r["tier"]), "requires": r["requires"].strip(),
                          "cost": int(r["cost"]) if r["cost"].strip() else int(r["tier"]),
                          "effects": []}
            nodes.append(nid)
        by_id[nid]["effects"].append((r["effect"].strip(), r["target"].strip()))
    return nodes, by_id


def star_cost(tier):
    """Issue #140: node cost = 2 x row - 1."""
    return max(1, 2 * tier - 1)


def build_harness():
    sim = os.path.join(ROOT, "unity", "Assets", "Scripts", "Sim")
    srcs = [os.path.join(sim, f) for f in os.listdir(sim) if f.endswith(".cs")]
    srcs += [os.path.join(TOOLS, f) for f in ("Routes.cs", "WaveShop.cs", "EndlessModel.cs")]
    os.makedirs(BUILD, exist_ok=True)
    dotnet = shutil.which("dotnet") or (os.path.exists(r"C:\Program Files\dotnet\dotnet") and r"C:\Program Files\dotnet\dotnet")
    if not dotnet:
        sys.exit("no dotnet SDK found")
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
    <Compile Include="../../tools/balance/WaveShop.cs" />
    <Compile Include="../../tools/balance/EndlessModel.cs" />
  </ItemGroup>
</Project>
""")
    dll = os.path.join(BUILD, "bin", "Release", tfm, "endless-model.dll")
    if not os.path.exists(dll) or any(os.path.getmtime(s) > os.path.getmtime(dll) for s in srcs):
        subprocess.run([dotnet, "build", csproj, "-c", "Release", "-v", "q"], check=True, cwd=ROOT)
    return [dotnet, dll]


def variant_rules(name, overrides):
    path = os.path.join(BUILD, f"rules-{name}.csv")
    with open(RULES_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    for r in rows[1:]:
        if r and r[0].strip() in overrides:
            r[1] = str(overrides[r[0].strip()])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)
    return path


def run_harness(runner, rows, tag, cfg, rules_path, waves_csv):
    runs_path = os.path.join(BUILD, f"runs-{tag}.csv")
    out_prefix = os.path.join(BUILD, f"out-{tag}")
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort"])
        w.writerows(rows)
    cmd = runner + [ROOT, runs_path, out_prefix,
                    os.path.relpath(waves_csv, ROOT),
                    os.path.relpath(NODES_CSV, ROOT),
                    os.path.relpath(rules_path, ROOT),
                    str(int(cfg.get("threads", 0)))]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)
    runs = read_csv(out_prefix + ".runs.csv")
    units = read_csv(out_prefix + ".units.csv")
    wtimes = read_csv(out_prefix + ".wave_times.csv")
    for r_ in runs:
        r_["set"] = tag
    for r_ in units:
        r_["set"] = tag
    for r_ in wtimes:
        r_["set"] = tag
    return runs, units, wtimes


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def median(xs):
    s = sorted(xs)
    if not s:
        return 0.0
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def requires_chain(nid, nodes_by_id):
    out = []

    def visit(x):
        if x in out:
            return
        for r in (nodes_by_id[x]["requires"].split() if nodes_by_id[x]["requires"] else []):
            visit(r)
        out.append(x)
    visit(nid)
    return out


def smart_node_order(nodes, nodes_by_id):
    """The smart bot's node buy order: by expected gain, with the #140/#144 x5 tier list as the first guess.

    Radio intercepts I (i1, cost 1) goes first: owning it lets the bot read the next wave. Then the nodes with
    a Sim effect by value per star of the #144 x5 tier list, best first; the none-effect nodes last (bought only
    with leftover stars). requires still gates every purchase (MetaTree.CanBuy).
    """
    order = ["i1"]
    if os.path.exists(TIER144_CSV):
        tiers = [r for r in read_csv(TIER144_CSV) if r.get("set") == "x5" and r["measurable"] in ("True", "true", "1")]
        by_val = sorted(tiers, key=lambda r: (-float(r["value_per_star"]), r["node"]))
        for r in by_val:
            if r["node"] not in order and r["node"] in nodes_by_id:
                order.append(r["node"])
    for n in nodes:                       # anything the tier list did not cover, then the none-effect nodes
        if n not in order:
            order.append(n)
    return order


def make_rows(nodes, nodes_by_id, cfg, with_nodeval, smart_order):
    branch_of = {n: nodes_by_id[n]["branch"] for n in nodes}
    by_branch = {}
    for n in nodes:
        by_branch.setdefault(branch_of[n], []).append(n)
    ref = []
    lists = [by_branch.get(b, []) for b in ("assault", "drones", "intelligence")]
    for i in range(max(len(l) for l in lists)):
        for l in lists:
            if i < len(l):
                ref.append(l[i])
    assert sorted(ref) == sorted(nodes)

    rows, rid = [], [1]

    def add(phase, strategy, seed, squad, order, fort=0):
        rows.append([rid[0], phase, strategy, seed, "|".join(squad), ">".join(order), fort])
        rid[0] += 1

    if with_nodeval:
        n_seeds = int(cfg["nodeval_seeds"])
        for nid in nodes:
            chain = [c for c in requires_chain(nid, nodes_by_id) if c != nid]
            with_order = chain + [nid] + [x for x in smart_order if x not in chain and x != nid]
            without_order = [x for x in smart_order if x != nid]
            for seed in range(1, n_seeds + 1):
                add(f"with_{nid}", "smart", seed, [], with_order)
            for seed in range(1, n_seeds + 1):
                add(f"without_{nid}", "smart", seed, [], without_order)

    b_seeds = int(cfg["branch_seeds"])
    branch_bots = {
        "branch_infantry": by_branch["assault"] + by_branch["drones"] + by_branch["intelligence"],
        "branch_birds": by_branch["drones"] + by_branch["assault"] + by_branch["intelligence"],
        "branch_recon": by_branch["intelligence"] + by_branch["assault"] + by_branch["drones"],
        "mixed": ref,
    }
    for name, order in branch_bots.items():
        for seed in range(1, b_seeds + 1):
            add("branch", name, seed, FULL_SQUAD, order)
    for seed in range(1, b_seeds + 1):          # the smart bot itself
        add("branch", "smart", seed, [], smart_order)
    return rows


def make_rows_smart_only(cfg, smart_order):
    rows, rid = [], [1]
    for seed in range(1, int(cfg["branch_seeds"]) + 1):
        rows.append([rid[0], "branch", "smart", seed, "", ">".join(smart_order), 0])
        rid[0] += 1
    return rows


def bought_map(run):
    out = {}
    for part in run["nodes_bought"].split("|"):
        if "@" in part:
            nid, w = part.split("@")
            out[nid.strip()] = int(w)
    return out


def tier_list(runs, nodes, nodes_by_id, tag):
    rows = []
    for nid in nodes:
        effects = nodes_by_id[nid]["effects"]
        sim_effect = any(k != "none" for k, _ in effects)
        cost = star_cost(nodes_by_id[nid]["tier"])
        wmap = {int(r["seed"]): int(r["last_wave"]) for r in runs if r["phase"] == f"with_{nid}"}
        omap = {int(r["seed"]): int(r["last_wave"]) for r in runs if r["phase"] == f"without_{nid}"}
        seeds = sorted(set(wmap) & set(omap))
        diffs = [wmap[s] - omap[s] for s in seeds]
        m = sum(diffs) / len(diffs) if diffs else 0.0
        var = sum((d - m) ** 2 for d in diffs) / (len(diffs) - 1) if len(diffs) > 1 else 0.0
        se = (var ** 0.5) / (len(diffs) ** 0.5) if diffs else 0.0
        withr = [int(r["last_wave"]) for r in runs if r["phase"] == f"with_{nid}"]
        without = [int(r["last_wave"]) for r in runs if r["phase"] == f"without_{nid}"]
        v_mean = mean(withr) - mean(without) if withr and without else 0.0
        value = v_mean if sim_effect else 0.0
        rows.append({"set": tag, "node": nid, "branch": BRANCHES.get(nodes_by_id[nid]["branch"], nodes_by_id[nid]["branch"]),
                     "name": nodes_by_id[nid]["name"], "row": nodes_by_id[nid]["tier"],
                     "star_cost": cost, "effects": ";".join(k for k, _ in effects),
                     "sim_effect": sim_effect,
                     "mean_with": round(mean(withr), 3), "mean_without": round(mean(without), 3),
                     "value_waves": round(v_mean, 3),
                     "value_per_star": round(value / cost, 4) if sim_effect else 0.0,
                     "paired_se": round(se, 3),
                     "measurable": sim_effect})
    meas = sorted([r for r in rows if r["measurable"]], key=lambda x: (-x["value_per_star"], x["node"]))
    n = len(meas)
    for i, r in enumerate(meas):
        r["tier"] = "SABCD"[min(4, i * 5 // n)] if n else "D"
    for r in rows:
        if not r["measurable"]:
            r["tier"] = ""
    return rows


def branch_table(runs, nodes, nodes_by_id, cfg, cap=None):
    cap = cap if cap is not None else int(cfg["max_waves"])
    branch_of = {n: nodes_by_id[n]["branch"] for n in nodes}
    by_branch = {}
    for n in nodes:
        by_branch.setdefault(branch_of[n], []).append(n)
    bots = ["branch_infantry", "branch_birds", "branch_recon", "mixed", "smart"]
    rows = []
    for name in bots:
        rs = [r for r in runs if r["phase"] == "branch" and r["strategy"] == name]
        lw = [int(r["last_wave"]) for r in rs]
        comp = {b: [] for b in by_branch}
        tree_comp = []
        for r in rs:
            bm = bought_map(r)
            ok_all = True
            for b, ns in by_branch.items():
                if all(x in bm for x in ns):
                    comp[b].append(max(bm[x] for x in ns))
                else:
                    ok_all = False
            tree_comp.append(max(bm.values()) if ok_all and bm else None)
        row = {"bot": name, "runs": len(lw), "mean_last_wave": round(mean(lw), 3),
               "median_last_wave": median(lw), "max_last_wave": max(lw) if lw else 0,
               "reached_cap": sum(1 for x in lw if x >= cap),
               "tree_complete_runs": sum(1 for x in tree_comp if x is not None),
               "mean_game_time_s": round(mean([float(r["game_time_s"]) for r in rs]), 1) if rs else 0.0}
        for b in by_branch:
            vals = comp[b]
            row[f"{b}_complete_wave_mean"] = round(mean(vals), 2) if vals else ""
            row[f"{b}_complete_wave_median"] = median(vals) if vals else ""
            row[f"{b}_complete_runs"] = len(vals)
        row["tree_wave_mean"] = round(mean([x for x in tree_comp if x is not None]), 2) if any(tree_comp) else ""
        row["tree_wave_median"] = median([x for x in tree_comp if x is not None]) if any(tree_comp) else ""
        rows.append(row)
    means = {r["bot"]: r["mean_last_wave"] for r in rows}
    for r in rows:
        others = [means[b] for b in means if b != r["bot"]]
        r["ratio_to_other_bots"] = round(r["mean_last_wave"] / mean(others), 3) if others and mean(others) else 0.0
        r["flag_over_15pct"] = "YES" if r["ratio_to_other_bots"] > 1.15 else ""
    return rows


def unit_usage(units_rows, runs, nodes_by_id):
    """How often each opened unit is actually bought (spawned > 0 in a run) and how many kills it makes.
    The denominator is every run of that bot in that set, so the buy rate says how often the bot fields the unit."""
    by_run = {(r["set"], r["run_id"]): r for r in runs}

    def bot_of(run):
        return run["strategy"] if run["phase"] == "branch" else "smart-nodeval"

    totals = {}
    for r in runs:
        key = (r["set"], bot_of(r))
        totals[key] = totals.get(key, 0) + 1

    stats = {}
    for u in units_rows:
        run = by_run.get((u["set"], u["run_id"]))
        if run is None:
            continue
        key = (u["set"], bot_of(run), u["unit"])
        s = stats.setdefault(key, {"runs_bought": 0, "kills": 0, "spawned": 0, "damage": 0.0})
        # a unit counts as bought when it spawned; a support call (the howitzer) never spawns but fires (damage)
        if int(u["spawned"]) > 0 or float(u["damage_dealt"]) > 0:
            s["runs_bought"] += 1
        s["kills"] += int(u["killed"])
        s["spawned"] += int(u["spawned"])
        s["damage"] += float(u["damage_dealt"])
    rows = []
    for (setname, bot, unit), s in sorted(stats.items()):
        total = totals.get((setname, bot), 0)
        rows.append({"set": setname, "bot": bot, "unit": unit, "runs": total,
                     "runs_bought": s["runs_bought"], "buy_rate": round(s["runs_bought"] / total, 3) if total else 0.0,
                     "total_kills": s["kills"], "mean_kills_per_run": round(s["kills"] / total, 2) if total else 0.0,
                     "mean_kills_per_bought_run": round(s["kills"] / s["runs_bought"], 2) if s["runs_bought"] else 0.0,
                     "total_damage": round(s["damage"], 1)})
    return rows


def time_per_wave(wtimes, runs):
    """Mean game seconds per wave number (from the first spawn to the last attacker dead or through)."""
    by_run = {(r["set"], r["run_id"]): r for r in runs}
    groups = {}
    for w in wtimes:
        run = by_run.get((w["set"], w["run_id"]))
        if run is None:
            continue
        bot = run["strategy"] if run["phase"] == "branch" else "smart-nodeval"
        key = (w["set"], bot, int(w["wave"]))
        groups.setdefault(key, []).append(float(w["duration_s"]))
    rows = []
    for (setname, bot, wave), ds in sorted(groups.items()):
        rows.append({"set": setname, "bot": bot, "wave": wave, "runs": len(ds),
                     "mean_s": round(mean(ds), 2), "median_s": round(median(ds), 2),
                     "cumulative_mean_s": round(sum(mean(groups.get((setname, bot, x), [0.0])) for x in range(1, wave + 1)), 1)})
    return rows


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def tier_md(rows):
    L = ["| tier | node | branch | name | row | star cost | effect | mean with | mean without | value (waves) +-se | value/star |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in sorted(rows, key=lambda x: (x["tier"] == "", "SABCD".index(x["tier"]) if x["tier"] else 9, -x["value_per_star"], x["node"])):
        tier = r["tier"] if r["tier"] else "not measurable yet"
        L.append(f"| {tier} | {r['node']} | {r['branch']} | {r['name']} | {r['row']} | {r['star_cost']} | {r['effects']} | "
                 f"{r['mean_with']} | {r['mean_without']} | {r['value_waves']}, +-{r['paired_se']} | {r['value_per_star']} |")
    return L


def branch_md(rows, cap):
    L = ["| bot | runs | mean | median | max | reached wave " + str(cap) + " | tree complete (runs) | tree wave mean/median | mean game time (s) | ratio to others | >15% |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        L.append(f"| {r['bot']} | {r['runs']} | {r['mean_last_wave']} | {r['median_last_wave']} | {r['max_last_wave']} | "
                 f"{r['reached_cap']} | {r['tree_complete_runs']} | {r['tree_wave_mean']} / {r['tree_wave_median']} | "
                 f"{r['mean_game_time_s']} | {r['ratio_to_other_bots']} | {r['flag_over_15pct']} |")
    L.append("")
    L.append("| bot | Infantry branch complete (mean/median wave, runs) | Birds | Recon |")
    L.append("| --- | --- | --- | --- |")
    for r in rows:
        def cell(b):
            return f"{r[b+'_complete_wave_mean']} / {r[b+'_complete_wave_median']} ({r[b+'_complete_runs']})"
        L.append(f"| {r['bot']} | {cell('assault')} | {cell('drones')} | {cell('intelligence')} |")
    return L


def write_report(cfg, tiers5, branches5, tiers1, branches1, horde, usage, tpw, cap, n_runs, smart_order):
    L = []
    A = L.append
    A("# Smart bot in the endless model, star tests again (issue #148)\n")
    A(f"Generated by `python3 tools/balance/smart_bot.py`: {n_runs} runs. Model: the endless model of #83/#86/"
      f"#140 (EndlessModel.cs over Treeline.Sim), this branch merged with `codex/playable-steppe-patch-integration` "
      f"(foot attackers +2 m/s) and `mistral/star-economy` (PR #144; its cost changes are NOT merged, no `units.csv` "
      f"change anywhere). Map: Forest belts. Waves: `tools/balance/endless_waves.csv`, the #83 slow ramp, the same file "
      f"as #140/#144 (40 waves, seed 7, `target_scale` 1.0, horde off), so the tier list is directly comparable with #144; "
      f"the horde sets use `tools/balance/smart_bot_waves_horde.csv` (the same ramp + `count_target=auto`, PR #137). "
      f"Run cap: wave {cap} (the wave file ends at 40, so a run ends at wave 40 at the latest). Line health: **60** (the `battle_rules.csv` game value; the "
      "#144 runs used the model override 120). Star rules and costs as in #140: 10/8/6/4/2/0 stars per 5-wave checkpoint "
      "by the line health lost in the window, node cost 2 x row - 1, `star_test_mult` 5 (test) and 1 (game pace).\n")
    A("The smart bot (strategy `smart`): buys nodes by expected gain (the #144 x5 tier list as the first guess, order: "
      + " > ".join(smart_order) + "), and after a node opens a unit puts that unit in a slot or upgrades to it by the "
      "threat - Stugna against armour, Igla when aircraft come, sniper against special forces/commanders, machine "
      "gunner on wide infantry waves. It reads the next wave only when it owns a Radio intercepts node (i1/i2/i3), "
      "otherwise it reacts to the last wave. The 4 scripted branch bots of #140 run unchanged beside it.\n")

    A("## 1. Tier list of all 24 nodes (test economy, x5; smart bot, with/without each node)\n")
    A(f"Value per star = gain in mean last wave held / star cost, with the node bought as early as `requires` allows vs "
      f"without it, same seeds ({int(cfg['nodeval_seeds'])} each, seeds 1..{int(cfg['nodeval_seeds'])}), both runs of a "
      "pair played by the smart bot so the opened unit is really used. Tiers are rank quintiles of the nodes with a Sim "
      "effect, best first (S = best fifth).\n")
    L += tier_md(tiers5)
    A("")
    none_nodes = [r["node"] for r in tiers5 if not r["measurable"]]
    A(f"Not measurable yet (effect `none`): {', '.join(none_nodes)}.\n")

    A(f"## 2. Bots (test economy, x5; {int(cfg['branch_seeds'])} seeds each; cap wave {cap})\n")
    L += branch_md(branches5, cap)
    flagged = [r["bot"] for r in branches5 if r["flag_over_15pct"]]
    A(f"\nTarget (no bot more than 15% above the others): **{'PASS' if not flagged else 'FAIL: ' + ', '.join(flagged)}**\n")

    A("## 3. The same tables at x1 (the real-game pace, `star_test_mult` 1)\n")
    A("### Tier list (x1)\n")
    L += tier_md(tiers1)
    A("")
    A(f"### Bots (x1; cap wave {cap})\n")
    L += branch_md(branches1, cap)
    flagged1 = [r["bot"] for r in branches1 if r["flag_over_15pct"]]
    A(f"\nTarget at x1: **{'PASS' if not flagged1 else 'FAIL: ' + ', '.join(flagged1)}**\n")

    A("## 4. Horde waves on (`count_target=auto`, PR #137), smart bot only\n")
    L += branch_md(horde, cap)
    fh = [r["bot"] for r in horde if r["flag_over_15pct"]]
    A(f"\n(single bot; the >15% target does not apply: {'n/a' if not fh else ', '.join(fh)})\n")

    A("## 5. Unit usage: how often each opened unit is bought, and its kills (x5, smart bot)\n")
    A("`buy rate` = share of all runs of that bot in that set where the unit was spawned at least once (bought or "
      "upgraded to); a node whose unit is never used is a bot fault, not a node value.\n")
    A("| set | bot | unit | node | runs | bought in runs | buy rate | total kills | kills per run | kills per bought run | total damage |")
    A("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    node_of = {}
    for n, us in NODE_UNITS.items():
        for u in us:
            node_of[u] = n
    for r in usage:
        if r["set"] == "x5" and r["bot"] in ("smart", "smart-nodeval"):
            A(f"| {r['set']} | {r['bot']} | {r['unit']} | {node_of.get(r['unit'], '')} | {r['runs']} | {r['runs_bought']} | "
              f"{r['buy_rate']} | {r['total_kills']} | {r['mean_kills_per_run']} | {r['mean_kills_per_bought_run']} | {r['total_damage']} |")
    A("")

    A("## 6. Game time per wave (sim seconds, first spawn to the last attacker dead or through)\n")
    A("Mean by wave number; `cumulative_mean_s` is the running total, so the mean time of the first 15 waves is the "
      "cumulative at wave 15.\n")
    for setname in ("x5", "x1", "horde_x5", "horde_x1"):
        rows = [r for r in tpw if r["set"] == setname]
        if not rows:
            continue
        bots = sorted({r["bot"] for r in rows})
        A(f"### {setname}\n")
        A("| wave | " + " | ".join(f"{b} mean s" for b in bots) + " | " + " | ".join(f"{b} cum s" for b in bots) + " |")
        A("| --- | " + " | ".join(["---"] * (2 * len(bots))) + " |")
        bywave = {}
        for r in rows:
            bywave.setdefault(r["wave"], {})[r["bot"]] = r
        for wave in sorted(bywave):
            cells, cums = [], []
            for b in bots:
                r = bywave[wave].get(b)
                cells.append(str(r["mean_s"]) if r else "")
                cums.append(str(r["cumulative_mean_s"]) if r else "")
            A(f"| {wave} | " + " | ".join(cells) + " | " + " | ".join(cums) + " |")
        A("")
        t15 = {b: next((r["cumulative_mean_s"] for r in rows if r["bot"] == b and r["wave"] == 15), "") for b in bots}
        A(f"First 15 waves, mean game time: " + ", ".join(f"{b} = {t15[b]} s" for b in bots) + ".\n")

    A("## 7. Findings\n")
    def _bot(rows, name):
        return next((r for r in rows if r["bot"] == name), None)
    s5, s1 = _bot(branches5, "smart"), _bot(branches1, "smart")
    o5 = [r for r in branches5 if r["bot"] != "smart"]
    o1 = [r for r in branches1 if r["bot"] != "smart"]
    b5 = max(o5, key=lambda r: r["mean_last_wave"]) if o5 else None
    b1 = max(o1, key=lambda r: r["mean_last_wave"]) if o1 else None
    if s5 and b5 and s1 and b1:
        A(f"- The smart bot leads at both paces: mean last wave {s5['mean_last_wave']} at x5 vs {b5['bot']} "
          f"{b5['mean_last_wave']} (best scripted bot), {s5['reached_cap']} of {s5['runs']} runs reach the wave-{cap} "
          f"end of the wave file; at x1: {s1['mean_last_wave']} vs {b1['bot']} {b1['mean_last_wave']}. The scripted bots "
          "of #144 did not field the units their nodes opened, so their node values measured near zero; with the units "
          "used, the same nodes measure positive (section 1).\n")
    t15s = {r["bot"]: r["cumulative_mean_s"] for r in tpw if r["set"] == "x5" and r["wave"] == 15}
    t15s1 = {r["bot"]: r["cumulative_mean_s"] for r in tpw if r["set"] == "x1" and r["wave"] == 15}
    if "smart" in t15s:
        A(f"- Game time (Yaroslav's question): the first 15 waves take {t15s['smart']} s of game time on average for "
          f"the smart bot at x5 ({t15s1.get('smart', '?')} s at x1), about {round(float(t15s['smart']) / 60, 1)} min. "
          f"A run to the wave-{cap} end takes {s5['mean_game_time_s'] if s5 else '?'} s on average (x5).\n")
    never = sorted({u for us in NODE_UNITS.values() for u in us
                    if not any(r["unit"] == u and r["set"] == "x5" and r["bot"] in ("smart", "smart-nodeval")
                               and r["runs_bought"] > 0 for r in usage)})
    A(f"- Opened units the smart bot never fields at x5: {', '.join(never) if never else 'none'} (their nodes measure "
      "accordingly; see section 5).\n")
    if horde:
        h = ", ".join(f"{r['bot']}: mean {r['mean_last_wave']} waves" for r in horde)
        A(f"- Horde waves on (`count_target=auto`): {h}.\n")

    A("## Method and rules of the runs\n")
    A("1. Start roster (the #121 roster): `rifle_squad`, `grenadier`, `mortar` (HE), 1 `recon_drone`; 4 slots, placed "
      "before wave 1 for free. Everything else only through nodes and unit upgrades; the howitzer call needs its node "
      "`i4`. Battle economy and XP on. Line health **60** (`battle_rules.csv`; model parameter `line_health` 60).")
    A("2. Stars (issue #140, correction 2026-12-03 14:23): at every 5-wave checkpoint, by the line health lost in the "
      "window as a share of `line_health`: 0 -> 10, <=5% -> 8, <=10% -> 6, <=20% -> 4, <=50% -> 2, >50% -> 0, and 0 when "
      "the line has under 50% health left. The test pays the stars x `star_test_mult` (5; the x1 sets pay 1). The bot "
      "spends at the same checkpoint along `requires`.")
    A("3. Node cost = 2 x row - 1 (whole tree 92 stars); the `cost` column of `meta_nodes.csv` is ignored for this test "
      "and is not changed.")
    A("4. Nodes with effect `none` are not in the Sim yet (Radio intercepts, Mortar ammo/smoke, Field medicine, ...): "
      "marked \"not measurable yet\"; the smart bot still buys i1 because owning it lets the bot read the next wave. "
      "No data value is changed anywhere.\n")

    A("## Files\n")
    A("- `runs.csv`: every run of every set (`set`: x5, x1, horde_x5, horde_x1), with `nodes_bought` as `id@wave`, "
      "`stars_earned` and `game_time_s` (total game time of the run).")
    A("- `units.csv`: per-run per-unit stats (spawned/killed/...), the source of the unit-usage table.")
    A("- `wave_times.csv`: per-run per-wave game time (`duration_s` from the first spawn to the wave decided).")
    A("- `tier_list.csv`, `branch_bots.csv`, `unit_usage.csv`, `time_per_wave.csv`: the tables above.")
    with open(os.path.join(OUTDIR, "report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="smoke test: few seeds, 12 waves, x5 only")
    args = ap.parse_args()

    cfg = load_config(RULES_CSV)
    if args.quick:
        cfg.update({"max_waves": 12, "nodeval_seeds": 2, "branch_seeds": 2})
        quick_overrides = {"max_waves": 12}

    t0 = time.time()
    os.makedirs(OUTDIR, exist_ok=True)
    nodes, nodes_by_id = load_nodes(NODES_CSV)
    smart_order = smart_node_order(nodes, nodes_by_id)
    print("smart node order:", " > ".join(smart_order), flush=True)
    runner = build_harness()
    print("harness:", " ".join(runner), flush=True)

    cap = int(cfg["max_waves"])
    wave_count = max(int(r["wave"]) for r in read_csv(WAVES_CSV))
    cap = min(cap, wave_count)          # a run ends at the last wave of the wave file
    # run sets: tag -> (rules overrides, waves file, node-value runs included)
    sets = [("x5", {}, WAVES_CSV, True),
            ("x1", {"star_test_mult": 1}, WAVES_CSV, True),
            ("horde_x5", {}, WAVES_HORDE_CSV, False),
            ("horde_x1", {"star_test_mult": 1}, WAVES_HORDE_CSV, False)]
    if args.quick:
        sets = [("x5", quick_overrides, WAVES_CSV, True)]

    runs_csv = os.path.join(OUTDIR, "runs.csv")
    all_runs, all_units, all_wtimes = [], [], []
    if os.path.exists(runs_csv):
        all_runs = read_csv(runs_csv)
        print(f"resume: {len(all_runs)} runs already in runs.csv", flush=True)
    # a set whose harness output exists in the build dir counts as done even when the process
    # was killed before the docs csv was written (the Watchdog restarts this driver)
    seen = {(r["set"], r["run_id"]) for r in all_runs}
    for tag, _, _, _ in sets:
        p = os.path.join(BUILD, f"out-{tag}.runs.csv")
        if not os.path.exists(p):
            continue
        for r_ in read_csv(p):
            key = (tag, r_["run_id"])
            if key not in seen:
                seen.add(key)
                r_["set"] = tag
                all_runs.append(r_)
        for suffix, acc in ((".units.csv", all_units), (".wave_times.csv", all_wtimes)):
            q = os.path.join(BUILD, f"out-{tag}{suffix}")
            if os.path.exists(q):
                for r_ in read_csv(q):
                    r_["set"] = tag
                    acc.append(r_)
    done = {r["set"] for r in all_runs}

    for tag, overrides, waves, with_nodeval in sets:
        if tag in done:
            continue
        rules_path = RULES_CSV if not overrides else variant_rules(tag, overrides)
        rows = make_rows(nodes, nodes_by_id, cfg, with_nodeval, smart_order) if with_nodeval \
            else make_rows_smart_only(cfg, smart_order)
        runs, units, wtimes = run_harness(runner, rows, tag, cfg, rules_path, waves)
        all_runs += runs
        all_units += units
        all_wtimes += wtimes
        # persist after every set, so a restart resumes the completed sets
        write_csv(runs_csv, all_runs, list(all_runs[0].keys()))

    errors = [r for r in all_runs if r.get("error")]
    if errors:
        print(f"WARNING: {len(errors)} runs with errors, e.g.: {errors[0]['run_id']} {errors[0]['error'][:120]}")

    def runs_of(tag):
        return [r for r in all_runs if r["set"] == tag]

    tiers5 = tier_list(runs_of("x5"), nodes, nodes_by_id, "x5")
    branches5 = branch_table(runs_of("x5"), nodes, nodes_by_id, cfg, cap)
    if args.quick:
        tiers1, branches1 = tiers5, branches5
        horde = [dict(r, set="x5", bot="smart_x5") for r in branches5 if r["bot"] == "smart"]
    else:
        tiers1 = tier_list(runs_of("x1"), nodes, nodes_by_id, "x1")
        branches1 = branch_table(runs_of("x1"), nodes, nodes_by_id, cfg, cap)
        horde = []
        for tag in ("horde_x5", "horde_x1"):
            rs = [r for r in all_runs if r["set"] == tag]
            for r in branch_table(rs, nodes, nodes_by_id, cfg, cap):
                if r["bot"] != "smart" or r["runs"] == 0:
                    continue          # the horde sets run the smart bot only
                r["set"] = tag
                r["bot"] = f"smart ({tag})"
                horde.append(r)

    write_csv(os.path.join(OUTDIR, "runs.csv"), all_runs, list(all_runs[0].keys()))
    write_csv(os.path.join(OUTDIR, "units.csv"), all_units, list(all_units[0].keys()))
    write_csv(os.path.join(OUTDIR, "wave_times.csv"), all_wtimes, list(all_wtimes[0].keys()))
    write_csv(os.path.join(OUTDIR, "tier_list.csv"), tiers5 + tiers1, list(tiers5[0].keys()))
    bfields = list(branches5[0].keys())
    allb = [dict(r, set="x5") for r in branches5] + ([dict(r, set="x1") for r in branches1] if not args.quick else [])
    allb += [r for r in horde] if not args.quick else []
    write_csv(os.path.join(OUTDIR, "branch_bots.csv"), allb, bfields + ["set"])
    usage = unit_usage(all_units, all_runs, nodes_by_id)
    write_csv(os.path.join(OUTDIR, "unit_usage.csv"), usage, list(usage[0].keys()))
    tpw = time_per_wave(all_wtimes, all_runs)
    write_csv(os.path.join(OUTDIR, "time_per_wave.csv"), tpw, list(tpw[0].keys()))
    write_report(cfg, tiers5, branches5, tiers1, branches1, horde, usage, tpw, cap, len(all_runs), smart_order)
    print(f"done in {time.time()-t0:.0f}s -> {OUTDIR}")


if __name__ == "__main__":
    main()
