# Gameplay captures (issue #211)

Captures from the real Unity game (demo scene, real Battle sim). They are not mockups. 10 FPS.

| File | Size | Frames | What it shows |
| --- | --- | --- | --- |
| `gameplay-battlefield-overview.gif` | 1280 × 720, 6.7 MB | 63 | Idle battlefield: camera, terrain, vegetation. Has a black area where the camera does not render. Seed not recorded. |
| `gameplay-infantry-combat.gif` | 960 × 720, 7.2 MB | 120 | Infantry moving, aiming, firing and dying (seed 211, normal speed: 10 machine-gun shots, 3 recruit deaths). |
| `gameplay-vehicle-motion.gif` | 960 × 540, 9.6 MB | 101 | Tank moving and turning (seed 211). Uses the v2 views (#199 not merged); the turret follows movement, it does not aim on its own. |
| `gameplay-horde-wave.gif` | 960 × 540, 9.2 MB | 120 | Demo wave 40 in motion (seed 211). Fewer than 100 attackers. |
| `gameplay-effects.gif` | 960 × 540, 6.2 MB | 90 | Shots and combat (seed 211, 3× speed). Does not yet show explosions, smoke, debris or every death cause from #158. |
| `gameplay-ui-loop.gif` | 960 × 600, 9.5 MB | 138 | Real HUD in the WebGL player (seed 211): placement, money, wave 1, early call of wave 2. No upgrade control: the demo has none in `PlaytestView`. |

Still open (Unity-only): an effects capture with explosions, smoke, destruction, debris and deaths by cause, and an overview capture with a fixed seed.
