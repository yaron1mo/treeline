#!/usr/bin/env python3
"""Issue #201: the self-learning bot of #180 on the current data (economy #183/#184, #197
settings: early call 1/s, gap 45 s, test-level counts x1.3 — all read from the current
unity/Assets/Data and docs/balance/mistral/test-levels/waves.csv on the integration branch).

Harness chain: #148 -> #171 -> #174 -> #178 -> #189 (early call + reinforcements, runs.csv gains
early_calls/early_bonus/reinforce_calls) -> #180 (strategy "evo", the `genome` column) ->
harness/make_harness_201.py (genome field `ec`: call the next wave early or wait out the gap).

Search: population 48, ~30 generations, fitness = mean last wave on 16 seeds, FRESH seeds every
generation (to avoid over-fitting), elite (top 4) kept, tournament selection, per-level crossover,
per-field mutation. Memory across generations: state.json + log.md; resume with --resume.

Subcommands:
  build    - build the harness into build/ (local artifact, not committed)
  search   - run the evolutionary search (checkpointed; stops at --max-minutes and resumes later)
  confirm  - confirm the top 5 distinct strategies on 32 NEW seeds + the #178 smart/prepare bots
  all      - build + search + confirm

    python3 docs/balance/mistral/learning-bot/learning_bot.py build
    python3 docs/balance/mistral/learning-bot/learning_bot.py search --max-minutes 140
    python3 docs/balance/mistral/learning-bot/learning_bot.py confirm

Raw harness output lands in runs/*.csv; the build/ directory is a local artifact, not committed.
No game data is changed (unity/Assets/Data, rules/ untouched).
"""

import argparse
import csv
import json
import os
import random
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
TL = os.path.join(HERE, "..", "test-levels")            # the #178 harness chain + levels
TB = os.path.join(HERE, "..", "tree-builds")           # the #171/#174 harness and data
BUILD = os.path.join(HERE, "build")
RUNS = os.path.join(HERE, "runs")
LOG = os.path.join(HERE, "log.md")
STATE = os.path.join(HERE, "state.json")
SIM = os.path.join(ROOT, "unity", "Assets", "Scripts", "Sim")
WAVES = os.path.abspath(os.path.join(TL, "waves.csv"))
NODES = os.path.abspath(os.path.join(TB, "meta_nodes.csv"))
RULES_BASE = os.path.abspath(os.path.join(TB, "rules-base.csv"))

POP = 48
SEEDS = 16          # seeds per genome per generation (fresh each generation)
GENS = 30
ELITE = 4
LEVELS = 8
WAVES_PER_LEVEL = 5

BASE_PLAN = ["i2", "a1", "a2", "a7", "a3", "a5", "a6", "d6", "d7", "i6", "a8", "d8", "i4", "i7", "i8",
             "d1", "d2", "d3", "d4", "d5"]
BASE_SQUAD = ["rifle_squad", "grenadier", "mortar", "recon_drone"]

# All defence unit ids (candidates for the squad pool); the howitzer is a support call, never a slot.
SQUAD_CANDIDATES = ["rifle_squad", "grenadier", "mortar", "recon_drone", "marksman", "machine_gun",
                    "sniper", "igla", "stugna", "anti_tank", "air_defence", "bomber_operator",
                    "fpv_operator", "fpv_fibre_operator", "ew_station", "ugv_mg", "ugv_grenade"]
# Upgrade-step targets (candidates for the paths field).
PATH_CANDIDATES = ["marksman", "machine_gun", "sniper", "igla", "stugna", "fpv_operator", "fpv_fibre_operator"]
FORT_TYPES = ["wire", "hedgehog", "trench"]


# ---------------------------------------------------------------- data helpers

def load_names():
    units = {}
    for r in csv.DictReader(open(os.path.join(ROOT, "unity", "Assets", "Data", "units.csv"), encoding="utf-8")):
        units[r["id"]] = r["name"] or r["id"]
    nodes = {}
    for r in csv.DictReader(open(NODES, encoding="utf-8")):
        nodes[r["node"]] = r["name"] or r["node"]
    return units, nodes


def load_nodes():
    seen, out = set(), []
    for r in csv.DictReader(open(NODES, encoding="utf-8")):
        if r["node"] not in seen:
            seen.add(r["node"])
            out.append(r["node"])
    return out


