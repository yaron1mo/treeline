#!/usr/bin/env python3
"""Issue #174: tree balance by builds, not by a greedy bot.

Runs the waves-v1 harness (#171: waves.csv, rules-base.csv, meta_nodes_test.csv) with two
new bot modes added by harness/make_harness_174.py:

  strategy "plan"  - saving bot: at every 5-wave checkpoint it buys only the next target of
                     its plan (node_order) and stops at the first target it cannot afford;
  loadout column   - a fixed set of meta nodes granted free at wave 1 (value without economy).

Subcommands:
  build      - build the harness into build/ (local artifact, not committed)
  loadout    - run the loadout test sets (16 seeds each, x1 star pace)
  plans      - run the fixed build plans (16 seeds, x1 and x5)
  evo        - evolutionary search over build orders (pop 40, 15 generations, 16 seeds,
               fitness = mean last wave held), then confirm the top 10 on 32 new seeds
  summarize  - aggregate runs/*.runs.csv into runs/summary/*.csv

    python3 docs/balance/mistral/tree-builds/tree_builds.py build
    python3 docs/balance/mistral/tree-builds/tree_builds.py loadout
    python3 docs/balance/mistral/tree-builds/tree_builds.py plans
    python3 docs/balance/mistral/tree-builds/tree_builds.py evo
    python3 docs/balance/mistral/tree-builds/tree_builds.py summarize

Raw harness output lands in runs/<tag>.{runs,units,wave_times,wave_types,step_times}.csv.
The build/ directory is a local artifact and is not committed.
"""

import argparse
import csv
import os
import random
import shutil
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
BUILD = os.path.join(HERE, "build")
RUNS = os.path.join(HERE, "runs")
SIM = os.path.join(ROOT, "unity", "Assets", "Scripts", "Sim")
TOOLS = os.path.join(ROOT, "tools", "balance")
WAVES = os.path.join(HERE, "waves.csv")
NODES = os.path.join(HERE, "meta_nodes.csv")
RULES_BASE = os.path.join(HERE, "rules-base.csv")

FORT = 6
LOADOUT_SEEDS = 32          # loadout test: same seeds for every set
PLAN_SEEDS = 32             # fixed build plans
EVO_SEEDS = 16              # fitness seeds
EVO_CONFIRM_SEEDS = 32      # confirmation seeds (101..132, new)
EVO_POP = 40
EVO_GENS = 15
EVO_TOP_CONFIRM = 10


# ---- the test tree (meta_nodes.csv of #171) ----------------------------------------------

