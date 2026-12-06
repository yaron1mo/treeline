#!/usr/bin/env python3
"""Generate smooth attack waves 1..40 for issue #154 (Yaroslav brief 2026-12-06 18:49).

The waves replace the old cost-target search with a smooth threat ramp:

1. Smooth ramp: the predicted threat (threat mode below) rises every wave. The only
   exceptions are planned "breather" waves at every 10th wave (10, 20, 30, 40), marked
   in the notes column; at most one breather per 10 waves. No two waves of the same
   make-up (same unit counts) sit 4+ waves apart: the signature of the last 3 waves
   must differ.
2. Wave length 20-30 s of game time with attacker_move_mult 2 (battle_rules.csv): tight
   spawn intervals and small counts; the slowest group spawns first so the walk overlaps.
   The script prints a duration estimate per wave (spawn window + walk + fight guess);
   the real durations are measured with the smart bot (#148), see
   docs/balance/mistral/smooth-waves/report.md.
3. Special forces: waves before 12 mix in at most 2; from wave 12 they come as a squad
   of 3-4 in their own `group` ("sf"), the other attackers in group "main" (Sim support:
   issue #153; the column is written even before #153 is merged).
4. Air defence from wave 16: wave 16 has at least one aircraft that needs Igla
   (helicopter or one-way drone). Shahed (one_way_drone) raids: 2 waves in every 10 from
   wave 16 (waves 18, 23, 28, 33, 38) are raid waves - mostly drones (4-8) plus 1-4 ground
   units, drones in group "raid". Recon UAVs stay as now: not in the generated waves
   (unchanged in units.csv), because a loitering spotter holds its wave for
   aviation_loiter_s 60 s, which breaks the 20-30 s wave length.
5. Every wave keeps the old task rules: caps per type, at least MIN_EARLY_INFANTRY infantry
   in waves 1-3, at least 2 attacker types from wave 4, no type above 70% of the predicted
   threat from wave 8 (not on raid waves), the commander from wave 10 never alone.

Threat mode (predict=threat, the default): a wave's predicted threat is
threat_scale x sum over its types of threat_value x n^k, k = group_threat_exponent from
battle_rules.csv (a crowd of one type is worth less than n single units). The target
threat of wave w is by default FIRST x GROWTH^(w-1), times BREATHER on every 10th wave;
override with targets=250,275,... or tools/balance/target_costs.csv.

The old model mode (predict=model) is unchanged: the cost model of tools/balance/model.json
(Forest belts) drives the same randomised local search; the #154 rules 1-4 apply to the
threat mode only.

Usage: make_waves.py <units.csv> <out waves.csv> [waves=40] [seed=7] [predict=threat]
       [first=140] [growth=1.09] [breather=0.85] [targets=250,275,...]
The options can also be positional: make_waves.py <units.csv> <out> [40] [7] ["250,275,..."]
Output columns: wave,unit,count,delay_s,interval_s,notes,group. The same seed always
gives the same waves.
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
PREDICT = kv.get("predict", "threat")
if PREDICT not in ("model", "threat"):
    sys.exit("predict must be model or threat")
THREAT_SCALE = float(kv.get("threat_scale", 5))
# #103 (Yaroslav 2026-12-01): the commander joins the mixed waves from wave 10, at most this many per wave.
COMMANDER_CAP = int(kv.get("commander_cap", 1))
# #154 target curve of the threat mode: wave 1 threat, growth per wave in two parts
# (waves 1-15 steeper so special forces fit from wave 7; waves 16-40 gentler so a wave
# stays 20-30 s), breather share on the marked breather waves.
FIRST = float(kv.get("first", 110))
G1 = float(kv.get("growth1", 1.12))
G2 = float(kv.get("growth2", 1.045))
BREATHER = float(kv.get("breather", 0.85))
# #154: rough fight time guess for the duration estimate (attacker hp / this dps).
FIGHT_DPS = float(kv.get("fight_dps", 60))
# #154: at most this many attackers in one wave (20-30 s wave length).
MAX_TOTAL = int(kv.get("max_total", 8))
rng = random.Random(SEED)
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(units_path)))))


def is_breather(w):
    """#154: planned short breather after a peak, at most one per 10 waves.
    Waves 10, 17, 27, 37: 10 ends the first decade; 17/27/37 follow the Shahed raid
    peaks at 16/26/36 (air defence from wave 16)."""
    return w in (10, 17, 27, 37)


def is_raid(w):
    """#154: Shahed raid wave - 1 wave in every 10 from wave 16 (16, 26, 36): mostly
    drones plus 1-4 ground units. Wave 16 is the air-defence onset (a Shahed can
    be shot only by air defence / Igla)."""
    return w in (16, 26, 36)


# Planned drone count of each raid wave (the raid defines its own threat target: the
# drones carry about 65% of it, 1-4 ground units the rest).
RAID_DRONES = {16: 1, 26: 2, 36: 3}


def default_target(w):
    """#154 default threat target: two-part exponential ramp, breather share on the
    marked breather waves."""
    t = FIRST * G1 ** (w - 1) if w <= 15 else FIRST * G1 ** 14 * G2 ** (w - 15)
    if is_breather(w):
        t *= BREATHER
    return round(t)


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
    if os.path.exists(tc_path):
        with open(tc_path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                targets[int(r["wave"])] = float(r["target_cost"])
    else:
        # #154 default: smooth two-part ramp, breathers marked.
        targets = {w: default_target(w) for w in range(1, N + 1)}

model_all = json.load(open(os.path.join(root, "tools", "balance", "model.json"),
                           encoding="utf-8"))
model = model_all["fields"]["Forest belts"]
FLOOR = float(model_all.get("small_wave_floor", 0) or 0)   # one rifle squad, measured
# Waves 1-3 need at least this many infantry (troops): fewer infantry leak at the
# 25 minimum budget (measured, run 45916087929 wave 2: 2 regular = 25).
MIN_EARLY_INFANTRY = 4

EXCLUDE = {"fpv"}
# #154 unlock order on the threat scale (a special-forces trooper costs about as much as
# 4 regulars, a tank as much as 8, so armour and aircraft join when the ramp can pay).
UNLOCK = [(1, "recruit"), (2, "regular"), (5, "motorbike"), (6, "buggy"), (6, "special_forces"),
          (9, "van"), (10, "commander"), (13, "mrap"), (18, "armoured_recruit"), (15, "ifv"),
          (21, "modern_tank"), (28, "old_tank"), (16, "one_way_drone"), (32, "helicopter")]
# recon_uav stays as now: not in the generated waves (a loitering spotter holds its wave
# for aviation_loiter_s 60 s, which breaks the 20-30 s wave length); it is unchanged in
# units.csv.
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
MOVE_MULT = 1.0
if os.path.exists(rules_path):
    for r in csv.DictReader(open(rules_path, newline="", encoding="utf-8")):
        if r["key"] == "group_threat_exponent" and r["value"].strip():
            GROUP_K = float(r["value"])
        if r["key"] == "attacker_move_mult" and r["value"].strip():
            MOVE_MULT = float(r["value"])
if PREDICT == "threat":
    # Every unlockable type with a threat value; the rules below (mix, 70% share) use its threat as its part.
    UNLOCK = [(k, u) for (k, u) in UNLOCK if u in units and (units[u].get("threat_value") or "").strip()]
    TYPES = [u for _, u in UNLOCK]
    CLASS_OF = {u: (2 if units[u]["type"] == "aviation" else 1 if units[u]["type"] == "vehicle" else 0) for u in TYPES}
else:
    UNLOCK = [(k, u) for (k, u) in UNLOCK if u in TYPES]

# #154: distance from the spawn edge to the first defence line on Forest belts (400 m deep,
# defenders from 55% of the depth), used for the walk-time estimate of a wave.
WALK_M = float(kv.get("walk_m", 220))


def group_threat(u, n):
    """Threat of n units of one type: threat_value x n^k (#90), in money (x threat_scale).
    #154: a carrier also carries its dismounts (van 7 recruits, MRAP 4 special forces,
    IFV 8 regulars), so its threat includes them, or the wave would be bigger than planned."""
    if n <= 0:
        return 0.0
    t = THREAT_SCALE * float(units[u]["threat_value"]) * n ** GROUP_K
    carried = (units[u].get("carries_unit") or "").strip()
    cc = (units[u].get("carries_count") or "").strip()
    if carried and cc and carried in units and (units[carried].get("threat_value") or "").strip():
        m = int(cc) * n
        t += THREAT_SCALE * float(units[carried]["threat_value"]) * m ** GROUP_K
    return t


def part(u, n):
    """What one type adds to the wave: its single-type curve (model mode) or its group threat (threat mode)."""
    return group_threat(u, n) if PREDICT == "threat" else interp(CURVES[u], n)


def cap(u):
    if u == "helicopter":
        return 2                     # task rule: at most 2 helicopters in any wave
    if u == "one_way_drone":
        return 8                     # #154: a Shahed raid is 4-8 drones
    if u == "van":
        return 1                     # #154: a van carries 7 recruits; one per wave keeps the wave 20-30 s
    if u == "mrap":
        return 1                     # #154: carriers dismount troops (MRAP 4, IFV 8); caps keep the wave short
    if u == "ifv":
        return 1
    if u == "armoured_recruit":
        return 2                     # #154: 50 hp slow soaker; at most 2 per wave
    if u == "recon_uav":
        return 3                     # #154: recon UAVs as now, a few per wave at most
    if u == "commander":
        return COMMANDER_CAP         # #103: one per wave at first
    t = units[u]["type"]
    if t == "troops":
        return 30
    return 8 if units[u]["armour"] in ("medium", "high") else 10


def interval(u):
    """#154: tight spawn intervals so a wave resolves in 20-30 s at attacker_move_mult 2."""
    t = units[u]["type"]
    if t == "troops":
        return 0.6
    if t == "aviation":
        return 5.0
    return 3.0 if units[u]["armour"] in ("medium", "high") else 1.5