def level_profiles():
    """Per-level attacker profile from waves.csv (same classes as the harness ThreatProfile)."""
    units = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "unity", "Assets", "Data", "units.csv"), encoding="utf-8"))}
    prof = []
    for lvl in range(1, LEVELS + 1):
        p = dict(inf=0, spec=0, veh=0, arm=0, air=0, drones=0, heli=0, dir={})
        first = (lvl - 1) * WAVES_PER_LEVEL + 1
        for r in csv.DictReader(open(WAVES, encoding="utf-8")):
            w = int(r["wave"])
            if not (first <= w < first + WAVES_PER_LEVEL):
                continue
            u = units.get(r["unit"])
            if u is None:
                continue
            c = int(r["count"])
            d = (r.get("direction") or "centre").strip()
            p["dir"][d] = p["dir"].get(d, 0) + c
            if u["type"] == "aviation":
                p["air"] += c
                if u["subtype"] == "drone":
                    p["drones"] += c
                else:
                    p["heli"] += c
            elif u["type"] == "vehicle":
                p["veh"] += c
                if u["armour"] in ("medium", "high") or u["subtype"] == "armoured":
                    p["arm"] += c
            else:
                p["inf"] += c
                if u["id"] in ("special_forces", "commander", "armoured_recruit"):
                    p["spec"] += c
        prof.append(p)
    return prof


# ---------------------------------------------------------------- genome model
# A genome is a list of 8 level genes; a gene is a dict:
#   sq: [unit ids], plan: [node ids], fort: [(type, count, zone)], paths: [unit ids], uf: bool, res: int

def ser_gene(g):
    if g is None:
        return ""
    parts = []
    if g["sq"]:
        parts.append("sq=" + "|".join(g["sq"]))
    if g["plan"]:
        parts.append("plan=" + ">".join(g["plan"]))
    if g["fort"]:
        parts.append("fort=" + "+".join("%s:%d@%s" % (t, c, z) for t, c, z in g["fort"]))
    if g["paths"]:
        parts.append("paths=" + "|".join(g["paths"]))
    parts.append("uf=%d" % (1 if g["uf"] else 0))
    parts.append("res=%d" % g["res"])
    parts.append("ec=%d" % (1 if g["ec"] else 0))
    return ",".join(parts)


def ser_genome(genome):
    return ";".join(ser_gene(g) for g in genome)


def parse_genome(s):
    genome = []
    for seg in s.split(";"):
        g = {"sq": [], "plan": [], "fort": [], "paths": [], "uf": False, "res": 0, "ec": True}
        if seg.strip():
            for f in seg.split(","):
                kv = f.strip().split("=", 1)
                if len(kv) < 2:
                    continue
                k, v = kv[0].strip(), kv[1].strip()
                if k == "sq":
                    g["sq"] = [p.strip() for p in v.split("|") if p.strip()]
                elif k == "plan":
                    g["plan"] = [p.strip() for p in v.split(">") if p.strip()]
                elif k == "paths":
                    g["paths"] = [p.strip() for p in v.split("|") if p.strip()]
                elif k == "fort":
                    for e in v.split("+"):
                        parts = e.strip().split("@")
                        if len(parts) == 2 and ":" in parts[0]:
                            t, c = parts[0].split(":", 1)
                            g["fort"].append((t.strip(), int(c), parts[1].strip().upper()))
                elif k == "uf":
                    g["uf"] = v == "1"
                elif k == "res":
                    g["res"] = int(float(v))
                elif k == "ec":
                    g["ec"] = v == "1"
        genome.append(g)
    return genome


def random_gene(rng, prof=None):
    g = {"sq": [], "plan": [], "fort": [], "paths": [], "uf": rng.random() < 0.3, "res": rng.choice([0, 0, 50, 100, 200]), "ec": rng.random() < 0.7}
    sq = list(BASE_SQUAD)
    rng.shuffle(sq)
    extra = rng.sample([u for u in SQUAD_CANDIDATES if u not in sq], rng.randint(0, 3))
    g["sq"] = sq + extra
    nodes = load_nodes()
    g["plan"] = rng.sample(nodes, rng.randint(4, min(12, len(nodes))))
    n_fort = rng.randint(0, 6)
    for _ in range(n_fort):
        g["fort"].append((rng.choice(FORT_TYPES), rng.randint(1, 3), rng.choice("FK")))
    g["paths"] = rng.sample(PATH_CANDIDATES, rng.randint(1, len(PATH_CANDIDATES)))
    return g