def read_nodes():
    by_id, order = {}, []
    with open(NODES, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["node"] not in by_id:
                by_id[r["node"]] = r
                order.append(r["node"])
    return order, by_id


def closure(nid, by_id):
    out = []

    def visit(x):
        if x in out:
            return
        for req in (by_id[x]["requires"].split() if by_id[x]["requires"] else []):
            visit(req)
        out.append(x)
    visit(nid)
    return out


def branch_of(nid, by_id):
    return by_id[nid]["branch"]


def topo(nodes, by_id):
    """Stable topological order: requires always before the node."""
    out, placed = [], set()
    for n in nodes:
        stack = [n]
        while stack:
            x = stack[-1]
            if x in placed:
                stack.pop()
                continue
            reqs = [r for r in (by_id[x]["requires"].split() if by_id[x]["requires"] else []) if r not in placed]
            if reqs:
                stack.extend(reqs)
                continue
            placed.add(x)
            out.append(x)
            stack.pop()
    return out


NODE_ORDER, BY_ID = read_nodes()
BRANCHES = ["assault", "drones", "intelligence"]
BRANCH_NODES = {b: [n for n in NODE_ORDER if branch_of(n, BY_ID) == b] for b in BRANCHES}
ROW34 = [n for n in NODE_ORDER if int(BY_ID[n]["tier"]) >= 3]


# ---- harness build and run ----------------------------------------------------------------

def build_harness():
    os.makedirs(BUILD, exist_ok=True)
    em148 = os.path.join(BUILD, "EndlessModel-148.cs")
    if not os.path.exists(em148):
        r = subprocess.run(["git", "show", "origin/mistral/issue-148:tools/balance/EndlessModel.cs"],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode != 0:
            sys.exit("cannot read the #148 harness from origin/mistral/issue-148:\n" + r.stderr)
        open(em148, "w", encoding="utf-8").write(r.stdout)
    em171 = os.path.join(BUILD, "EndlessModel-171.cs")
    subprocess.run([sys.executable, os.path.join(HERE, "harness", "make_harness_171.py"),
                    em148, em171], check=True, cwd=HERE)
    subprocess.run([sys.executable, os.path.join(HERE, "harness", "make_harness_174.py"),
                    em171, os.path.join(BUILD, "EndlessModel.cs")], check=True, cwd=HERE)
    subprocess.run([sys.executable, os.path.join(HERE, "harness", "patch_battle.py"),
                    os.path.join(SIM, "Battle.cs"), os.path.join(BUILD, "Battle.cs")], check=True, cwd=HERE)

    dotnet = shutil.which("dotnet") or (os.path.exists(r"C:\Program Files\dotnet\dotnet") and r"C:\Program Files\dotnet\dotnet")
    if not dotnet:
        sys.exit("no dotnet SDK found")
    ver = subprocess.run([dotnet, "--version"], capture_output=True, text=True).stdout.strip()
    major, minor = ver.split(".")[:2]
    tfm = f"net{major}.{minor}"
    csproj = os.path.join(BUILD, "tree-builds.csproj")
    sim_files = [f for f in os.listdir(SIM) if f.endswith(".cs") and f != "Battle.cs"]
    sim_includes = "\n".join(
        '    <Compile Include="..\\..\\..\\..\\..\\unity\\Assets\\Scripts\\Sim\\%s" />' % f for f in sim_files)
    with open(csproj, "w", encoding="utf-8") as fh:
        fh.write("""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>%s</TargetFramework>
    <EnableDefaultCompileItems>false</EnableDefaultCompileItems>
    <Nullable>disable</Nullable>
    <ImplicitUsings>disable</ImplicitUsings>
    <AssemblyName>tree-builds</AssemblyName>
    <AllowUnsafeBlocks>false</AllowUnsafeBlocks>
  </PropertyGroup>
  <ItemGroup>
%s
    <Compile Include="Battle.cs" />
    <Compile Include="..\\..\\..\\..\\..\\tools\\balance\\Routes.cs" />
    <Compile Include="..\\..\\..\\..\\..\\tools\\balance\\WaveShop.cs" />
    <Compile Include="EndlessModel.cs" />
  </ItemGroup>
</Project>
""" % (tfm, sim_includes))
    subprocess.run([dotnet, "build", csproj, "-c", "Release", "-v", "q"], check=True, cwd=BUILD)
    return [dotnet, os.path.join(BUILD, "bin", "Release", tfm, "tree-builds.dll")]


def variant_rules(name, star_mult):
    path = os.path.join(BUILD, f"rules-{name}.csv")
    rows = list(csv.reader(open(RULES_BASE, newline="", encoding="utf-8")))
    for r in rows[1:]:
        if r and r[0].strip() == "star_test_mult":
            r[1] = str(star_mult)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)
    return path


def run_set(runner, tag, rows, star_mult):
    os.makedirs(RUNS, exist_ok=True)
    runs_path = os.path.join(BUILD, f"runs-{tag}.csv")
    out_prefix = os.path.join(RUNS, tag)
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort", "loadout"])
        w.writerows(rows)
    rules = variant_rules(tag.split("_")[0], star_mult)
    cmd = runner + [ROOT, runs_path, out_prefix,
                    os.path.relpath(WAVES, ROOT), os.path.relpath(NODES, ROOT),
                    os.path.relpath(rules, ROOT), "0"]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)


def run_rows(runner, tag, rows, star_mult=1):
    """rows: list of (phase, strategy, seed, node_order, fort, loadout)."""
    table = [[i + 1, ph, st, sd, "", no, fort, lo]
             for i, (ph, st, sd, no, fort, lo) in enumerate(rows)]
    run_set(runner, tag, table, star_mult)


# ---- set definitions ----------------------------------------------------------------------

def loadout_sets():
    sets = {}
    for pace in ("x1",):
        rows, rid = [], [1]

        def add(phase, loadout):
            for seed in range(1, LOADOUT_SEEDS + 1):
                rows.append((phase, "plan", seed, "", FORT, ">".join(loadout)))
                rid[0] += 1

        add("base", [])
        for n in NODE_ORDER:
            add(f"single_{n}", closure(n, BY_ID))
        add("path_assault", ["a1", "a2", "a3"])
        add("path_drones", ["d1", "d2", "d4", "d5"])
        add("path_intel", ["i2", "i4"])
        add("path_intel_deep", ["i2", "i7", "i8"])
        for b in BRANCHES:
            add(f"branch_{b}", BRANCH_NODES[b])
        # pairs of row-3/4 nodes across branches (with their requires closure)
        for i in range(len(ROW34)):
            for j in range(i + 1, len(ROW34)):
                a, b = ROW34[i], ROW34[j]
                if branch_of(a, BY_ID) == branch_of(b, BY_ID):
                    continue
                add(f"pair_{a}_{b}", sorted(set(closure(a, BY_ID) + closure(b, BY_ID))))
        sets[pace] = rows
    return sets


