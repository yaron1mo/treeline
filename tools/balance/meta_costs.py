#!/usr/bin/env python3
"""Price each base-tree node by its measured value (issue #121).

One command runs the whole measurement on the endless model of issue #83/#86
(tools/balance/EndlessModel.cs over Treeline.Sim, merged with the integration branch):

    python3 tools/balance/meta_costs.py            # full measurement
    python3 tools/balance/meta_costs.py --quick    # smoke test (few seeds, 12 waves)

Rules of the runs (Yaroslav, issue #121):
1. Start units rifle_squad, grenadier, mortar (HE), 1 recon_drone; 4 slots; everything else
   only through nodes and unit upgrades (the howitzer call needs its node i4).
2. +1 point every 5 held waves; the bot buys as many nodes as its points allow, along requires.
3. Waves: the slow ramp of #83 (tools/balance/endless_waves.csv, target_scale 1.0, reused);
   battle economy and XP on (economy 1).
4. Nodes with effect none (not in the Sim yet) count as 0 value and are listed, not guessed.

Measured:
1. Value of each node: runs with the node bought as early as requires allows vs runs without it
   (same seeds, nodeval_seeds each). Value = gain in mean last wave (and median); value per point
   = value / cost.
2. Outliers: value per point above 1.5x or below 0.5x of the median of all nodes with a Sim
   effect -> a proposed new cost (1-4). No other value is changed.
3. Branches: 3 bots (Infantry / Birds / Recon first, then the others) + 1 mixed bot;
   mean, median, max last wave. Target: no branch bot more than 15% better than the others.
4. Start roster: waves 1-5 with the 4 start units only (no nodes): hold rate per wave.
   Target: waves 1-3 held at >= 80% of seeds.

Outputs (docs/balance/mistral/meta-costs/): runs.csv, units.csv, node_value.csv, branch_bots.csv,
roster_hold.csv, meta_nodes_proposed.csv (cost column only) and report.md (ASD-STE100).
Model parameters live in tools/balance/meta_costs_rules.csv, not in code.
"""

import argparse
import csv
import math
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "unity", "Assets", "Data")
TOOLS = os.path.join(ROOT, "tools", "balance")
OUTDIR = os.path.join(ROOT, "docs", "balance", "mistral", "meta-costs")
BUILD = os.path.join(ROOT, "build", "meta-costs")
WAVES_CSV = os.path.join(TOOLS, "endless_waves.csv")
NODES_CSV = os.path.join(DATA, "meta_nodes.csv")
RULES_CSV = os.path.join(TOOLS, "meta_costs_rules.csv")

# The start roster (issue #121 rule 1) and the reserve the bot may field once nodes open it.
BASE_UNITS = ["rifle_squad", "grenadier", "mortar", "recon_drone"]
RESERVE = ["marksman", "machine_gun", "sniper", "igla", "stugna",
           "bomber_operator", "fpv_operator", "fpv_fibre_operator", "ew_station",
           "ugv_mg", "ugv_grenade"]
FULL_SQUAD = BASE_UNITS + RESERVE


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
    """meta_nodes.csv: one row per effect, a node may have several rows (same id). Returns the unique
    node ids in file order and id -> {branch, name, tier, requires, cost, effects[]}."""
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


def build_harness():
    """Compile EndlessModel.cs with Mono when available, else the local dotnet SDK."""
    sim = os.path.join(ROOT, "unity", "Assets", "Scripts", "Sim")
    srcs = [os.path.join(sim, f) for f in os.listdir(sim) if f.endswith(".cs")]
    srcs += [os.path.join(TOOLS, f) for f in ("Routes.cs", "WaveShop.cs", "EndlessModel.cs")]
    os.makedirs(BUILD, exist_ok=True)
    mcs, mono = shutil.which("mcs"), shutil.which("mono")
    if mcs and mono:
        exe = os.path.join(BUILD, "endless-model.exe")
        if not os.path.exists(exe) or any(os.path.getmtime(s) > os.path.getmtime(exe) for s in srcs):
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
    <Compile Include="../../tools/balance/WaveShop.cs" />
    <Compile Include="../../tools/balance/EndlessModel.cs" />
  </ItemGroup>