def seed_gene(rng, lvl, prof):
    """A hand-seeded gene roughly like the #178 prepare bot: base pool + the level's counters."""
    p = prof[lvl - 1]
    sq = list(BASE_SQUAD)
    if p["arm"] > 0:
        sq.append("stugna")
    if p["air"] >= 2 or p["heli"] > 0:
        sq.append("igla")
    if p["spec"] >= 1:
        sq.append("sniper")
    if p["inf"] >= 8:
        sq.append("machine_gun")
    if p["drones"] >= 2:
        sq.append("ew_station")
    g = {"sq": sq, "plan": list(BASE_PLAN),
         "fort": [("wire", 2, "F"), ("trench", 2, "F"), ("hedgehog", 1, "F"), ("wire", 1, "K")],
         "paths": ["machine_gun", "sniper", "igla", "stugna", "marksman"], "uf": False, "res": 0, "ec": True}
    return g


def init_population(rng):
    prof = level_profiles()
    pop = []
    pop.append([seed_gene(rng, l, prof) for l in range(1, LEVELS + 1)])          # g0: the #178-style hand bot
    for k in range(3):                                                            # g1..g3: hand-bot variants
        genome = []
        for l in range(1, LEVELS + 1):
            g = seed_gene(rng, l, prof)
            if k == 1:
                g["uf"] = True
                g["res"] = 100
            if k == 2:
                g["plan"] = list(reversed(BASE_PLAN))
                g["fort"] = [("trench", 3, "F"), ("hedgehog", 2, "K")]
            genome.append(g)
        pop.append(genome)
    while len(pop) < POP:
        pop.append([random_gene(rng) for _ in range(LEVELS)])
    return pop


def crossover(rng, a, b):
    child = []
    for la, lb in zip(a, b):
        g = {k: (list(v) if isinstance(v, list) else v) for k, v in la.items()}
        if rng.random() < 0.5:
            g = {k: (list(v) if isinstance(v, list) else v) for k, v in lb.items()}
        # per-field mix
        for k in ("sq", "plan", "fort", "paths", "uf", "res", "ec"):
            if rng.random() < 0.5:
                v = lb[k] if g is not lb else la[k]
                g[k] = list(v) if isinstance(v, list) else v
        child.append(g)
    return child


def mutate(rng, genome, nodes):
    for g in genome:
        if rng.random() < 0.35 and g["sq"]:                      # squad pool edit
            op = rng.random()
            if op < 0.4 and len(g["sq"]) > 1:
                g["sq"].pop(rng.randrange(len(g["sq"])))
            elif op < 0.8:
                cand = [u for u in SQUAD_CANDIDATES if u not in g["sq"]]
                if cand:
                    g["sq"].insert(rng.randrange(len(g["sq"]) + 1), rng.choice(cand))
            else:
                i = rng.randrange(len(g["sq"]))
                g["sq"][i] = rng.choice(SQUAD_CANDIDATES)
        if rng.random() < 0.35 and g["plan"]:                    # node order edit
            op = rng.random()
            p = g["plan"]
            if op < 0.3 and len(p) > 2:
                i, j = rng.randrange(len(p)), rng.randrange(len(p))
                p[i], p[j] = p[j], p[i]
            elif op < 0.6:
                cand = [n for n in nodes if n not in p]
                if cand:
                    p.insert(rng.randrange(len(p) + 1), rng.choice(cand))
            elif op < 0.8 and len(p) > 1:
                p.pop(rng.randrange(len(p)))
            else:
                rng.shuffle(p)
        if rng.random() < 0.35:                                  # structure plan edit
            op = rng.random()
            if op < 0.4 and g["fort"]:
                i = rng.randrange(len(g["fort"]))
                t, c, z = g["fort"][i]
                c = max(0, c + rng.choice([-1, 1]))
                if c == 0:
                    g["fort"].pop(i)
                else:
                    g["fort"][i] = (t, c, z)
            elif op < 0.7:
                g["fort"].append((rng.choice(FORT_TYPES), rng.randint(1, 3), rng.choice("FK")))
            elif g["fort"]:
                i = rng.randrange(len(g["fort"]))
                t, c, z = g["fort"][i]
                g["fort"][i] = (t, c, "F" if z == "K" else "K")
            if sum(c for _, c, _ in g["fort"]) > 8:
                g["fort"] = g["fort"][:3]
        if rng.random() < 0.25 and g["paths"]:                   # upgrade priorities edit
            op = rng.random()
            p = g["paths"]
            if op < 0.5 and len(p) > 1:
                rng.shuffle(p)
            elif op < 0.75:
                cand = [u for u in PATH_CANDIDATES if u not in p]
                if cand:
                    p.append(rng.choice(cand))
            elif len(p) > 1:
                p.pop(rng.randrange(len(p)))
        if rng.random() < 0.1:
            g["uf"] = not g["uf"]
        if rng.random() < 0.1:
            g["res"] = rng.choice([0, 50, 100, 200, 300])
        if rng.random() < 0.1:
            g["ec"] = not g["ec"]
    return genome


