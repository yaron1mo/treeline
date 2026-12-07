# Sprite stacking prototype (old tank)

Claude made this prototype on 2026-12-07 while Codex (#177) waited for its usage limit.

- `tank-slices-4x.png`: the 18 horizontal slices (1 px each), approved old_tank palette.
- `tank-stack-360.gif`: the stack drawn at 48 angles.
- `tank-stack-drive.gif`: the hull follows a curve. The turret turns apart from the hull and keeps aim on a target.
- Source: `tools/art/stack_tank.py`. The model is code, not a drawing. Terra views (#177) will replace it.

Open points: the pig face reads only from the front. A drawn slice set from Terra must give more detail.

## All attackers, v1 (2026-12-07)

- Source: `tools/art/stack_lib.py` (library) and `tools/art/stack_attackers.py` (11 models).
- `attackers-front.png`: each unit at 90° (moves toward the camera) and 50°.
- `attackers-spin.gif`: all 11 units turn together. `<unit>-360.gif`: one unit.
- Rotors (FPV, Shahed, recon UAV, helicopter) and turrets (tanks, IFV) are separate parts.
- Aircraft fly 22–30 px above their ground shadow.
- Camo is olive-brown, not green, so vehicles stay visible on grass.
