#!/usr/bin/env python3
"""Generate waves whose predicted defence cost follows a target cost per wave.

Task: mistral/wave-generator-2 (docs/agents/mistral.md, section 10; issue #17, findings 4
and 5 of the Claude review 2 on PR #9). The cost model comes from
tools/balance/model.json (field Forest belts; since mistral/model-refit, issue #40, this
file is refit automatically by the Model refit workflow after every data change).
The single-type curves of that model (run 45411511647, artifact balance-report)
are embedded below as constants, so this script needs no artifact to run.

Method: pure generator, no plan. For every wave count N and every seed the wave
list comes from a randomised local search over wave compositions that drives the
model prediction to the target cost of the wave. The search keeps the task rules
(caps, type order, mix rules, growth limit) plus one rule for the small waves:
waves 1-3 have at least MIN_EARLY_INFANTRY infantry, because a wave of fewer
infantry leaks through the line and is measured at the 25 minimum budget
(run 45916087929, wave 2: 2 regular measured 25; 4 infantry is the first held
count, recruit x4 = 200). The model prediction has a floor for small waves:
a wave cheaper than twice the price of one rifle squad (100, measured)
is counted as at least one rifle squad. The same seed always gives the same waves.

Usage: make_waves.py <units.csv> <out waves.csv> [waves=30] [seed=7] [targets=250,275,...]
       [unlock=1:recruit,6:regular,...] [exclude=fpv,one_way_drone] [min_types_from=4]
       [predict=model|threat] [count_target=auto|1:6,10:25,...]
The options can also be positional: make_waves.py <units.csv> <out> [30] [7] ["250,275,..."]
Reads tools/balance/target_costs.csv (wave,target_cost) next to the repo root, unless
`targets` is given: a comma-separated list of target costs for waves 1..n. With
`targets` the file is not read and the list sets the wave count when `waves` is not
given, so the endless mode can pass the target costs directly, without a file.
`unlock` overrides the first-appearance wave of attacker types (default: UNLOCK below;
the endless model of issue #83 passes Yaroslav's slow ramp, 2026-11-30); `exclude`
overrides EXCLUDE; `min_types_from` overrides the wave from which a wave needs at
least two attacker types (default 4; the endless ramp passes the wave its second
type unlocks, because waves 1-5 are recruits only there); `caps` overrides per-type
count caps as `unit:count,...` (default: cap() below; the endless ramp caps the enemy
drone types that the cost model does not price yet, so the generator cannot add them
for free).
Threat mode (#90, Yaroslav 2026-11-30): predict=threat replaces the cost model by the
group threat rule: a wave costs threat_scale x sum over its types of threat_value x n^k,
k = group_threat_exponent from battle_rules.csv (a crowd of one type is worth much less
than n single units, so the search adds more cheap "meat" step by step). threat_scale
(money per threat point, default 5) and k are levers for Mistral to measure. Every
attacker row with a threat_value can be used in this mode (also armoured_recruit, from
wave 5, and the commander, from wave 10); the model mode keeps the types of model.json only.

Commander (#103, Yaroslav 2026-12-01): threat mode only (model.json has no commander yet).
It joins from wave 10, never alone (a wave with a commander has at least one other type),
at most commander_cap per wave (default 1).

Horde waves (#136, PR #137, Yaroslav 2026-12-02): count_target adds a smooth count curve on top
of the same target cost. "auto" is the proposal curve through (1,6), (10,25), (20,60), (40,150)
attackers; "1:6,10:25,..." gives the points directly. Between the points the curve is
log-log interpolated; past the last point it keeps the last slope. The extra count is filled
with the cheapest units (recruits first, then regulars), and a wave may not predict more than
110% of its target cost, so the total difficulty rises by at most 10%. Troop caps are raised
to the count target in this mode (waves.csv rows only; no unit value changes).
"""
import csv
import json
import math
import os
import random
import sys

units_path, out = sys.argv[1], sys.argv[2]
kv, pos = {}, []
for a in sys.argv[3:]:
    if "=" in a:
        k, v = a.split("=", 1)
        kv[k] = v
    else:
        pos.append(a)