def tournament(rng, fits, k=3):
    best = None
    for _ in range(k):
        i = rng.randrange(len(fits))
        if best is None or fits[i] > fits[best]:
            best = i
    return best


# ---------------------------------------------------------------- harness run

def build_harness():
    os.makedirs(BUILD, exist_ok=True)
    em148 = os.path.join(BUILD, "EndlessModel-148.cs")
    if not os.path.exists(em148):
        r = subprocess.run(["git", "show", "origin/mistral/issue-148:tools/balance/EndlessModel.cs"],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode != 0:
            sys.exit("cannot read the #148 harness from origin/mistral/issue-148:\n" + r.stderr)
        open(em148, "w", encoding="utf-8").write(r.stdout)
    chain = [(os.path.join(TB, "harness", "make_harness_171.py"), "EndlessModel-171.cs"),
             (os.path.join(TB, "harness", "make_harness_174.py"), "EndlessModel-174.cs"),
             (os.path.join(TL, "harness", "make_harness_178.py"), "EndlessModel-178.cs"),
             (os.path.join(TL, "harness", "make_harness_189.py"), "EndlessModel-189.cs"),
             (os.path.join(HERE, "harness", "make_harness_180.py"), "EndlessModel-180.cs"),
             (os.path.join(HERE, "harness", "make_harness_201.py"), "EndlessModel.cs")]
    prev = em148
    for script, out in chain:
        subprocess.run([sys.executable, script, prev, os.path.join(BUILD, out)], check=True, cwd=HERE)
        prev = os.path.join(BUILD, out)
    subprocess.run([sys.executable, os.path.join(TB, "harness", "patch_battle.py"),
                    os.path.join(SIM, "Battle.cs"), os.path.join(BUILD, "Battle.cs")], check=True, cwd=HERE)

    dotnet = shutil.which("dotnet") or r"C:\Program Files\dotnet\dotnet"
    ver = subprocess.run([dotnet, "--version"], capture_output=True, text=True).stdout.strip()
    major, minor = ver.split(".")[:2]
    tfm = f"net{major}.{minor}"
    dll = os.path.join(BUILD, "bin", "Release", tfm, "learning-bot.dll")
    srcs = [os.path.join(BUILD, "EndlessModel.cs"), os.path.join(BUILD, "Battle.cs")]
    if os.path.exists(dll) and all(os.path.getmtime(d) <= os.path.getmtime(s) for s in srcs for d in [dll]):
        return dotnet, dll   # already built
    csproj = os.path.join(BUILD, "learning-bot.csproj")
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
    <AssemblyName>learning-bot</AssemblyName>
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
    return dotnet, dll


def run_batch(runner, tag, rows):
    """rows: (run_id, phase, strategy, seed, squad, node_order, fort, genome). Writes runs/<tag>.*.csv."""
    os.makedirs(RUNS, exist_ok=True)
    runs_path = os.path.join(BUILD, f"runs-{tag}.csv")
    with open(runs_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["run_id", "phase", "strategy", "seed", "squad", "node_order", "fort", "loadout", "genome"])
        w.writerows(rows)
    rules = os.path.join(BUILD, f"rules-{tag}.csv")
    shutil.copy(RULES_BASE, rules)   # x1 star pace (the real game economy)
    out_prefix = os.path.join(RUNS, tag)
    cmd = list(runner) + [ROOT, runs_path, out_prefix,
                    os.path.relpath(WAVES, ROOT), os.path.relpath(NODES, ROOT),
                    os.path.relpath(rules, ROOT), "0"]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"harness failed ({tag}):\n{r.stdout}\n{r.stderr}")
    print(f"  {tag}: {len(rows)} runs in {time.time()-t0:.0f}s ({r.stdout.strip()})", flush=True)
    return list(csv.DictReader(open(out_prefix + ".runs.csv", encoding="utf-8")))


