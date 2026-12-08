#!/usr/bin/env python3
"""Issue #178: 8 test levels x 5 waves, the preparing bot, target 40 waves.

Runs the #174 harness (PR #176) extended by harness/make_harness_178.py over the new
test levels (waves.csv, made by make_levels.py):

  strategy "fixed"      - the weak bot: the squad pool from the start (base units only), greedy buys
  strategy "smart"      - #148/#176 bot: per-wave threat re-pick, greedy buys
  strategy "prepare"    - #178 bot: before each level sees the next level's make-up (needs the
                          next-wave node i2, else only the direction), re-picks its slot types,
                          buys the counters first (saving, #176 semantics), fort on the coming lanes
  strategy "prepfixed"  - prepare buys but the pool is never re-picked (value of the re-pick)
  prepare_blind_*       - prepare with next_wave_node=zzz (never owned: direction only) - the value
                          of KNOWING the next level

Subcommands:
  build     - build the harness into build/ (local artifact, not committed)
  run       - run all sets (32 seeds each, x1 and x5 star pace); --suffix _189 for the issue #189
              rerun with the new economy (raw files land next to the #178 ones in runs/)
  summarize - aggregate runs/*.csv into runs/summary/*.csv (analyze.py)

    python3 docs/balance/mistral/test-levels/test_levels.py build
    python3 docs/balance/mistral/test-levels/test_levels.py run --suffix _189
    python3 docs/balance/mistral/test-levels/test_levels.py summarize

Raw harness output lands in runs/<tag>.{runs,units,wave_times,wave_types,step_times}.csv.
The build/ directory is a local artifact and is not committed.
"""

import argparse
import csv
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TB = os.path.join(HERE, "..", "tree-builds")          # the #171/#174 harness and data
BUILD = os.path.join(HERE, "build")
RUNS = os.path.join(HERE, "runs")
SIM = os.path.join(ROOT, "unity", "Assets", "Scripts", "Sim")
TOOLS = os.path.join(ROOT, "tools", "balance")
WAVES = os.path.join(HERE, "waves.csv")
NODES = os.path.abspath(os.path.join(TB, "meta_nodes.csv"))
RULES_BASE = os.path.abspath(os.path.join(TB, "rules-base.csv"))

FORT = 6
SEEDS = 32

# Base plan for every strategy (the counter-first prefix of "prepare" is computed by the bot itself).
BASE_PLAN = ">".join(["i2", "a1", "a2", "a7", "a3", "a5", "a6", "d6", "d7", "i6", "a8", "d8", "i4", "i7", "i8",
                      "d1", "d2", "d3", "d4", "d5"])
BASE_SQUAD = "rifle_squad|grenadier|mortar|recon_drone"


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
    subprocess.run([sys.executable, os.path.join(TB, "harness", "make_harness_171.py"), em148, em171],
                   check=True, cwd=HERE)
    em174 = os.path.join(BUILD, "EndlessModel-174.cs")
    subprocess.run([sys.executable, os.path.join(TB, "harness", "make_harness_174.py"), em171, em174],
                   check=True, cwd=HERE)
    subprocess.run([sys.executable, os.path.join(HERE, "harness", "make_harness_178.py"), em174,
                    os.path.join(BUILD, "EndlessModel-178.cs")], check=True, cwd=HERE)
    # issue #189: the #178 model + the simple #184 active policy (early call, reinforcements)
    subprocess.run([sys.executable, os.path.join(HERE, "harness", "make_harness_189.py"),
                    os.path.join(BUILD, "EndlessModel-178.cs"), os.path.join(BUILD, "EndlessModel.cs")],
                   check=True, cwd=HERE)
    subprocess.run([sys.executable, os.path.join(TB, "harness", "patch_battle.py"),
                    os.path.join(SIM, "Battle.cs"), os.path.join(BUILD, "Battle.cs")], check=True, cwd=HERE)

    dotnet = shutil.which("dotnet") or (os.path.exists(r"C:\Program Files\dotnet\dotnet") and r"C:\Program Files\dotnet\dotnet")
    if not dotnet:
        sys.exit("no dotnet SDK found")
    ver = subprocess.run([dotnet, "--version"], capture_output=True, text=True).stdout.strip()
    major, minor = ver.split(".")[:2]
    tfm = f"net{major}.{minor}"
    csproj = os.path.join(BUILD, "test-levels.csproj")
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
    <AssemblyName>test-levels</AssemblyName>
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
    return [dotnet, os.path.join(BUILD, "bin", "Release", tfm, "test-levels.dll")]


