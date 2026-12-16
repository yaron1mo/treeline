# Recruit sniper body

Use the PNG sheets for the game. Both sheets use [the same frame data](meta.json).

| Direction | Game sheet | Preview at 4× |
| --- | --- | --- |
| Southwest | [Diagonal](unit_recruit_diagonal_death_sniper_body.png) | [Diagonal GIF](preview.gif) |
| South | [Straight](unit_recruit_straight_death_sniper_body.png) | [Straight GIF](preview_straight.gif) |

Each sheet has 24 transparent 160 × 160 px frames in one row. The ground point is `[80, 114]`. Play at 12.5 frames per second. Hold frame 23. Mirror the diagonal view for southeast.

| Frames | Action |
| --- | --- |
| 0–2 | The first walk pose stays still. |
| 3–5 | The hit tears the shoulder. Goo sprays out. The arm leaves the body. |
| 6–11 | The body falls back. The arm moves away and drops. |
| 12–14 | The body and arm reach the ground. |
| 15–23 | The body and arm stay at rest. |

The preview background is `#938E7A`. The [source drawings](source/) are image-model redraws of the M4 recruit. The arm has a separate motion track. The walk pose comes from the approved headshot sheets on `claude/death-set`. These are review assets; they are not yet in Unity.