# ---------------------------------------------------------------- plain-words log

FORT_NAMES = {"wire": "barbed wire", "hedgehog": "hedgehog", "trench": "trench"}


def gene_words(g, lvl, unit_names, node_names, prof):
    p = prof[lvl - 1]
    front = max(p["dir"], key=lambda d: p["dir"][d]) if p["dir"] else "centre"
    sq = ", ".join(unit_names.get(u, u) for u in g["sq"]) or "nothing"
    plan = " > ".join("%s (%s)" % (n, node_names.get(n, "?")) for n in g["plan"]) or "nothing"
    fort = []
    for t, c, z in g["fort"]:
        fort.append("%d %s on the %s" % (c, FORT_NAMES.get(t, t), "front (%s)" % front if z == "F" else "flank"))
    fort_s = "; ".join(fort) if fort else "no structures"
    paths = ", ".join(unit_names.get(u, u) for u in g["paths"]) or "none"
    s = ("L%d: slots %s; buys %s; %s; upgrades %s first; keeps %d money back; %s; %s"
         % (lvl, sq, plan, fort_s, paths, g["res"], "upgrades before refills" if g["uf"] else "refills before upgrades",
            "calls waves early" if g["ec"] else "waits out the gap"))
    return s


def genome_diff(a, b, unit_names, node_names, prof):
    """What changed between two genomes (a = previous, b = new), in plain words, per level."""
    out = []
    for i in range(LEVELS):
        ga, gb = a[i], b[i]
        lvl = i + 1
        changes = []
        sa, sb = set(ga["sq"]), set(gb["sq"])
        dropped = [unit_names.get(u, u) for u in ga["sq"] if u not in sb]
        added = [unit_names.get(u, u) for u in gb["sq"] if u not in sa]
        if dropped:
            changes.append("dropped %s" % ", ".join(dropped))
        if added:
            changes.append("took %s" % ", ".join(added))
        pa, pb = ga["plan"], gb["plan"]
        if pa != pb:
            common = [n for n in pb if n in pa]
            new = [n for n in pb if n not in pa]
            gone = [n for n in pa if n not in pb]
            d = []
            if new:
                d.append("added %s" % ", ".join("%s (%s)" % (n, node_names.get(n, "?")) for n in new))
            if gone:
                d.append("removed %s" % ", ".join(gone))
            if not new and not gone and pa != pb:
                d.append("reordered (now %s)" % " > ".join(pb[:6]) + ("..." if len(pb) > 6 else ""))
            if d:
                changes.append("plan: " + "; ".join(d))
        if ga["fort"] != gb["fort"]:
            fb = "; ".join("%d %s@%s" % (c, t, z) for t, c, z in gb["fort"]) or "none"
            changes.append("structures now %s" % fb)
        if ga["paths"] != gb["paths"]:
            changes.append("upgrade order now %s" % ", ".join(unit_names.get(u, u) for u in gb["paths"]))
        if ga["uf"] != gb["uf"]:
            changes.append("now %s" % ("upgrades first" if gb["uf"] else "refills first"))
        if ga["res"] != gb["res"]:
            changes.append("reserve %d -> %d" % (ga["res"], gb["res"]))
        if ga["ec"] != gb["ec"]:
            changes.append("now %s" % ("calls waves early" if gb["ec"] else "waits out the gap"))
        if changes:
            out.append("  L%d: %s" % (lvl, "; ".join(changes)))
    return out


