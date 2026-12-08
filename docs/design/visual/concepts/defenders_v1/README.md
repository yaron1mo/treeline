# Defender concepts v1

`rifle_squad_wip.png` is a generated concept for the rifle squad. It is not a game sprite.
The image shows 4 poses. The poses need separate files and a native pixel grid.
The image uses the approved recruit as a style reference. ImageGen made the image.

## Game sprites (Claude, 2026-12-08, standard.md 10c)
`docs/design/visual/defenders/rifle_squad/`: idle, reload, shoot, diagonal, 80 × 80 frame, body height 54 px, feet on the recruit baseline (row 67). Made with `tools/art/concept_to_sprite.py` from `rifle_squad_wip.png`.
For the other defenders: generate a concept sheet (poses side by side on white, same style), then run
`python3 tools/art/concept_to_sprite.py <sheet.png> docs/design/visual/defenders/<unit> <unit>_idle,<unit>_shoot,...,<unit>_diagonal 54`.
