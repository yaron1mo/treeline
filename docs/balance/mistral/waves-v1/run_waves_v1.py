#!/usr/bin/env python3
"""Issue #171: build the waves-v1 harness and run all measurement sets.

    python3 docs/balance/mistral/waves-v1/run_waves_v1.py            # everything
    python3 docs/balance/mistral/waves-v1/run_waves_v1.py --sets x1_base x5_base   # only some

Steps:
1. Generate the proposed waves: make_waves_v1.py -> waves.csv (40 waves by waves.md).
2. Build the harness with dotnet: the Sim sources (Battle.cs replaced by the model-only
   patched copy from harness/patch_battle.py) + tools/balance/Routes.cs + WaveShop.cs +
   harness/EndlessModel.cs (made by harness/make_harness.py from the #148 harness).
3. Run the sets below, 32 seeds each, smart bot, on Forest belts, with the test tree
   (meta_nodes_test.csv: i1 dropped, the next-wave view is the row-1 Recon node i2):
     x1_base / x5_base   smart order with i2 first, fort=6 (structures on the coming lanes)
     x1_nofort / x5_nofort  same order, fort=0 (structures off)
     x1_nonext / x5_nonext  same order without i2 (next wave never known), fort=6
     x1_tier / x5_tier   with_<node> / without_<node> pairs for every test-tree node
   x1 = star_test_mult 1, x5 = star_test_mult 5.
4. Raw harness output lands in runs/<set>.{runs,units,wave_times,wave_types,step_times}.csv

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
BUILD = os.path.join(HERE, "build")
RUNS = os.path.join(HERE, "runs")
SIM = os.path.join(ROOT, "unity", "Assets", "Scripts", "Sim")
TOOLS = os.path.join(ROOT, "tools", "balance")
WAVES = os.path.join(HERE, "waves.csv")
NODES_TEST = os.path.join(HERE, "meta_nodes_test.csv")
RULES_BASE = os.path.join(HERE, "rules-base.csv")

SEEDS = 32
FORT = 6

# The smart bot's node order in the test tree: the row-1 Recon node (i2) first, then the
# #148 smart-bot x5 tier list (measurable nodes by value per star), then the rest.
TIER148_X5 = "a1>d1>i4>a5>d6>i6>d8>d7>a2>a7>d5>d2>a3>a6>d3>d4>i8".split(">")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_nodes():
    rows = read_csv(NODES_TEST)
    nodes = []
    for r in rows:
        if r["node"] not in nodes:
            nodes.append(r["node"])
    return nodes, {r["node"]: r for r in rows}


def smart_order(nodes):
    order = ["i2"]
    for n in TIER148_X5:
        if n in nodes and n not in order:
            order.append(n)
    for n in nodes:
        if n not in order:
            order.append(n)
    return order


def requires_chain(nid, by_id):
    out = []

    def visit(x):
        if x in out:
            return
        req = by_id[x]["requires"].split() if by_id[x]["requires"] else []
        for r in req:
            visit(r)
        out.append(x)
    visit(nid)
    return out


def make_rows():
    nodes, by_id = test_nodes()
    smart = smart_order(nodes)
    sets = {}
    for pace in ("x1", "x5"):
        base = []
        rid = [1]

        def add(phase, seed, order, fort):
            base.append([rid[0], phase, "smart", seed, "", ">".join(order), fort])
            rid[0] += 1

        for seed in range(1, SEEDS + 1):
            add("base", seed, smart, FORT)
        sets[f"{pace}_base"] = base

        nofort = []
        rid[0] = 1
        for seed in range(1, SEEDS + 1):
            nofort.append([rid[0], "base", "smart", seed, "", ">".join(smart), 0])
            rid[0] += 1
        sets[f"{pace}_nofort"] = nofort

        nonext = [r[:] for r in base]
        for r in nonext:
            r[5] = ">".join(x for x in smart if x != "i2")
        sets[f"{pace}_nonext"] = nonext

        tier = []
        rid[0] = 1
        for nid in nodes:
            chain = [c for c in requires_chain(nid, by_id) if c != nid]
            with_order = chain + [nid] + [x for x in smart if x not in chain and x != nid]
            without_order = [x for x in smart if x != nid]
            for seed in range(1, SEEDS + 1):
                tier.append([rid[0], f"with_{nid}", "smart", seed, "", ">".join(with_order), FORT])
                rid[0] += 1
            for seed in range(1, SEEDS + 1):
                tier.append([rid[0], f"without_{nid}", "smart", seed, "", ">".join(without_order), FORT])
                rid[0] += 1
        sets[f"{pace}_tier"] = tier
    return sets


def build_harness():
    os.makedirs(BUILD, exist_ok=True)
    em148 = os.path.join(BUILD, "EndlessModel-148.cs")
    if not os.path.exists(em148):
        r = subprocess.run(["git", "show", "origin/mistral/issue-148:tools/balance/EndlessModel.cs"],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode != 0:
            sys.exit("cannot read the #148 harness from origin/mistral/issue-148:\n" + r.stderr)
        open(em148, "w", encoding="utf-8").write(r.stdout)
    subprocess.run([sys.executable, os.path.join(HERE, "harness", "make_harness.py"),
                    em148, os.path.join(BUILD, "EndlessModel.cs")], check=True, cwd=HERE)
    subprocess.run([sys.executable, os.path.join(HERE, "harness", "patch_battle.py"),
                    os.path.join(SIM, "Battle.cs"), os.path.join(BUILD, "Battle.cs")], check=True, cwd=HERE)

    dotnet = shutil.which("dotnet") or (os.path.exists(r"C:\Program Files\dotnet\dotnet") and r"C:\Program Files\dotnet\dotnet")
    if not dotnet:
        sys.exit("no dotnet SDK found")
    ver = subprocess.run([dotnet, "--version"], capture_output=True, text=True).stdout.strip()
    major, minor = ver.split(".")[:2]
    tfm = f"net{major}.{minor}"
    csproj = os.path.join(BUILD, "waves-v1.csproj")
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
    <AssemblyName>waves-v1</AssemblyName>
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
    return [dotnet, os.path.join(BUILD, "bin", "Release", tfm, "waves-v1.dll")]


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
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort"])
        w.writerows(rows)
    rules = variant_rules(tag.split("_")[0], star_mult)
    cmd = runner + [ROOT, runs_path, out_prefix,
                    os.path.relpath(WAVES, ROOT), os.path.relpath(NODES_TEST, ROOT),
                    os.path.relpath(rules, ROOT), "0"]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", nargs="*", default=None, help="subset of set names, e.g. x1_base x1_tier")
    args = ap.parse_args()

    subprocess.run([sys.executable, os.path.join(HERE, "make_waves_v1.py"), WAVES, "waves=40"], check=True, cwd=HERE)
    runner = build_harness()
    print("harness built", flush=True)

    sets = make_rows()
    todo = args.sets if args.sets else list(sets)
    for tag in todo:
        star_mult = 5 if tag.startswith("x5") else 1
        run_set(runner, tag, sets[tag], star_mult)
    print("done")


if __name__ == "__main__":
    main()
