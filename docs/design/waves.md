# Wave design (v1)

Yaroslav and Claude, 2026-12-06. Every wave generator, balance run and level uses these rules.

## 1. A wave = the mass + threats

- **Mass:** recruits (`herd` style, `direct` route). Many, weak, die easily. They add pressure and money; alone they almost never get through.
- **Threats:** 0–3 separate packets. They make the wave hard:
  - **regulars**: a squad of 4–6, `bounding`;
  - **special forces**: 1–4, `column`, smart route, try to find a hole in the defence;
  - **vehicles**: first fast (motorbike, buggy), later armour;
  - **aircraft**: recon UAV, FPV, later Shahed raids.

## 2. Four difficulty knobs

1. Size of the mass. 2. Number and type of threats. 3. Timing: threats come with the mass or apart from it. 4. Number of ways: one lane or 2–3 sides.

## 3. Rhythm in blocks of 5 waves

- A new threat type appears **alone and small** first, so the player learns it; then it mixes with the others.
- Every 5th wave is a **peak**; the next wave is a short **breather**.
- Introduction order (demo campaign): recruits + regulars → special forces → light vehicles (buggy, motorbike) → aircraft for a few waves (air defence) → armour. Endless: air defence and Shahed raids from wave 16 (1–2 raid waves in every 10).

## 4. Length

A wave lasts **20–40 s** of game time (`attacker_move_mult` 2): all units leave the edge within the first ~10 s, then the fight. A level = 10–15 waves ≈ 10–15 min with the build time.

## 5. Knowing the next wave (playtest rule)

For the playtest the Recon branch starts with the next-wave view: Radio intercepts I (attacker types of the level) is removed from the test tree; **"next wave composition" becomes the row-1 node**, the route view moves to row 2. The bot knows the next wave only when it owns that node. The game tree is not changed until Yaroslav decides after the test.