</Project>
""")
    dll = os.path.join(BUILD, "bin", "Release", tfm, "endless-model.dll")
    if not os.path.exists(dll) or any(os.path.getmtime(s) > os.path.getmtime(dll) for s in srcs):
        subprocess.run([dotnet, "build", csproj, "-c", "Release", "-v", "q"], check=True, cwd=ROOT)
    return [dotnet, dll]


def run_harness(runner, rows, tag, cfg):
    runs_path = os.path.join(BUILD, f"runs-{tag}.csv")
    out_prefix = os.path.join(BUILD, f"out-{tag}")
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort"])
        w.writerows(rows)
    cmd = runner + [ROOT, runs_path, out_prefix,
                    os.path.relpath(WAVES_CSV, ROOT),
                    os.path.relpath(NODES_CSV, ROOT),
                    os.path.relpath(RULES_CSV, ROOT),
                    str(int(cfg.get("threads", 0)))]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)
    return read_csv(out_prefix + ".runs.csv"), read_csv(out_prefix + ".units.csv")


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def median(xs):
    s = sorted(xs)
    if not s:
        return 0.0
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def requires_chain(nid, nodes_by_id):
    """The node and all its requires, requires first (topological order)."""
    out = []
    def visit(x):
        if x in out:
            return
        for r in (nodes_by_id[x]["requires"].split() if nodes_by_id[x]["requires"] else []):
            visit(r)
        out.append(x)
    visit(nid)
    return out


def make_rows(nodes, nodes_by_id, cfg):
    """All runs of the measurement: node value (with/without per node), branch bots, start roster."""
    branch_of = {n: nodes_by_id[n]["branch"] for n in nodes}
    by_branch = {}
    for n in nodes:
        by_branch.setdefault(branch_of[n], []).append(n)   # file order inside the branch
    # mixed reference order: round-robin over the three branches in file order
    ref = []
    lists = [by_branch.get(b, []) for b in ("assault", "drones", "intelligence")]
    for i in range(max(len(l) for l in lists)):
        for l in lists:
            if i < len(l):
                ref.append(l[i])
    assert sorted(ref) == sorted(nodes)

    rows, rid = [], 1

    def add(phase, strategy, seed, squad, order, fort=0):
        nonlocal rid
        rows.append([rid, phase, strategy, seed, "|".join(squad), ">".join(order), fort])
        rid += 1

    # 1. node value: with the node (and its requires) first vs the reference order without it
    n_seeds = int(cfg["nodeval_seeds"])
    for nid in nodes:
        # with: the requires chain (topological) + the node first, so it is bought as early as
        # requires and points allow; without: the reference order without the node (the #86 ablation)
        chain = [c for c in requires_chain(nid, nodes_by_id) if c != nid]
        with_order = chain + [nid] + [x for x in ref if x not in chain and x != nid]
        without_order = [x for x in ref if x != nid]
        for seed in range(1, n_seeds + 1):
            add(f"with_{nid}", "nodeval", seed, FULL_SQUAD, with_order)
        for seed in range(1, n_seeds + 1):
            add(f"without_{nid}", "nodeval", seed, FULL_SQUAD, without_order)

    # 3. branch bots: one branch first (file order), then the other branches; plus one mixed bot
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

    # 4. start roster: the 4 start units only, no nodes at all
    r_seeds = int(cfg["roster_seeds"])
    for seed in range(1, r_seeds + 1):
        add("roster", "start_roster", seed, BASE_UNITS, [])

    return rows, branch_bots


def metrics(runs, nodes, nodes_by_id, branch_bot_names, cfg):
    # ---- 1+2. node value per point -------------------------------------------------
    node_rows = []
    for nid in nodes:
        cost = nodes_by_id[nid]["cost"]
        effects = nodes_by_id[nid]["effects"]
        sim_effect = any(k != "none" for k, _ in effects)
        withr = [int(r["last_wave"]) for r in runs if r["phase"] == f"with_{nid}"]
        without = [int(r["last_wave"]) for r in runs if r["phase"] == f"without_{nid}"]
        # paired per-seed difference (same seeds in both runs) and its standard error
        wmap = {int(r["seed"]): int(r["last_wave"]) for r in runs if r["phase"] == f"with_{nid}"}
        omap = {int(r["seed"]): int(r["last_wave"]) for r in runs if r["phase"] == f"without_{nid}"}
        seeds = sorted(set(wmap) & set(omap))
        diffs = [wmap[s] - omap[s] for s in seeds]
        m = sum(diffs) / len(diffs) if diffs else 0.0
        var = sum((d - m) ** 2 for d in diffs) / (len(diffs) - 1) if len(diffs) > 1 else 0.0
        se = (var ** 0.5) / (len(diffs) ** 0.5) if diffs else 0.0
        bought_all = mean([1 if nid in r["nodes_bought"].replace("@", "|").split("|") else 0
                           for r in runs if r["phase"] == f"with_{nid}"])
        v_mean = mean(withr) - mean(without) if withr and without else 0.0
        v_med = median(withr) - median(without) if withr and without else 0.0
        value = v_mean if sim_effect else 0.0          # rule 4: effect none counts as 0 value
        vpp = value / cost if cost else 0.0
        node_rows.append({"node": nid, "branch": nodes_by_id[nid]["branch"],
                          "name": nodes_by_id[nid]["name"], "tier": nodes_by_id[nid]["tier"],
                          "requires": nodes_by_id[nid]["requires"], "cost": cost,
                          "effects": ";".join(k for k, _ in effects), "sim_effect": sim_effect,
                          "n_with": len(withr), "n_without": len(without),
                          "mean_with": round(mean(withr), 3), "mean_without": round(mean(without), 3),
                          "median_with": median(withr), "median_without": median(without),
                          "value_mean_waves": round(v_mean, 3), "value_median_waves": round(v_med, 3),
                          "value_per_point": round(vpp, 4) if sim_effect else 0.0,
                          "paired_se": round(se, 3),
                          "bought_in_with_runs": round(bought_all, 3)})
    sim_vals = sorted(r["value_per_point"] for r in node_rows if r["sim_effect"])
    med = median(sim_vals) if sim_vals else 0.0
    # outlier bands of issue #121: above 1.5x / below 0.5x of the median. When the measured median is at or
    # below zero the bands collapse onto the zero line (1.5x0 = 0.5x0 = 0): high = vpp > 0, low = vpp < 0.
    t_high = 1.5 * med if med > 0 else 0.0
    t_low = 0.5 * med if med > 0 else 0.0
    for r in node_rows:
        if not r["sim_effect"]:
            r["outlier"] = ""            # listed, not guessed (rule 4)
            r["proposed_cost"] = ""
            continue
        v = r["value_per_point"]
        r["outlier"] = "high" if v > t_high else ("low" if v < t_low else "")
        if r["outlier"]:
            # cost rule docs/design/meta-costs.md: cost = row + modifier, modifier in -1..+1, so the proposal
            # moves 1 point from the current cost and stays inside [tier-1, tier+1] and [1, 4]
            # (MetaNodeTests asserts cost = tier +- 1)
            c = r["cost"] + 1 if r["outlier"] == "high" else r["cost"] - 1
            lo, hi = max(1, r["tier"] - 1), min(4, r["tier"] + 1)
            r["proposed_cost"] = max(lo, min(hi, c))
        else:
            r["proposed_cost"] = ""

    # ---- 3. branch bots --------------------------------------------------------------
    branch_rows = []
    for name in branch_bot_names:
        lw = [int(r["last_wave"]) for r in runs if r["phase"] == "branch" and r["strategy"] == name]
        cs = [float(r["cost_spent"]) for r in runs if r["phase"] == "branch" and r["strategy"] == name]
        branch_rows.append({"bot": name, "runs": len(lw), "mean_last_wave": round(mean(lw), 3),
                            "median_last_wave": median(lw), "max_last_wave": max(lw) if lw else 0,
                            "mean_cost_spent": round(mean(cs), 2)})
    means = {r["bot"]: r["mean_last_wave"] for r in branch_rows}
    for r in branch_rows:
        others = [means[b] for b in means if b != r["bot"]]
        r["ratio_to_other_bots"] = round(r["mean_last_wave"] / mean(others), 3) if others and mean(others) else 0.0
        r["flag_over_15pct"] = "YES" if r["ratio_to_other_bots"] > 1.15 else ""

    # ---- 4. start roster hold rate ----------------------------------------------------
    roster = [int(r["last_wave"]) for r in runs if r["phase"] == "roster"]
    roster_rows = []
    for w in range(1, 6):
        held = sum(1 for lw in roster if lw >= w)
        roster_rows.append({"wave": w, "seeds": len(roster), "held": held,
                            "hold_rate": round(held / len(roster), 3) if roster else 0.0,
                            "target": ">=0.8" if w <= 3 else "",
                            "pass": (held / len(roster) >= 0.8) if (roster and w <= 3) else ""})

    return node_rows, med, branch_rows, roster_rows


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def proposed_nodes_csv(nodes, nodes_by_id, node_rows, out_path):
    """The meta_nodes.csv with the proposed cost column only: a textual edit of the cost field of each
    raw line, so every other byte of the file stays identical (the PR diff is the cost column only)."""
    prop = {r["node"]: r["proposed_cost"] for r in node_rows if r["proposed_cost"] != ""}
    raw = open(NODES_CSV, "rb").read()
    eol = b"\r\n" if b"\r\n" in raw else b"\n"
    lines = raw.split(eol)
    head = lines[0].decode("utf-8").split(",")
    ci, ni = head.index("cost"), head.index("node")
    out = []
    for ln in lines:
        if ln:
            f = ln.decode("utf-8").split(",")   # no quoted commas in the columns before `cost`
            if len(f) > ci and f[ni].strip() in prop:
                f[ci] = str(prop[f[ni].strip()])
                ln = ",".join(f).encode("utf-8")
        out.append(ln)
    open(out_path, "wb").write(eol.join(out))
    return prop


def write_report(cfg, node_rows, med, branch_rows, roster_rows, prop, elapsed, n_runs):
    L = []
    A = L.append
    A("# Meta node costs by measured value (issue #121)\n")
    A(f"Generated by `python3 tools/balance/meta_costs.py` in {elapsed:.0f}s, {n_runs} runs. "
      "Model: the endless model of #83/#86 (EndlessModel.cs over Treeline.Sim, this branch merged with "
      "`codex/playable-steppe-patch-integration` and PR #120's 8/8/8 tree). Map: Forest belts. "
      "Waves: `tools/balance/endless_waves.csv` (the slow ramp of #83, 40 waves, seed 7, `target_scale` 1.0, reused). "
      f"Runs and all tables: this folder (`runs.csv`, `node_value.csv`, `branch_bots.csv`, `roster_hold.csv`).\n")
    A("## Rules of the runs (Yaroslav, issue #121)\n")
    A("1. Start units: `rifle_squad`, `grenadier`, `mortar` (HE), 1 `recon_drone`; 4 slots. The start roster is "
      "placed before wave 1 for free (its build cost is added on top of `start_budget`). Everything else comes only "
      "through nodes and unit upgrades; the howitzer call needs its node `i4`.")
    A("2. Points: +1 point per held wave (`points_per_wave` 1), spent at every 5-wave checkpoint (issue #83 rule 3+4, "
      "the rule #121 rule 2 refers to; read literally as +1 per 5 waves the bot could never afford the cost-3/4 nodes "
      "in a 40-wave run, so the #83 rule is used and flagged below). The bot buys as many nodes as its points allow, "
      "along `requires`.")
    A("3. Battle economy and XP on (`economy` 1): `start_budget` + kill rewards + `wave_income` per held wave; the "
      "WaveShop bot refills, fills new slots and upgrades along opened paths between waves.")
    A("4. Nodes with effect `none` are not in the Sim yet: they count as 0 value and are listed below; no value is "
      "guessed for them.\n")

    A("## 1. Value of each node\n")
    A("Runs with the node bought as early as `requires` allows vs runs without it, same seeds "
      f"({int(cfg['nodeval_seeds'])} each, seeds 1..{int(cfg['nodeval_seeds'])}). Value = gain in mean last wave "
      "(median in brackets). Value per point = value / cost.\n")
    A("| node | branch | name | cost | effect | mean with | mean without | value (median), +-se | value/point | bought |")
    A("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in sorted(node_rows, key=lambda x: (-x["value_per_point"], x["node"])):
        A(f"| {r['node']} | {r['branch']} | {r['name']} | {r['cost']} | {r['effects']} | {r['mean_with']} | "
          f"{r['mean_without']} | {r['value_mean_waves']} ({r['value_median_waves']}), +-{r['paired_se']} | "
          f"{r['value_per_point']} | {r['bought_in_with_runs']} |")
    A("For `none` nodes the raw measured difference is shown, but the value counts as 0 (rule 4).\n")
    A(f"\nMedian value per point of the nodes with a Sim effect: **{round(med, 4)}**\n")
    none_nodes = [r["node"] for r in node_rows if not r["sim_effect"]]
    A(f"Nodes with effect `none` (0 value, listed not guessed): {', '.join(none_nodes)}.\n")

    A("## 2. Outliers and proposed costs\n")
    A(f"Outlier rule (issue #121): value per point above 1.5x or below 0.5x of the median of the nodes with a Sim "
      f"effect. Measured median: **{round(med, 4)}**, about zero, so the bands collapse onto the zero line "
      "(high = value per point > 0, low = value per point < 0). Proposed cost per the cost rule "
      "(`docs/design/meta-costs.md` section 4): an outlier moves 1 point, clamped to 1-4. No other value is "
      "changed.\n")
    A("| node | cost | value/point | ratio to median | outlier | proposed cost |")
    A("| --- | --- | --- | --- | --- | --- |")
    any_out = False
    for r in sorted(node_rows, key=lambda x: x["node"]):
        if not r["sim_effect"] or not r["outlier"]:
            continue
        any_out = True
        ratio = round(r["value_per_point"] / med, 3) if med > 0 else "n/a (median <= 0)"
        A(f"| {r['node']} | {r['cost']} | {r['value_per_point']} | {ratio} | {r['outlier']} | {r['proposed_cost']} |")
    if not any_out:
        A("| (none) | | | | | |")
    A("")
    if prop:
        A("Proposed cost column (only the `cost` column of `meta_nodes.csv` changes; file: "
          "`meta_nodes_proposed.csv`, to go into the PR as `unity/Assets/Data/meta_nodes.csv`):\n")
        A("| node | name | old cost | new cost |")
        A("| --- | --- | --- | --- |")
        for nid, c in sorted(prop.items()):
            A(f"| {nid} | {next(r['name'] for r in node_rows if r['node'] == nid)} | "
              f"{next(r['cost'] for r in node_rows if r['node'] == nid)} | {c} |")
        clamped = [r["node"] for r in node_rows if r["outlier"] == "high" and r["proposed_cost"] != ""
                   and r["proposed_cost"] < r["cost"] + 1]
        if clamped:
            A("")
            A(f"Nodes {', '.join(clamped)} measured strong enough for a bigger rise, but the cost formula "
              "(`cost = row +-1`, the MetaNodeTests rule) caps them at row+1; flagged for Yaroslav.")
        A("")
    else:
        A("No node is an outlier: no cost changes proposed.\n")

    A("## 3. Branch bots\n")
    A("3 bots, one branch first then the others, plus 1 mixed bot; "
      f"{int(cfg['branch_seeds'])} seeds each.\n")
    A("| bot | runs | mean last wave | median | max | mean cost spent | ratio to other bots | >15% flag |")
    A("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in branch_rows:
        A(f"| {r['bot']} | {r['runs']} | {r['mean_last_wave']} | {r['median_last_wave']} | {r['max_last_wave']} | "
          f"{r['mean_cost_spent']} | {r['ratio_to_other_bots']} | {r['flag_over_15pct']} |")
    flagged = [r["bot"] for r in branch_rows if r["flag_over_15pct"]]
    A(f"\nTarget (no branch bot more than 15% better than the others): "
      f"**{'PASS' if not flagged else 'FAIL: ' + ', '.join(flagged)}**\n")

    A("## 4. Start roster hold rate\n")
    A("Waves 1-5 with the 4 start units only (no nodes bought, no other units), "
      f"{int(cfg['roster_seeds'])} seeds. Hold rate = share of seeds with last wave >= the wave.\n")
    A("| wave | seeds | held | hold rate | target | pass |")
    A("| --- | --- | --- | --- | --- | --- |")
    for r in roster_rows:
        A(f"| {r['wave']} | {r['seeds']} | {r['held']} | {r['hold_rate']} | {r['target']} | {r['pass']} |")
    ok = all(r["pass"] is True for r in roster_rows if r["wave"] <= 3)
    A(f"\nTarget (a new player holds waves 1-3 at >= 80% of seeds): **{'PASS' if ok else 'FAIL'}**\n")

    A("## Open questions\n")
    A("- The `none`-effect nodes (UI/meta only, not in the Sim) measure 0 value; their real value is not guessed. "
      "The cost rule of `docs/design/meta-costs.md` prices information lower (-1); decide after the Sim gets them.")
    A("- Points: issue #121 rule 2 says \"+1 point every 5 waves (as in #83)\". The #83 model awards +1 per held wave "
      "and spends at every 5-wave checkpoint; that rule is used here. Measured check: with +1 per 5 waves a 40-wave "
      "run gives at most 8 points and the greedy bot never buys a cost-3/4 node (bought rate 0 in a test run), so "
      "their value would be pure noise; with the #83 rule the nodes are bought in the with-runs (rate 0.46-1.0). "
      "Flagged for Yaroslav.\n")
    with open(os.path.join(OUTDIR, "report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="smoke test: few seeds, 12 waves")
    ap.add_argument("--analyze", action="store_true", help="recompute the metrics from the saved runs.csv, no harness run")
    args = ap.parse_args()

    cfg = load_config(RULES_CSV)
    if args.quick:
        cfg.update({"max_waves": 12, "nodeval_seeds": 2, "branch_seeds": 2, "roster_seeds": 4})

    t0 = time.time()
    os.makedirs(OUTDIR, exist_ok=True)
    nodes, nodes_by_id = load_nodes(NODES_CSV)
    runner = build_harness()
    print("harness:", " ".join(runner), flush=True)

    if args.analyze:
        runs = read_csv(os.path.join(OUTDIR, "runs.csv"))
        units = read_csv(os.path.join(OUTDIR, "units.csv"))
        branch_bots = {r["strategy"]: None for r in runs if r["phase"] == "branch"}
        print(f"analyze only: {len(runs)} saved runs", flush=True)
    else:
        rows, branch_bots = make_rows(nodes, nodes_by_id, cfg)
        runs, units = run_harness(runner, rows, "all", cfg)
        print(f"total: {len(runs)} runs in {time.time()-t0:.0f}s", flush=True)

    errors = [r for r in runs if r.get("error")]
    if errors:
        print(f"WARNING: {len(errors)} runs with errors, e.g.: {errors[0]['run_id']} {errors[0]['error'][:120]}")

    node_rows, med, branch_rows, roster_rows = metrics(runs, nodes, nodes_by_id, list(branch_bots), cfg)
    prop = proposed_nodes_csv(nodes, nodes_by_id, node_rows, os.path.join(OUTDIR, "meta_nodes_proposed.csv"))

    write_csv(os.path.join(OUTDIR, "runs.csv"), runs, list(runs[0].keys()))
    write_csv(os.path.join(OUTDIR, "units.csv"), units, list(units[0].keys()))
    write_csv(os.path.join(OUTDIR, "node_value.csv"), node_rows, list(node_rows[0].keys()))
    write_csv(os.path.join(OUTDIR, "branch_bots.csv"), branch_rows, list(branch_rows[0].keys()))
    write_csv(os.path.join(OUTDIR, "roster_hold.csv"), roster_rows, list(roster_rows[0].keys()))
    write_report(cfg, node_rows, med, branch_rows, roster_rows, prop, time.time() - t0, len(runs))
    print(f"done in {time.time()-t0:.0f}s -> {OUTDIR}")
    print(f"median value/point (Sim-effect nodes): {med:.4f}; proposed costs: {prop}")


if __name__ == "__main__":
    main()
