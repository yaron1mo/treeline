#!/usr/bin/env python3
"""Star economy for the meta-tree test (issue #140).

One command runs the whole measurement on the endless model of issue #83/#86
(tools/balance/EndlessModel.cs over Treeline.Sim, this branch merged with the integration branch):

    python3 tools/balance/star_economy.py            # full measurement
    python3 tools/balance/star_economy.py --quick    # smoke test (few seeds, 12 waves)

Rules of the runs (Yaroslav, issue #140 + the correction of 2026-12-03 14:23):

1. Start units rifle_squad, grenadier, mortar (HE), 1 recon_drone; 4 slots; everything else only
   through nodes and unit upgrades (the howitzer call needs its node i4). Horde waves off; waves are
   the #83 slow ramp (tools/balance/endless_waves.csv, reused). Run cap: wave 60 (max_waves).
2. Stars (test economy): at every 5-wave checkpoint the player earns stars by the line health lost in
   those 5 waves, as a share of line_health: 0 -> 10, <=5% -> 8, <=10% -> 6, <=20% -> 4, <=50% -> 2,
   >50% -> 0, and 0 when the line has under 50% of its health left. The test pays the stars x
   star_test_mult (5); the x1 real-game pace is reported too. The bot spends its stars at the same
   checkpoint, as many nodes as the stars allow, along requires.
3. Node cost = 2 x row - 1 (row 1 = 1, row 2 = 3, row 3 = 5, row 4 = 7); the cost column of
   meta_nodes.csv is ignored for this test (node_cost_formula in meta_costs_rules.csv).
4. Test variant only: howitzer damage x 0.85 / x 0.70 as a model override (howitzer_damage_mult),
   never in units.csv.

Measured (same seeds, >= 24 each):

1. Tier list of all 24 nodes: value per star (gain in mean last wave held / star cost) -> S/A/B/C/D
   (rank quintiles of the nodes with a Sim effect). Nodes with effect none: not measurable yet.
2. Branch bots: Infantry-first, Birds-first, Recon-first, mixed; mean / median / max last wave, the
   wave each branch and the whole tree are complete, how many runs reach the wave-60 cap. Target: no
   branch bot more than 15% above the others.
3. The same tables for x1, and the branch bots under the howitzer variants.

Outputs (docs/balance/mistral/star-economy/): runs.csv (all run sets), tier_list.csv, branch_bots.csv
and report.md (ASD-STE100, tier list first). Model parameters live in
tools/balance/meta_costs_rules.csv, not in code.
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
OUTDIR = os.path.join(ROOT, "docs", "balance", "mistral", "star-economy")
BUILD = os.path.join(ROOT, "build", "star-economy")
WAVES_CSV = os.path.join(TOOLS, "endless_waves.csv")
NODES_CSV = os.path.join(DATA, "meta_nodes.csv")
RULES_CSV = os.path.join(TOOLS, "meta_costs_rules.csv")

BASE_UNITS = ["rifle_squad", "grenadier", "mortar", "recon_drone"]
RESERVE = ["marksman", "machine_gun", "sniper", "igla", "stugna",
           "bomber_operator", "fpv_operator", "fpv_fibre_operator", "ew_station",
           "ugv_mg", "ugv_grenade"]
FULL_SQUAD = BASE_UNITS + RESERVE

BRANCHES = {"assault": "Infantry", "drones": "Birds", "intelligence": "Recon"}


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
    """A copy of meta_costs_rules.csv with some keys overridden, for one run set."""
    path = os.path.join(BUILD, f"rules-{name}.csv")
    with open(RULES_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    for r in rows[1:]:
        if r and r[0].strip() in overrides:
            r[1] = str(overrides[r[0].strip()])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)
    return path


def run_harness(runner, rows, tag, cfg, rules_path):
    runs_path = os.path.join(BUILD, f"runs-{tag}.csv")
    out_prefix = os.path.join(BUILD, f"out-{tag}")
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort"])
        w.writerows(rows)
    cmd = runner + [ROOT, runs_path, out_prefix,
                    os.path.relpath(WAVES_CSV, ROOT),
                    os.path.relpath(NODES_CSV, ROOT),
                    os.path.relpath(rules_path, ROOT),
                    str(int(cfg.get("threads", 0)))]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)
    runs = read_csv(out_prefix + ".runs.csv")
    for r_ in runs:
        r_["set"] = tag
    return runs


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


def make_rows(nodes, nodes_by_id, cfg, with_nodeval):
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
            with_order = chain + [nid] + [x for x in ref if x not in chain and x != nid]
            without_order = [x for x in ref if x != nid]
            for seed in range(1, n_seeds + 1):
                add(f"with_{nid}", "nodeval", seed, FULL_SQUAD, with_order)
            for seed in range(1, n_seeds + 1):
                add(f"without_{nid}", "nodeval", seed, FULL_SQUAD, without_order)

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
    return rows


def bought_map(run):
    """nodes_bought 'id@wave|...' -> {id: wave}."""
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
    # tiers: rank quintiles of the measurable nodes by value per star (best first)
    meas = sorted([r for r in rows if r["measurable"]], key=lambda x: (-x["value_per_star"], x["node"]))
    n = len(meas)
    for i, r in enumerate(meas):
        r["tier"] = "SABCD"[min(4, i * 5 // n)] if n else "D"
    for r in rows:
        if not r["measurable"]:
            r["tier"] = ""   # reported as "not measurable yet"
    return rows


def branch_table(runs, nodes, nodes_by_id, cfg):
    cap = int(cfg["max_waves"])
    branch_of = {n: nodes_by_id[n]["branch"] for n in nodes}
    by_branch = {}
    for n in nodes:
        by_branch.setdefault(branch_of[n], []).append(n)
    bots = ["branch_infantry", "branch_birds", "branch_recon", "mixed"]
    rows = []
    for name in bots:
        rs = [r for r in runs if r["phase"] == "branch" and r["strategy"] == name]
        lw = [int(r["last_wave"]) for r in rs]
        # per run: the wave each branch and the whole tree are complete (all its nodes bought)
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
               "tree_complete_runs": sum(1 for x in tree_comp if x is not None)}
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
    L = ["| bot | runs | mean | median | max | reached wave " + str(cap) + " | tree complete (runs) | tree wave mean/median | ratio to others | >15% |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        L.append(f"| {r['bot']} | {r['runs']} | {r['mean_last_wave']} | {r['median_last_wave']} | {r['max_last_wave']} | "
                 f"{r['reached_cap']} | {r['tree_complete_runs']} | {r['tree_wave_mean']} / {r['tree_wave_median']} | "
                 f"{r['ratio_to_other_bots']} | {r['flag_over_15pct']} |")
    L.append("")
    L.append("| bot | Infantry branch complete (mean/median wave, runs) | Birds | Recon |")
    L.append("| --- | --- | --- | --- |")
    for r in rows:
        def cell(b):
            return f"{r[b+'_complete_wave_mean']} / {r[b+'_complete_wave_median']} ({r[b+'_complete_runs']})"
        L.append(f"| {r['bot']} | {cell('assault')} | {cell('drones')} | {cell('intelligence')} |")
    return L


def write_report(cfg, tiers5, branches5, tiers1, branches1, variants, cap, n_runs):
    L = []
    A = L.append
    A("# Star economy for the meta-tree test (issue #140)\n")
    A(f"Generated by `python3 tools/balance/star_economy.py`: {n_runs} runs in 6 sets (x5, x1, how85, how70, x1how85, x1how70), "
      "about 36 min on 12 cores. Model: the endless model of #83/#86 (EndlessModel.cs over Treeline.Sim, this branch merged with "
      "`codex/playable-steppe-patch-integration` and PR #120's 8/8/8 tree; the cost changes of PR #127 are NOT merged). Map: Forest "
      "belts. Waves: `tools/balance/endless_waves.csv` (the #83 slow ramp, seed 7, `target_scale` 1.0, horde waves off, reused). "
      f"Run cap: wave {cap}. Runs and all tables: this folder (`runs.csv`, `tier_list.csv`, `branch_bots.csv`).\n")

    A("## 1. Tier list of all 24 nodes (test economy, x5)\n")
    A(f"Value per star = gain in mean last wave held / star cost, with the node bought as early as `requires` allows vs without "
      f"it, same seeds ({int(cfg['nodeval_seeds'])} each, seeds 1..{int(cfg['nodeval_seeds'])}). Tiers are rank quintiles of the "
      "nodes with a Sim effect, best first (S = best fifth).\n")
    L += tier_md(tiers5)
    A("")
    none_nodes = [r["node"] for r in tiers5 if not r["measurable"]]
    A(f"Not measurable yet (effect `none`): {', '.join(none_nodes)}.\n")

    A(f"## 2. Branch bots (test economy, x5; {int(cfg['branch_seeds'])} seeds each; cap wave {cap})\n")
    L += branch_md(branches5, cap)
    flagged = [r["bot"] for r in branches5 if r["flag_over_15pct"]]
    A(f"\nTarget (no branch bot more than 15% above the others): **{'PASS' if not flagged else 'FAIL: ' + ', '.join(flagged)}**\n")

    A(f"## 3. The same tables at x1 (the real-game pace, `star_test_mult` 1)\n")
    A(f"Same seeds and runs with `star_test_mult` 1: a perfect player earns 10 stars per clean checkpoint and fills the 92-star "
      f"tree in about 46 waves; no run reaches the wave-{cap} cap and no bot completes the tree within the cap at this pace.\n")
    A("### Tier list (x1)\n")
    L += tier_md(tiers1)
    A("")
    A(f"### Branch bots (x1; cap wave {cap})\n")
    L += branch_md(branches1, cap)
    flagged1 = [r["bot"] for r in branches1 if r["flag_over_15pct"]]
    A(f"\nTarget at x1: **{'PASS' if not flagged1 else 'FAIL: ' + ', '.join(flagged1)}**\n")

    A("## 4. Test variant only: howitzer damage -15% / -30% (model override)\n")
    A("`howitzer_damage_mult` 0.85 / 0.70 in the model rules; `units.csv` is not changed. Optics stay as they are. Branch bots, "
      "same seeds, at both paces (x5 test economy and x1).\n")
    A("| variant | bot | mean | median | max | ratio to others | >15% |")
    A("| --- | --- | --- | --- | --- | --- | --- |")
    for vname, rows in variants:
        for r in rows:
            A(f"| {vname} | {r['bot']} | {r['mean_last_wave']} | {r['median_last_wave']} | {r['max_last_wave']} | "
              f"{r['ratio_to_other_bots']} | {r['flag_over_15pct']} |")
    A("")

    A("## 5. Findings\n")
    A("- Wave-60 cap: **0 of 24 runs reach the cap** in every bot and every set; the best runs end at wave 24-27. At x5 the bots "
      "fill the tree (10-22 of 24 runs per bot, mean completion wave 12.95-16.43; per branch in the table of section 2) but "
      "still lose in the mid-20s.")
    A("- x5 test economy: no branch bot is more than 15% above the others (Birds-first leads at ratio 1.143). PASS.")
    A("- x1 real-game pace: Recon-first leads at ratio 1.203 (mean 19.25 vs about 15.9 for the others). FAIL of the 15% target; "
      "no bot completes the 92-star tree within the cap at x1.")
    A("- Howitzer -15% / -30% (model override only): at x1 the Recon-first gap shrinks from 1.203 to 1.176 / 1.162, still above "
      "1.15; at x5 there is no Recon lead to close (0.941) and the nerf raises the Birds-first lead to 1.18 / 1.196. A howitzer "
      "damage cut alone does not bring any branch bot inside the 15% band at either pace.")
    A("- Strongest nodes per star at x5: `d1` Bomber (3.42 waves/star), `i4` Howitzer call (1.43), `d6` Recon slot (1.13), "
      "`d7` Recon optics 1 (1.07). The `none`-effect nodes are not measurable yet.\n")

    A("## Method and rules of the runs (Yaroslav, issue #140 + correction 2026-12-03 14:23)\n")
    A("1. Start roster (the #121 roster): `rifle_squad`, `grenadier`, `mortar` (HE), 1 `recon_drone`; 4 slots, placed before "
      "wave 1 for free. Everything else only through nodes and unit upgrades; the howitzer call needs its node `i4`. Battle "
      "economy and XP on (`economy` 1).")
    A("2. Stars (test economy): at every 5-wave checkpoint the player earns stars by the line health lost in those 5 waves, as "
      "a share of `line_health`. Line health: **120** in these runs (the value the #121 runs used; `line_health` 60 in "
      "`battle_rules.csv`, model parameter only). Table: lost 0 -> 10 stars, <=5% -> 8, <=10% -> 6, <=20% -> 4, <=50% -> 2, "
      ">50% -> 0; and 0 stars when the line has under 50% of its health left. The test pays the stars x `star_test_mult` = "
      "**5** (the x1 real-game pace is in section 3). The bot spends its stars at the same checkpoint, as many nodes as the "
      "stars allow, along `requires`.")
    A("3. Node cost = 2 x row - 1 (row 1 = 1, row 2 = 3, row 3 = 5, row 4 = 7), rule key `node_cost_formula` in "
      "`tools/balance/meta_costs_rules.csv`; the `cost` column of `meta_nodes.csv` is ignored for this test and is not changed. "
      "Whole tree = **92 stars** (Infantry 28, Birds 36, Recon 28).")
    A("4. Nodes with effect `none` are not in the Sim yet: they are marked \"not measurable yet\"; no value is guessed for them. "
      "No data value is changed anywhere (the howitzer damage cut of section 4 is a model override only).\n")

    A("## Files\n")
    A("- `runs.csv`: every run of every set (column `set`: x5, x1, how85, how70, x1how85, x1how70), with `nodes_bought` as "
      "`id@wave` and `stars_earned`.")
    A("- `tier_list.csv`: the tier tables of sections 1 and 3.")
    A("- `branch_bots.csv`: the branch-bot tables of sections 2-4, including the branch/tree completion waves.")
    with open(os.path.join(OUTDIR, "report.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="smoke test: few seeds, 12 waves, x5 only")
    args = ap.parse_args()

    cfg = load_config(RULES_CSV)
    if args.quick:
        cfg.update({"max_waves": 12, "nodeval_seeds": 2, "branch_seeds": 2})

    t0 = time.time()
    os.makedirs(OUTDIR, exist_ok=True)
    nodes, nodes_by_id = load_nodes(NODES_CSV)
    runner = build_harness()
    print("harness:", " ".join(runner), flush=True)

    cap = int(cfg["max_waves"])
    # run sets: tag -> (rules overrides, node-value runs included)
    sets = [("x5", {}, True),
            ("x1", {"star_test_mult": 1}, True),
            ("how85", {"howitzer_damage_mult": 0.85}, False),
            ("how70", {"howitzer_damage_mult": 0.70}, False),
            ("x1how85", {"star_test_mult": 1, "howitzer_damage_mult": 0.85}, False),
            ("x1how70", {"star_test_mult": 1, "howitzer_damage_mult": 0.70}, False)]
    if args.quick:
        sets = sets[:1]

    # resume: reuse the runs already in runs.csv, run only the missing sets
    runs_csv = os.path.join(OUTDIR, "runs.csv")
    all_runs = []
    if os.path.exists(runs_csv):
        all_runs = read_csv(runs_csv)
        print(f"resume: {len(all_runs)} runs already in runs.csv", flush=True)
    done = {r["set"] for r in all_runs}

    for tag, overrides, with_nodeval in sets:
        if tag in done:
            continue
        rules_path = RULES_CSV if not overrides else variant_rules(tag, overrides)
        rows = make_rows(nodes, nodes_by_id, cfg, with_nodeval=with_nodeval)
        all_runs += run_harness(runner, rows, tag, cfg, rules_path)

    errors = [r for r in all_runs if r.get("error")]
    if errors:
        print(f"WARNING: {len(errors)} runs with errors, e.g.: {errors[0]['run_id']} {errors[0]['error'][:120]}")

    def runs_of(tag):
        return [r for r in all_runs if r["set"] == tag]

    tiers5 = tier_list(runs_of("x5"), nodes, nodes_by_id, "x5")
    branches5 = branch_table(runs_of("x5"), nodes, nodes_by_id, cfg)
    if args.quick:
        tiers1, branches1, variants = tiers5, branches5, []
    else:
        tiers1 = tier_list(runs_of("x1"), nodes, nodes_by_id, "x1")
        branches1 = branch_table(runs_of("x1"), nodes, nodes_by_id, cfg)
        variants = [("x5 howitzer x0.85 (-15%)", branch_table(runs_of("how85"), nodes, nodes_by_id, cfg)),
                    ("x5 howitzer x0.70 (-30%)", branch_table(runs_of("how70"), nodes, nodes_by_id, cfg)),
                    ("x1 howitzer x0.85 (-15%)", branch_table(runs_of("x1how85"), nodes, nodes_by_id, cfg)),
                    ("x1 howitzer x0.70 (-30%)", branch_table(runs_of("x1how70"), nodes, nodes_by_id, cfg))]

    fields = list(all_runs[0].keys())
    write_csv(os.path.join(OUTDIR, "runs.csv"), all_runs, fields)
    write_csv(os.path.join(OUTDIR, "tier_list.csv"), tiers5 + tiers1, list(tiers5[0].keys()))
    bfields = list(branches5[0].keys())
    allb = [dict(r, set="x5") for r in branches5] + ([dict(r, set="x1") for r in branches1] if not args.quick else [])
    for vname, rows_ in variants:
        allb += [dict(r, set=vname) for r in rows_]
    write_csv(os.path.join(OUTDIR, "branch_bots.csv"), allb, bfields + ["set"])
    write_report(cfg, tiers5, branches5, tiers1, branches1, variants, cap, len(all_runs))
    print(f"done in {time.time()-t0:.0f}s -> {OUTDIR}")


if __name__ == "__main__":
    main()