def plan_defs():
    plans = {}
    plans["rush_d5"] = ["d1", "d2", "d4", "d5"]                       # Fibre-optic FPV
    plans["rush_d8"] = ["d6", "d7", "d8"]                             # Recon optics 2
    plans["rush_a3"] = ["a1", "a2", "a3"]                             # Fire discipline
    plans["rush_i8"] = ["i2", "i7", "i8"]                             # Mortar crew
    for b in BRANCHES:
        rest = [n for n in NODE_ORDER if branch_of(n, BY_ID) != b]
        plans[f"first_{b}"] = topo(BRANCH_NODES[b] + rest, BY_ID)
    # balanced: round-robin over branches inside each row (topo-stable)
    balanced = []
    by_row = {}
    for n in NODE_ORDER:
        by_row.setdefault(int(BY_ID[n]["tier"]), []).append(n)
    for row in sorted(by_row):
        balanced.extend(topo(by_row[row], BY_ID))
    plans["balanced"] = topo(balanced, BY_ID)
    # cheap nodes first: by row (cost = 2*row-1), then id
    plans["cheap_first"] = topo(sorted(NODE_ORDER, key=lambda n: (int(BY_ID[n]["tier"]), n)), BY_ID)
    return plans


def plans_sets():
    sets = {}
    plans = plan_defs()
    for pace in ("x1", "x5"):
        rows = []
        for name, order in plans.items():
            for seed in range(1, PLAN_SEEDS + 1):
                rows.append((name, "plan", seed, ">".join(order), FORT, ""))
        sets[pace] = rows
    return sets


# ---- evolutionary search over build orders --------------------------------------------------

def ox_crossover(a, b, rng):
    """Order crossover on permutations."""
    n = len(a)
    i, j = sorted(rng.sample(range(n), 2))
    child = [None] * n
    child[i:j + 1] = a[i:j + 1]
    fill = [x for x in b if x not in child[i:j + 1]]
    k = 0
    for pos in list(range(0, i)) + list(range(j + 1, n)):
        child[pos] = fill[k]
        k += 1
    return child


def mutate(g, rng):
    g = list(g)
    if rng.random() < 0.5:  # swap two positions
        i, j = rng.sample(range(len(g)), 2)
        g[i], g[j] = g[j], g[i]
    else:                   # move one node to another position
        i, j = rng.sample(range(len(g)), 2)
        g.insert(j, g.pop(i))
    return g


def read_last_waves(tag):
    path = os.path.join(RUNS, f"{tag}.runs.csv")
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["error"]:
                continue
            out[int(r["run_id"])] = int(r["last_wave"])
    return out


def evo_fitness(runner, genome, seeds, gen, star_mult=1):
    rows = [(f"g{gen}", "plan", s, ">".join(genome), FORT, "") for s in seeds]
    tag = f"evo_g{gen:02d}_{abs(hash(tuple(genome))) % 100000:05d}"
    run_rows(runner, tag, rows, star_mult)
    lw = read_last_waves(tag)
    vals = [lw[i + 1] for i in range(len(rows)) if (i + 1) in lw]
    if len(vals) < len(rows) // 2:
        sys.exit(f"too many errors in {tag}")
    return statistics.mean(vals), tag