def log_generation(fh, gen, fits, pop, prev_best_ser, unit_names, node_names, prof, elapsed):
    order = sorted(range(len(pop)), key=lambda i: (-fits[i], i))
    bi = order[0]
    best = pop[bi]
    best_ser = ser_genome(best)
    mean = fits[bi]
    top5 = [fits[i] for i in order[:5]]
    fh.write("\n## Generation %d — mean last wave of the best: %.2f (top 5: %s), %.0fs\n\n"
             % (gen, mean, ", ".join("%.2f" % t for t in top5), elapsed))
    fh.write("Best strategy (genome g%02d):\n\n" % bi)
    for l in range(1, LEVELS + 1):
        fh.write("  " + gene_words(best[l - 1], l, unit_names, node_names, prof) + "\n")
    if prev_best_ser and prev_best_ser != best_ser:
        fh.write("\nWhat changed vs the previous best:\n\n")
        for line in genome_diff(parse_genome(prev_best_ser), best, unit_names, node_names, prof):
            fh.write(line + "\n")
    elif not prev_best_ser:
        fh.write("\n(first generation — the baseline the search started from)\n")
    else:
        fh.write("\n(best unchanged vs the previous generation)\n")
    fh.flush()
    return best_ser, mean


# ---------------------------------------------------------------- search