N = int(kv["waves"]) if "waves" in kv else (int(pos[0]) if pos else 30)
SEED = int(kv["seed"]) if "seed" in kv else (int(pos[1]) if len(pos) > 1 else 7)
targets_arg = kv["targets"] if "targets" in kv else (pos[2] if len(pos) > 2 else "")
PREDICT = kv.get("predict", "model")
if PREDICT not in ("model", "threat"):
    sys.exit("predict must be model or threat")
THREAT_SCALE = float(kv.get("threat_scale", 5))
# #103 (Yaroslav 2026-12-01): the commander joins the mixed waves from wave 10, at most this many per wave.
COMMANDER_CAP = int(kv.get("commander_cap", 1))
# #136 (PR #137, Yaroslav 2026-12-02): horde waves, a smooth attacker-count curve on top of the same cost target.
COUNT_TARGET_ARG = kv.get("count_target", "")
COUNT_POINTS = [(1, 6.0), (10, 25.0), (20, 60.0), (40, 150.0)]
if COUNT_TARGET_ARG and COUNT_TARGET_ARG != "auto":
    COUNT_POINTS = sorted((int(w), float(c)) for w, c in
                          (pair.split(":", 1) for pair in COUNT_TARGET_ARG.split(",")))
COUNT_CAP = 0          # per-wave troop cap when count_target is on; set in the wave loop
rng = random.Random(SEED)
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(units_path)))))
targets = {}
if targets_arg:
    tl = [float(x) for x in targets_arg.split(",") if x.strip()]
    if len(tl) != N and "waves" not in kv and not pos:
        N = len(tl)
    if len(tl) != N:
        sys.exit(f"targets gives {len(tl)} values, but waves={N}")
    targets = {i + 1: v for i, v in enumerate(tl)}