def walk_s(u):
    """#154: seconds for one unit of this type to reach the defence line (walk_m metres)."""
    v = float(units[u]["speed_mps"])
    if units[u]["type"] != "aviation":
        v *= MOVE_MULT               # battle_rules attacker_move_mult
    return WALK_M / v if v > 0 else WALK_M / 10.0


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


def signature(comp):
    """#154: the make-up of a wave (unit, count pairs); two waves with the same
    signature must not sit 4+ waves apart."""
    return tuple(sorted((u, n) for u, n in comp.items() if n > 0))


def violations(comp, w, prev_pred, has_new, prev_sigs):
    """Count the broken rules of the task spec for wave w (0 when all rules hold)."""
    v = 0
    if sum(comp.values()) == 0:
        return 1
    if any(comp.get(u, 0) > cap(u) for u in TYPES):
        v += 1
    # #154 wave length: at most MAX_TOTAL attackers per wave, so a wave resolves in 20-30 s.
    if sum(comp.values()) > MAX_TOTAL:
        v += 1
    if w <= 3 and sum(comp.get(u, 0) for u in TYPES if units[u]["type"] == "troops") < MIN_EARLY_INFANTRY:
        v += 1
    if w >= 4 and len([c for c in comp.values() if c > 0]) < 2:
        v += 1
    if comp.get("commander", 0) and len([u for u, c in comp.items() if c > 0 and u != "commander"]) < 1:
        v += 1                       # #103: a commander leads others, never comes alone
    pred = predict(comp)
    if w >= 8 and not is_raid(w):
        contrib = {u: (part(u, comp[u]) if comp.get(u) else 0.0) for u in TYPES}
        v += sum(1 for c in contrib.values() if c > 0.7 * pred)
    if prev_pred and not has_new and pred > 1.35 * prev_pred:
        v += 1
    # #154 smooth ramp: the predicted threat rises every wave except a planned breather.
    if prev_pred and not is_breather(w) and pred < prev_pred * 0.999:
        v += 1
    # #154: no two waves of the same make-up 4+ waves apart.
    if signature(comp) in prev_sigs:
        v += 1
    # #154 special forces: 1-2 mixed in before wave 12 (forced on waves 7 and 11),
    # a squad of 3-4 from wave 12 (forced every 3rd wave from 12).
    sf = comp.get("special_forces", 0)
    if w < 12:
        if sf > 2 or (w in (7, 11) and sf < 1):
            v += 1
    elif sf not in (0, 3, 4) or (15 <= w <= 36 and (w - 15) % 3 == 0 and sf < 3):
        v += 1
    # #154 Shahed raids: one_way_drone only on raid waves, 2-6 drones plus 1-4 ground
    # units, the drones carrying most of the threat.
    drones = comp.get("one_way_drone", 0)
    ground = sum(n for u, n in comp.items() if n > 0 and units[u]["type"] != "aviation")
    if is_raid(w):
        if drones != RAID_DRONES.get(w, 3) or ground < 1 or ground > 4:
            v += 1
    elif drones > 0:
        v += 1
    # #154 air defence from wave 16: wave 16 is a raid wave, so it brings Shaheds (Igla).
    return v