def cmd_search(args):
    runner = build_harness()
    print("harness built", flush=True)
    unit_names, node_names = load_names()
    nodes = load_nodes()
    prof = level_profiles()

    state = None
    if args.resume and os.path.exists(STATE):
        state = json.load(open(STATE, encoding="utf-8"))
        print("resuming from generation", state["gen"], flush=True)
    rng = random.Random(state["rng"] if state else 180180)
    if state:
        pop = [parse_genome(s) for s in state["pop"]]
        gen = state["gen"]
        prev_best = state["prev_best"]
        best_ever = state.get("best_ever")
        best_fit = state.get("best_fit", -1.0)
    else:
        pop = init_population(rng)
        gen = 0
        prev_best = None
        best_ever = None
        best_fit = -1.0

    t_start = time.time()
    os.makedirs(RUNS, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        if not state:
            fh.write("# Learning log — issue #180 self-learning bot\n\n")
            fh.write("Evolutionary search: population %d, %d seeds per genome per generation (fresh seeds "
                     "every generation), elite %d kept, target 40 waves on the 8 test levels of #178. "
                     "Fitness = mean last wave held.\n" % (POP, SEEDS, ELITE))
        while gen < GENS:
            if time.time() - t_start > args.max_minutes * 60:
                print(f"time budget reached at generation {gen}, stopping (resume with --resume)", flush=True)
                break
            seeds = [100000 + gen * 1000 + i for i in range(1, SEEDS + 1)]
            rows = []
            for gi, genome in enumerate(pop):
                for s in seeds:
                    rows.append([s, "g%02d" % gi, "evo", s, "", "", 0, "", ser_genome(genome)])  # noqa
            res = run_batch(runner, f"gen-{gen:03d}", rows)
            by_g = {}
            for r in res:
                by_g.setdefault(r["phase"], []).append(r)
            fits = []
            for gi in range(len(pop)):
                rs = by_g.get("g%02d" % gi, [])
                if not rs:
                    fits.append(-1.0)
                    continue
                lw = [int(r["last_wave"]) for r in rs]
                ld = [float(r["line_damage"]) for r in rs]
                fits.append(sum(lw) / len(lw) - 0.001 * sum(ld) / len(ld))   # tie-break: less line damage
            t0 = time.time()
            with open(LOG, "a", encoding="utf-8") as fh2:
                prev_best, _ = log_generation(fh2, gen, fits, pop, prev_best, unit_names, node_names, prof,
                                              time.time() - t_start)
            order = sorted(range(len(pop)), key=lambda i: (-fits[i], i))
            if fits[order[0]] > best_fit:
                best_fit = fits[order[0]]
                best_ever = ser_genome(pop[order[0]])
            print(f"gen {gen}: best {fits[order[0]]:.2f} mean last wave (g{order[0]:02d}), "
                  f"pop mean {sum(fits)/len(fits):.2f}", flush=True)
            # next generation: elites + offspring
            new_pop = [pop[i] for i in order[:ELITE]]
            while len(new_pop) < POP:
                a = pop[tournament(rng, fits)]
                b = pop[tournament(rng, fits)]
                child = mutate(rng, crossover(rng, a, b), nodes)
                new_pop.append(child)
            pop = new_pop
            gen += 1
            json.dump({"gen": gen, "pop": [ser_genome(g) for g in pop], "rng": rng.randint(0, 10**9),
                       "prev_best": prev_best, "best_ever": best_ever, "best_fit": best_fit},
                      open(STATE, "w", encoding="utf-8"))
    print(f"search done at generation {gen}, best ever {best_fit:.2f}", flush=True)
    print("best genome:\n" + best_ever, flush=True)


# ---------------------------------------------------------------- confirmation

def cmd_confirm(args):
    runner = build_harness()
    state = json.load(open(STATE, encoding="utf-8"))
    # rank the final population by the last generation's fitness is not stored per genome;
    # re-evaluate the whole final population on fresh seeds once, take the top 5 DISTINCT genomes.
    pop = [parse_genome(s) for s in state["pop"]]
    seeds = [900000 + i for i in range(1, 33)]     # 32 new seeds, never used in the search
    rows = []
    for gi, genome in enumerate(pop):
        for s in seeds:
            rows.append([s, "g%02d" % gi, "evo", s, "", "", 0, "", ser_genome(genome)])  # noqa
    res = run_batch(runner, "final-pop", rows)
    by_g = {}
    for r in res:
        by_g.setdefault(r["phase"], []).append(r)
    fits = {}
    for gi in range(len(pop)):
        rs = by_g.get("g%02d" % gi, [])
        if rs:
            fits[gi] = sum(int(r["last_wave"]) for r in rs) / len(rs)
    ranked = sorted(fits.items(), key=lambda kv: -kv[1])
    top, seen = [], set()
    for gi, f in ranked:
        s = state["pop"][gi]
        if s in seen:
            continue
        seen.add(s)
        top.append((gi, f, s))
        if len(top) == 5:
            break
    # confirm the top 5 on 32 brand-new seeds (different from the ranking seeds)
    cseeds = [950000 + i for i in range(1, 33)]
    rows = []
    for k, (gi, f, s) in enumerate(top):
        for sd in cseeds:
            rows.append([sd, "top%d" % k, "evo", sd, "", "", 0, "", s])
    # the hand-written bots on the same seeds, for comparison (#201: prepare = strong, fixed = weak)
    for sd in cseeds:
        rows.append([sd, "prepare", "prepare", sd, "", ">".join(BASE_PLAN), 6, "", ""])
        rows.append([sd, "weak", "fixed", sd, "|".join(BASE_SQUAD), ">".join(BASE_PLAN), 6, "", ""])
    res = run_batch(runner, "confirm", rows)
    by_tag = {}
    for r in res:
        by_tag.setdefault(r["phase"], []).append(r)
    summary = {}
    for tag, rs in by_tag.items():
        lw = [int(r["last_wave"]) for r in rs]
        ld = [float(r["line_damage"]) for r in rs]
        summary[tag] = {"n": len(lw), "mean": sum(lw) / len(lw), "max": max(lw), "min": min(lw),
                        "line_damage": sum(ld) / len(ld)}
    json.dump({"top": [{"rank": k, "genome_idx": gi, "rank_fit": f, "genome": s} for k, (gi, f, s) in enumerate(top)],
               "summary": summary, "confirm_seeds": cseeds},
              open(os.path.join(HERE, "confirm.json"), "w", encoding="utf-8"), indent=1)
    for tag in sorted(summary):
        s = summary[tag]
        print("%-8s mean %.2f  max %d  min %d  line_dmg %.1f" % (tag, s["mean"], s["max"], s["min"], s["line_damage"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "search", "confirm", "all"])
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--max-minutes", type=float, default=140.0)
    args = ap.parse_args()
    if args.cmd == "build":
        build_harness()
        print("harness built")
    elif args.cmd == "search":
        cmd_search(args)
    elif args.cmd == "confirm":
        cmd_confirm(args)
    elif args.cmd == "all":
        build_harness()
        print("harness built")
        cmd_search(args)
        cmd_confirm(args)


if __name__ == "__main__":
    main()