def variant_rules(name, star_mult, next_wave_node=None, wave_income=None):
    path = os.path.join(BUILD, f"rules-{name}.csv")
    rows = list(csv.reader(open(RULES_BASE, newline="", encoding="utf-8")))
    for r in rows[1:]:
        if not r:
            continue
        if r[0].strip() == "star_test_mult":
            r[1] = str(star_mult)
        if next_wave_node and r[0].strip() == "next_wave_node":
            r[1] = next_wave_node
        if wave_income is not None and r[0].strip() == "economy_wave_income":
            r[1] = str(wave_income)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)
    return path


def run_set(runner, tag, rows, star_mult=1, next_wave_node=None, wave_income=None):
    os.makedirs(RUNS, exist_ok=True)
    runs_path = os.path.join(BUILD, f"runs-{tag}.csv")
    out_prefix = os.path.join(RUNS, tag)
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort", "loadout"])
        w.writerows(rows)
    rules = variant_rules(tag, star_mult, next_wave_node, wave_income)
    cmd = runner + [ROOT, runs_path, out_prefix,
                    os.path.relpath(WAVES, ROOT), os.path.relpath(NODES, ROOT),
                    os.path.relpath(rules, ROOT), "0"]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)


def sets(suffix=""):
    """(tag, strategy, squad, node_order, star_mult, next_wave_node, wave_income) per seed.

    suffix (issue #189: "_189") keeps the rerun's raw files next to the #178 ones in runs/.
    """
    out = []
    for pace, mult in (("x1", 1), ("x5", 5)):
        for name, strategy, squad in (("dumb", "fixed", BASE_SQUAD),
                                      ("smart", "smart", ""),
                                      ("prepare", "prepare", ""),
                                      ("prepfixed", "prepfixed", "")):
            for seed in range(1, SEEDS + 1):
                out.append((f"{name}_{pace}{suffix}", strategy, squad, BASE_PLAN, mult, None, None, seed))
        # blind prepare: the next-wave node is never owned -> only the direction is known
        for seed in range(1, SEEDS + 1):
            out.append((f"prepare_blind_{pace}{suffix}", "prepare", "", BASE_PLAN, mult, "zzz_none", None, seed))
    # money-lever probes (#178): 2x/4x wave income in the harness rules only (no data change) -
    # shows whether the L4/L5 block is money, not counters or slots
    for inc in (200, 400):
        for seed in range(1, SEEDS + 1):
            out.append((f"prepare_rich{inc}_x1{suffix}", "prepare", "", BASE_PLAN, 1, None, inc, seed))
    return out


def cmd_run(args):
    runner = build_harness()
    print("harness built", flush=True)
    by_tag = {}
    for tag, strategy, squad, plan, mult, nwn, inc, seed in sets(args.suffix):
        by_tag.setdefault((tag, mult, nwn, inc), []).append((strategy, squad, plan, seed))
    for (tag, mult, nwn, inc), items in by_tag.items():
        rows = [[i + 1, tag, st, sd, sq, no, FORT, ""] for i, (st, sq, no, sd) in enumerate(items)]
        run_set(runner, tag, rows, mult, nwn, inc)


def cmd_summarize(args):
    subprocess.run([sys.executable, os.path.join(HERE, "analyze.py")], check=True, cwd=HERE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "run", "summarize"])
    ap.add_argument("--suffix", default="", help="tag suffix for run (issue #189 rerun: --suffix _189)")
    args = ap.parse_args()
    if args.cmd == "build":
        build_harness()
        print("harness built")
    elif args.cmd == "run":
        cmd_run(args)
    elif args.cmd == "summarize":
        cmd_summarize(args)


if __name__ == "__main__":
    main()
