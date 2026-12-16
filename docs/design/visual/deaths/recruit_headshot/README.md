# Recruit headshot

Use the PNG sheets for the game. Both sheets use the same [frame data](meta.json).

| Direction | Game sheet | Preview at 4× |
| --- | --- | --- |
| Southwest | [Diagonal](unit_recruit_diagonal_death_headshot.png) | [Diagonal GIF](preview.gif) |
| South | [Straight](unit_recruit_straight_death_headshot.png) | [Straight GIF](preview_straight.gif) |

## Playback

1. Keep the sheet at 3840 × 160 px.
2. Read 24 frames from left to right. Each frame measures 160 × 160 px.
3. Set the ground point to pixel `[80, 114]`. Pixel `[0, 0]` is the centre of the top left pixel.
4. For southeast, mirror the diagonal sprite about the ground point.
5. Play frames 0 to 23 once at 12.5 fps. Each frame lasts 80 ms.
6. Hold frame 23 for the corpse.

The [walk sheets](../../attack-infantry/recruit/walk/) use 80 × 80 px frames. Each death frame adds 40 px on each side. The ground point moves from `[40, 74]` to `[80, 114]`. Each art pixel stays 1 px wide.

| Frame | Action |
| --- | --- |
| 0 to 2 | The recruit holds the first walk pose. |
| 3 | The flash marks the hit. |
| 4 to 8 | The helmet lifts. Fragments leave the head. |
| 9 | The rifle hits the ground and slides. |
| 11 | The shoulder hits the ground. The grey-green stain spreads. |
| 12 to 21 | The helmet rebounds 2 times and rocks on the ground. |
| 22 to 23 | The body, helmet, rifle and debris stay at rest. |

The PNG background has zero alpha. The stain, dust and shadows have partial alpha. Only the GIFs show the neutral ground (`#938E7A`).

## Sources and checks

The first 3 frames match frame 0 of each walk exactly. The [current recruit](../../attack-infantry/recruit/) uses the [shared palette](../../attack-infantry/palette.png). The effects keep the grey-green colours from [M4](../../style-test/astra/M4/README.md).

Both views use the [M4 fall drawings](../../style-test/astra/M4/source/) and the timing from [impact.py](../../style-test/astra/impact.py). The straight view starts with the south pose. The body turns during the fall. The loose items follow different paths in this view.

All 48 frames have at least 10 px of clear space at each edge. Each GIF matches its sheet at 4×. Both animations take 1.92 s.