def cmd_evo(args):
    runner = build_harness()
    print("harness built", flush=True)
    rng = random.Random(174)
    plans = plan_defs()
    seed_plans = [plans["rush_d5"], plans["rush_d8"], plans["rush_a3"], plans["rush_i8"],
                  plans["first_assault"], plans["first_drones"], plans["first_intelligence"],
                  plans["balanced"], plans["cheap_first"]]
    pop = []
    for p in seed_plans:
        full = list(p) + [n for n in NODE_ORDER if n not in p]   # seed plans may list only their targets first
        pop.append(full)
    while len(pop) < EVO_POP:
        g = NODE_ORDER[:]
        rng.shuffle(g)
        pop.append(g)
    seeds = list(range(1, EVO_SEEDS + 1))
    history = []
    for gen in range(EVO_GENS):
        scored = []
        for g in pop:
            fit, tag = evo_fitness(runner, g, seeds, gen)
            scored.append((fit, g))
        scored.sort(key=lambda x: -x[0])
        history.append(scored)
        best = scored[0]
        print(f"gen {gen:02d}: best {best[0]:.2f}  mean {statistics.mean(s[0] for s in scored):.2f}  "
              f"plan {'>'.join(best[1])}", flush=True)
        nxt = [g for _, g in scored[:4]]  # elitism
        while len(nxt) < EVO_POP:
            a = max(rng.sample(scored, 3), key=lambda x: x[0])[1]
            b = max(rng.sample(scored, 3), key=lambda x: x[0])[1]
            nxt.append(mutate(ox_crossover(a, b, rng), rng))
        pop = nxt
    # confirm the top 10 of the last generation on 32 new seeds
    final = history[-1]
    conf_seeds = list(range(101, 101 + EVO_CONFIRM_SEEDS))
    conf = []
    for rank, (fit, g) in enumerate(final[:EVO_TOP_CONFIRM]):
        cfit, tag = evo_fitness(runner, g, conf_seeds, 900 + rank)
        conf.append((rank, fit, cfit, g))
        print(f"confirm rank {rank}: evo {fit:.2f} -> 32-seed {cfit:.2f}  {'>'.join(g)}", flush=True)
    with open(os.path.join(RUNS, "evo_history.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["gen", "rank", "fitness_mean_last_wave_16seeds", "plan"])
        for gen, scored in enumerate(history):
            for rank, (fit, g) in enumerate(scored):
                w.writerow([gen, rank, f"{fit:.3f}", ">".join(g)])
    with open(os.path.join(RUNS, "evo_confirm.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["rank", "evo_fitness_16seeds", "confirm_mean_last_wave_32newseeds", "plan"])
        for rank, fit, cfit, g in conf:
            w.writerow([rank, f"{fit:.3f}", f"{cfit:.3f}", ">".join(g)])
    print("evo done")


# ---- commands ------------------------------------------------------------------------------

def cmd_loadout(args):
    runner = build_harness()
    print("harness built", flush=True)
    for pace, rows in loadout_sets().items():
        run_rows(runner, f"loadout_{pace}", rows, 1)


def cmd_plans(args):
    runner = build_harness()
    print("harness built", flush=True)
    for pace, rows in plans_sets().items():
        star = 5 if pace == "x5" else 1
        run_rows(runner, f"plans_{pace}", rows, star)


def cmd_summarize(args):
    os.makedirs(os.path.join(RUNS, "summary"), exist_ok=True)
    # loadout summary
    for pace in ("x1",):
        path = os.path.join(RUNS, f"loadout_{pace}.runs.csv")
        if not os.path.exists(path):
            continue
        agg = {}
        with open(path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["error"]:
                    continue
                agg.setdefault(r["phase"], []).append(int(r["last_wave"]))
        with open(os.path.join(RUNS, "summary", f"loadout_{pace}.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["set", "n", "mean_last_wave", "median_last_wave", "min", "max"])
            for k in sorted(agg):
                v = agg[k]
                w.writerow([k, len(v), f"{statistics.mean(v):.2f}", statistics.median(v), min(v), max(v)])
    # plans summary
    for pace in ("x1", "x5"):
        path = os.path.join(RUNS, f"plans_{pace}.runs.csv")
        if not os.path.exists(path):
            continue
        agg = {}
        with open(path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["error"]:
                    continue
                agg.setdefault(r["phase"], []).append(int(r["last_wave"]))
        with open(os.path.join(RUNS, "summary", f"plans_{pace}.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["plan", "n", "mean_last_wave", "median_last_wave", "min", "max"])
            for k in sorted(agg):
                v = agg[k]
                w.writerow([k, len(v), f"{statistics.mean(v):.2f}", statistics.median(v), min(v), max(v)])
    print("summaries written to runs/summary/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "loadout", "plans", "evo", "summarize"])
    args = ap.parse_args()
    if args.cmd == "build":
        build_harness()
        print("harness built")
    elif args.cmd == "loadout":
        cmd_loadout(args)
    elif args.cmd == "plans":
        cmd_plans(args)
    elif args.cmd == "evo":
        cmd_evo(args)
    elif args.cmd == "summarize":
        cmd_summarize(args)


if __name__ == "__main__":
    main()