else:
    tc_path = os.path.join(root, "tools", "balance", "target_costs.csv")
    if not os.path.exists(tc_path):
        sys.exit("no targets: pass targets=250,275,... or create tools/balance/target_costs.csv")
    with open(tc_path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            targets[int(r["wave"])] = float(r["target_cost"])
model_all = json.load(open(os.path.join(root, "tools", "balance", "model.json"),
                           encoding="utf-8"))
model = model_all["fields"]["Forest belts"]
FLOOR = float(model_all.get("small_wave_floor", 0) or 0)   # one rifle squad, measured
# Waves 1-3 need at least this many infantry (troops): fewer infantry leak at the
# 25 minimum budget (measured, run 45916087929 wave 2: 2 regular = 25).
MIN_EARLY_INFANTRY = 4

EXCLUDE = {"fpv", "one_way_drone", "recon_uav"}
UNLOCK = [(1, "recruit"), (2, "regular"), (3, "motorbike"), (4, "buggy"), (5, "van"),
          (5, "armoured_recruit"), (6, "special_forces"), (7, "old_tank"), (8, "ifv"), (9, "mrap"),
          (10, "commander"), (12, "modern_tank"), (14, "helicopter")]
MIN_TYPES_FROM = 4
if "exclude" in kv:
    EXCLUDE = {x.strip() for x in kv["exclude"].split(",") if x.strip()}
if "unlock" in kv and kv["unlock"].strip():
    UNLOCK = []
    for pair in kv["unlock"].split(","):
        w, u = pair.split(":", 1)
        UNLOCK.append((int(w), u.strip()))
if "min_types_from" in kv:
    MIN_TYPES_FROM = int(kv["min_types_from"])
UNLOCK = [(k, u) for (k, u) in UNLOCK if u not in EXCLUDE]
# Feature order of the model (model.json "types"), not the unlock order: the model
# bins and trees index the features by this list.
TYPES = list(model_all["types"])
CLASS_OF = {u: (2 if u == "helicopter" else 1 if u in ("mrap", "ifv", "old_tank", "modern_tank") else 0)
            for u in TYPES}

# Forest belts single-type curves, run 45411511647 (mistral/attacker-cost, PR #7).
CURVES = {
 "recruit": [(4,200),(6,300),(8,300),(10,300),(12,500),(16,500),(20,600),(30,600)],
 "regular": [(4,300),(6,400),(8,600),(10,900),(12,900),(16,1300),(20,1400),(30,1800)],
 "special_forces": [(4,700),(6,800),(8,1200),(10,1500),(12,1500),(16,2400),(20,3000),(30,3500)],
 "motorbike": [(1,25),(2,25),(3,25),(4,100),(6,100),(8,300),(10,300),(12,300)],
 "buggy": [(1,25),(2,25),(3,25),(4,100),(6,200),(8,200),(10,200),(12,200)],
 "van": [(1,500),(2,500),(3,500),(4,800),(6,1000),(8,1000),(10,1200),(12,1200)],
 "mrap": [(1,1025),(2,1025),(3,1225),(4,1475),(6,1925),(8,1925)],
 "ifv": [(1,1925),(2,2125),(3,2575),(4,4275),(6,5725),(8,6725)],
 "old_tank": [(1,1925),(2,1675),(3,1925),(4,1925),(6,2825),(8,2825)],
 "modern_tank": [(1,1675),(2,1925),(3,2375),(4,2375),(6,2825),(8,3375)],
 "helicopter": [(1,6375),(2,13775),(3,17875)],
}

units = {r["id"]: r for r in csv.DictReader(open(units_path, newline="", encoding="utf-8"))}
rules_path = os.path.join(os.path.dirname(os.path.abspath(units_path)), "battle_rules.csv")
GROUP_K = 1.0
if os.path.exists(rules_path):
    for r in csv.DictReader(open(rules_path, newline="", encoding="utf-8")):
        if r["key"] == "group_threat_exponent" and r["value"].strip():
            GROUP_K = float(r["value"])
if PREDICT == "threat":
    # Every unlockable type with a threat value; the rules below (mix, 70% share) use its threat as its part.
    UNLOCK = [(k, u) for (k, u) in UNLOCK if u in units and (units[u].get("threat_value") or "").strip()]
    TYPES = [u for _, u in UNLOCK]
    CLASS_OF = {u: (2 if units[u]["type"] == "aviation" else 1 if units[u]["type"] == "vehicle" else 0) for u in TYPES}
else:
    UNLOCK = [(k, u) for (k, u) in UNLOCK if u in TYPES]


def group_threat(u, n):
    """Threat of n units of one type: threat_value x n^k (#90), in money (x threat_scale)."""
    return THREAT_SCALE * float(units[u]["threat_value"]) * n ** GROUP_K if n > 0 else 0.0


def part(u, n):
    """What one type adds to the wave: its single-type curve (model mode) or its group threat (threat mode)."""
    return group_threat(u, n) if PREDICT == "threat" else interp(CURVES[u], n)


CAPS_OVERRIDE = {}
if "caps" in kv and kv["caps"].strip():
    for pair in kv["caps"].split(","):
        u, c = pair.split(":", 1)
        CAPS_OVERRIDE[u.strip()] = int(c)


def count_target(w):
    """Attacker count of wave w on the count curve (#136); 0 when count_target is off."""
    if not COUNT_TARGET_ARG:
        return 0.0
    pts = COUNT_POINTS
    if w <= pts[0][0]:
        return pts[0][1]
    for (w0, c0), (w1, c1) in zip(pts, pts[1:]):
        if w0 <= w <= w1:
            t = (math.log(w) - math.log(w0)) / (math.log(w1) - math.log(w0))
            return math.exp(math.log(c0) + t * (math.log(c1) - math.log(c0)))
    (w0, c0), (w1, c1) = pts[-2], pts[-1]
    t = (math.log(w) - math.log(w0)) / (math.log(w1) - math.log(w0))
    return math.exp(math.log(c0) + t * (math.log(c1) - math.log(c0)))


def cap(u):
    if u in CAPS_OVERRIDE:
        return CAPS_OVERRIDE[u]
    if u == "helicopter":
        return 2                     # task rule: at most 2 helicopters in any wave
    if u == "commander":
        return COMMANDER_CAP         # #103: one per wave at first
    t = units[u]["type"]
    if t == "troops":
        if u in ("recruit", "regular"):
            return max(30, COUNT_CAP)    # #136: the cheap fill of the horde count
        return 30
    return 8 if units[u]["armour"] in ("medium", "high") else 10


def interval(u):
    t = units[u]["type"]
    if t == "troops":
        return 1.0
    if t == "aviation":
        return 8.0
    return 6.0 if units[u]["armour"] in ("medium", "high") else 2.5


def interp(points, n):
    pts = sorted(points)
    if n <= pts[0][0]:
        return pts[0][1] * n / pts[0][0] if pts[0][0] else pts[0][1]
    for (x0, c0), (x1, c1) in zip(pts, pts[1:]):
        if x0 <= n <= x1:
            return c0 + (c1 - c0) * (n - x0) / (x1 - x0)
    (x0, c0), (x1, c1) = pts[-2], pts[-1]
    return c1 + (c1 - c0) / (x1 - x0) * (n - x1)


def features(comp):
    cnt = [float(comp.get(u, 0)) for u in TYPES]
    pres = [1.0 if c > 0 else 0.0 for c in cnt]
    contrib = [(interp(CURVES[u], comp.get(u, 0)) if comp.get(u, 0) else 0.0) for u in TYPES]
    x = cnt + pres + contrib
    for cl in range(3):
        x.append(math.sqrt(sum(v * v for v, u in zip(contrib, TYPES) if CLASS_OF[u] == cl)))
    x.append(math.log1p(sum(comp.values())))
    for i in range(len(TYPES)):
        for j in range(i + 1, len(TYPES)):
            x.append(pres[i] * pres[j])
    for i in range(len(TYPES)):
        for j in range(i + 1, len(TYPES)):
            x.append(float(min(cnt[i], cnt[j])))
    return x


def predict(comp):
    if PREDICT == "threat":
        p = sum(group_threat(u, n) for u, n in comp.items())
        if FLOOR and p < 2 * FLOOR:
            p = max(p, FLOOR)
        return max(p, 1.0)
    x = features(comp)
    b = []
    for j, bins in enumerate(model["bins"]):
        if bins is None:
            b.append(0)
            continue
        v = 0
        for t in bins:
            if x[j] > t:
                v += 1
            else:
                break
        b.append(v)
    p = model["F0"]
    for t in model["trees"]:
        while len(t) == 4:
            t = t[2] if b[t[0]] <= t[1] else t[3]
        p += 0.2 * t[0]
    p = max(p * p, 1.0)
    # Small-wave floor: a wave of a few infantry units costs at least the price of
    # one rifle squad (FLOOR), and the floor never applies above 2x FLOOR.
    if FLOOR and p < 2 * FLOOR:
        p = max(p, FLOOR)
    return p


def violations(comp, w, prev_pred, has_new, target=0.0):
    """Count the broken rules of the task spec for wave w (0 when all rules hold)."""
    v = 0
    if sum(comp.values()) == 0:
        return 1
    if any(comp.get(u, 0) > cap(u) for u in TYPES):
        v += 1
    pred = predict(comp)
    if COUNT_TARGET_ARG:
        if sum(comp.values()) < count_target(w):
            v += 1                   # #136: a horde wave holds at least the count target
        if target and pred > 1.10 * target:
            v += 1                   # #136: at most +10% difficulty over the cost target
    if w <= 3 and sum(comp.get(u, 0) for u in TYPES if units[u]["type"] == "troops") < MIN_EARLY_INFANTRY:
        v += 1
    if w >= MIN_TYPES_FROM and len([c for c in comp.values() if c > 0]) < 2:
        v += 1
    if comp.get("commander", 0) and len([u for u, c in comp.items() if c > 0 and u != "commander"]) < 1:
        v += 1                       # #103: a commander leads others, never comes alone
    pred = predict(comp)
    if w >= 8:
        contrib = {u: (part(u, comp[u]) if comp.get(u) else 0.0) for u in TYPES}
        v += sum(1 for c in contrib.values() if c > 0.7 * pred)
    if prev_pred and not has_new and pred > 1.35 * prev_pred:
        v += 1
    return v


def climb(start, target, w, prev_pred, introduced, unlock_order):
    """Randomised local search. The model prediction moves in jumps, not in
    smooth steps, so a beam of one-unit moves gets stuck. Instead: perturb the
    best state found so far (1-3 types, plus or minus 1-3 units) and keep every
    state that breaks no rule. New types appear in unlock order only."""
    unlocked = [u for k, u in UNLOCK if k <= w]
    nxt = next((u for u in unlock_order if u not in introduced), None)
    movable = [u for u in unlocked if u in introduced] + ([nxt] if nxt in unlocked else [])
    if "commander" in unlocked and "commander" not in movable:
        movable.append("commander")  # #103: a leader, not a step in the type order; may join any wave from wave 10

    def cost(comp):
        pred = predict(comp)
        has_new = any(u not in introduced for u in comp)
        c = abs(pred - target) + 1e7 * violations(comp, w, prev_pred, has_new, target)
        if COUNT_TARGET_ARG:
            # #136: land the count near the curve, not far above it (cheap units are almost
            # threat-free, so without this pull the search piles them on past the target)
            c += 10.0 * abs(sum(comp.values()) - count_target(w))
        return c

    def random_comp():
        c = {}
        for u in movable:
            if rng.random() < 0.4:
                c[u] = rng.randint(1, min(cap(u), 8))
        return c

    best = dict(start)
    bc = cost(best)
    pool = [dict(start), {}]
    for it in range(3000):
        if it % 150 == 149:
            pool.append(random_comp())
        src = pool[rng.randrange(len(pool))] if rng.random() < 0.3 else best
        cand = dict(src)
        for _ in range(rng.randint(1, 3)):
            u = movable[rng.randrange(len(movable))]
            d = rng.randint(1, 3) * rng.choice((-1, 1))
            n = cand.get(u, 0) + d
            if n < 0:
                n = 0
            if n == 0:
                cand.pop(u, None)
            else:
                cand[u] = min(n, cap(u))
        if u == nxt and cand.get(nxt, 0) == 0:
            continue
        cnd_c = cost(cand)
        # A type the cost model does not price (not in model.json types, e.g. the enemy drones of the
        # endless ramp) adds nothing to the prediction, so introducing it is cost-neutral. Accept a
        # neutral candidate only when it introduces the next type in unlock order, otherwise the
        # unlock chain blocks every later type (the endless ramp: one_way_drone at 26, helicopter at 31).
        introduces_next = nxt is not None and cand.get(nxt, 0) > 0 and nxt not in introduced
        if cnd_c < bc - 1e-9 or (introduces_next and cnd_c <= bc + 1e-9):
            best, bc = cand, cnd_c
            pool.append(dict(cand))
            if len(pool) > 40:
                pool.pop(0)
    return best


rows = []
unlock_order = [u for _, u in UNLOCK if u != "commander"]
introduced = set()
comp = {}
prev_pred = None
for w in range(1, N + 1):
    target = targets.get(w)
    if target is None:
        sys.exit(f"target_costs.csv has no target for wave {w}")
    COUNT_CAP = math.ceil(count_target(w)) if COUNT_TARGET_ARG else 0
    comp = climb(dict(comp), target, w, prev_pred, set(introduced), unlock_order)
    fresh = [u for u in comp if u not in introduced]
    has_new = bool(fresh)
    bad = violations(comp, w, prev_pred, has_new, target)
    if bad:
        print(f"wave {w:2}: RULE VIOLATIONS ({bad})")
    introduced.update(comp)
    pred = predict(comp)
    # order rows: infantry first, then vehicles, aviation last
    order = sorted(comp, key=lambda u: (units[u]["type"] != "troops", units[u]["type"] == "aviation",
                                       int(units[u].get("threat_value") or 0)))
    delay = 0.0
    for u in order:
        n = comp[u]
        note = "new" if u in fresh else ""
        rows.append([w, u, n, round(delay, 1), interval(u), note])
        delay += min(12.0, 4.0 + n * interval(u) * 0.5)
    prev_pred = pred
    ct = f", count {sum(comp.values())}/{math.ceil(count_target(w))}" if COUNT_TARGET_ARG else ""
    print(f"wave {w:2}: target {target:6.0f}, predicted {pred:6.0f} "
          f"({100 * (pred - target) / target:+5.1f}%){ct}: " +
          ", ".join(f"{n} {u}" for u, n in comp.items()))

with open(out, "w", newline="", encoding="utf-8") as fh:
    wr = csv.writer(fh, lineterminator="\n")
    wr.writerow(["wave", "unit", "count", "delay_s", "interval_s", "notes"])
    wr.writerows(rows)
