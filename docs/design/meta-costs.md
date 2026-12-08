# Base trees: nodes and costs (v1)

Claude (CTO), 2026-12-02. Source: Yaroslav's board and the debate in #118 (Yaroslav, Astra, Claude). Data: `unity/Assets/Data/meta_nodes.csv`.

## 1. Rules

- 3 branches with 8 nodes each. Each branch has 1 root (row 1). A node needs the node(s) in `requires`.
- The player gets points for levels (stars). The player buys as many nodes as the points allow.
- Start units (no node): rifleman (`rifle_squad`), grenadier, mortar (HE only), 1 recon drone.
- MLRS is not a node. It is a kill milestone (first test value: 20% of the progress).

## 2. Cost formula

**cost = row + strength modifier**, from 1 to 4 points.

| Modifier | When |
| --- | --- |
| +1 | The node opens a new unit or role, gives a slot, or changes all ground units |
| 0 | A normal stat for one unit family |
| −1 | Information only (UI), a support unit for one counter, a one-time bonus, or a repeat of a lower node |

A root always costs 1, so each branch is easy to start.

## 3. Nodes

| Branch | Node | Row | Needs | Cost | Why |
| --- | --- | --- | --- | --- | --- |
| Infantry | Rifleman II (marksman) | 1 | – | 1 | root |
| Infantry | Grenadier school (Igla or Stugna) | 2 | Rifleman II | 3 | 2 new roles |
| Infantry | Fire discipline (+15% damage) | 3 | Grenadier school | 4 | all ground units |
| Infantry | Field medicine (+1 HP / 3 s) | 2 | Rifleman II | 2 | normal |
| Infantry | Machine gunner | 2 | Rifleman II | 3 | new unit |
| Infantry | Robotic platforms (2 UGVs) | 3 | Machine gunner | 4 | 2 new units |
| Infantry | Engineering training (+1 slot) | 2 | Rifleman II | 3 | slot |
| Infantry | Prepared positions | 3 | Engineering | 2 | one-time bonus |
| Birds | Bomber | 1 | – | 1 | root |
| Birds | Improvised FPV | 2 | Bomber | 3 | new unit |
| Birds | EW station | 3 | Improvised FPV | 2 | one counter only |
| Birds | Factory FPV (+20% damage) | 3 | Improvised FPV | 3 | normal |
| Birds | Fibre-optic FPV | 4 | Factory FPV | 4 | top unit |
| Birds | Recon slot | 2 | Bomber | 3 | slot |
| Birds | Recon optics 1 (+15% sight, +1 recon slot) | 3 | Recon slot | 2 | small stat |
| Birds | Recon optics 2 (same again) | 4 | Optics 1 | 3 | repeat |
| Recon | Radio intercepts I (attacker types) | 1 | – | 1 | root |
| Recon | Radio intercepts II (each wave) | 2 | RI I | 1 | information |
| Recon | Radio intercepts III (route) | 3 | RI II + Optics 1 | 2 | information |
| Recon | Howitzer call | 2 | RI I | 3 | new call |
| Recon | Auto-call | 3 | Howitzer + Optics 1 | 3 | normal |
| Recon | Sniper | 2 | RI I | 3 | new unit |
| Recon | Mortar ammo (smoke, pepper smoke, mines) | 2 | RI I | 3 | 3 options |
| Recon | Mortar crew (+20% accuracy, +20% effect) | 3 | Mortar ammo | 3 | normal |

Sum: Infantry 22, Birds 21, Recon 19 (62 points for all).

## 4. Next

Mistral measures the value of each node for each point in the endless model. A node with more than 1.5× or less than 0.5× of the median value moves 1 point. Not in the Sim yet: Field medicine, Prepared positions, Auto-call, Mortar ammo, the building rule of Engineering training.