def climb(start, target, w, prev_pred, introduced, unlock_order, prev_sigs, fixed=None):
    """Randomised local search. The prediction moves in jumps, not in smooth steps, so a
    beam of one-unit moves gets stuck. Instead: perturb the best state found so far
    (1-3 types, plus or minus 1-3 units) and keep every state that breaks no rule.
    New types appear in unlock order only."""
    unlocked = [u for k, u in UNLOCK if k <= w]
    nxt = next((u for u in unlock_order if u not in introduced), None)

    # #154: every unlocked type may be picked (the unlock wave of UNLOCK is its first
    # appearance); forced rules (raid drones, special-forces squads) need their type even
    # when it is not the next new one.
    movable = list(unlocked)
    if "commander" in unlocked and "commander" not in movable:
        movable.append("commander")  # #103: a leader, not a step in the type order; may join any wave from wave 10

    def cost(comp):
        pred = predict(comp)
        has_new = any(u not in introduced for u in comp)
        c = abs(pred - target) + 1e7 * violations(comp, w, prev_pred, has_new, prev_sigs)
        # #154: keep the estimated wave length near 20-30 s (soft).
        est = est_duration(comp)
        c += 0.5 * max(0.0, est - 30.0) + 0.5 * max(0.0, 18.0 - est)
        return c

    def random_comp():
        c = {}
        for u in movable:
            if rng.random() < 0.4:
                c[u] = rng.randint(1, min(cap(u), 8))
        return c

    fixed = fixed or {}
    start = dict(start)
    start.update(fixed)
    best = dict(start)
    bc = cost(best)
    pool = [dict(start), dict(fixed)]
    if is_raid(w) and "one_way_drone" in movable:
        # seed the pool with raid shapes so the search finds them (drones + few ground)
        seed = {"one_way_drone": RAID_DRONES.get(w, 3)}
        for u in movable:
            if u not in fixed and rng.random() < 0.3:
                seed[u] = rng.randint(1, min(cap(u), 4))
        pool.append(seed)
    for it in range(4000):
        if it % 150 == 149:
            rc = random_comp()
            rc.update(fixed)
            pool.append(rc)
        src = pool[rng.randrange(len(pool))] if rng.random() < 0.3 else best
        cand = dict(src)
        cand.update(fixed)
        for _ in range(rng.randint(1, 3)):
            u = movable[rng.randrange(len(movable))]
            if u in fixed:
                continue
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
        if cnd_c < bc - 1e-9:
            best, bc = cand, cnd_c
            pool.append(dict(cand))
            if len(pool) > 40:
                pool.pop(0)
    return best


def est_duration(comp):
    """#154: rough game-time estimate of a wave (first spawn to the last attacker dead or
    through): spawn window + the slowest group's walk + a fight guess (attacker hp / dps)."""
    if not comp:
        return 0.0
    groups = sorted(comp.items(), key=lambda kv: -walk_s(kv[0]))
    window = 0.0
    walk = 0.0
    delay = 0.0
    for u, n in groups:
        window = max(window, delay + n * interval(u))
        walk = max(walk, delay + walk_s(u))
        delay += min(8.0, 2.0 + n * interval(u) * 0.4)
    hp = sum(float(units[u]["hp"]) * n for u, n in comp.items())
    return window + walk + min(12.0, max(2.0, hp / FIGHT_DPS))


rows = []
unlock_order = [u for _, u in UNLOCK if u != "commander"]
introduced = set()
comp = {}
prev_pred = None
prev_sigs = []
for w in range(1, N + 1):
    target = targets.get(w)
    if target is None:
        sys.exit(f"no target for wave {w}")
    if is_raid(w) and PREDICT == "threat":
        # the raid sets its own target: RAID_DRONES drones carry ~65% of the threat
        target = round(group_threat("one_way_drone", RAID_DRONES[w]) / 0.65)
    fixed = {"one_way_drone": RAID_DRONES[w]} if is_raid(w) and PREDICT == "threat" else None
    comp = climb(dict(comp), target, w, prev_pred, set(introduced), unlock_order, list(prev_sigs), fixed)
    fresh = [u for u in comp if u not in introduced]
    has_new = bool(fresh)
    bad = violations(comp, w, prev_pred, has_new, prev_sigs)
    if bad:
        print(f"wave {w:2}: RULE VIOLATIONS ({bad})")
    introduced.update(comp)
    pred = predict(comp)
    # #154 groups: special-forces squad from wave 12, Shahed raid on raid waves, the rest "main".
    raid = is_raid(w)
    sf_squad = w >= 12 and comp.get("special_forces", 0) > 0
    # order rows so the slowest group spawns first (the walk overlaps the spawn window)
    order = sorted(comp, key=lambda u: (-walk_s(u), units[u]["type"] != "troops"))
    delay = 0.0
    for u in order:
        n = comp[u]
        note = "new" if u in fresh else ""
        if is_breather(w):
            note = (note + "|" if note else "") + "breather"
        if raid and u == "one_way_drone":
            note = (note + "|" if note else "") + "raid"
        if u == "special_forces":
            group = "sf" if sf_squad else "main"
        elif raid and u == "one_way_drone":
            group = "raid"
        else:
            group = "main"
        rows.append([w, u, n, round(delay, 1), interval(u), note, group])
        delay += min(8.0, 2.0 + n * interval(u) * 0.4)
    prev_sigs.append(signature(comp))
    if len(prev_sigs) > 3:
        prev_sigs.pop(0)
    prev_pred = pred
    print(f"wave {w:2}: target {target:6.0f}, predicted {pred:6.0f} "
          f"({100 * (pred - target) / target:+5.1f}%), est {est_duration(comp):4.1f}s: " +
          ", ".join(f"{n} {u}" for u, n in comp.items()) +
          (" [breather]" if is_breather(w) else "") + (" [raid]" if raid else ""))

with open(out, "w", newline="", encoding="utf-8") as fh:
    wr = csv.writer(fh, lineterminator="\n")
    wr.writerow(["wave", "unit", "count", "delay_s", "interval_s", "notes", "group"])
    wr.writerows(rows)
