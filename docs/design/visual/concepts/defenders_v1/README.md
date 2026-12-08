# Defender concepts v1

`rifle_squad_wip.png` is a generated concept for the rifle squad. It is not a game sprite.
The image shows 4 poses. The poses need separate files and a native pixel grid.
The image uses the approved recruit as a style reference. ImageGen made the image.

## Game sprites (Claude, 2026-12-08, standard.md 10c)
`docs/design/visual/defenders/rifle_squad/`: idle, reload, shoot, diagonal, 80 × 80 frame, body height 54 px, feet on the recruit baseline (row 67). Made with `tools/art/concept_to_sprite.py` from `rifle_squad_wip.png`.
For the other defenders: generate a concept sheet (poses side by side on white, same style), then run
`python3 tools/art/concept_to_sprite.py <sheet.png> docs/design/visual/defenders/<unit> <unit>_idle,<unit>_shoot,...,<unit>_diagonal 54`.

## Rifle squad WIP 2

ImageGen made these concepts from the approved recruit and the idle concept.
The images do not meet the native grid or palette rules. They need review and conversion.

- `rifle_squad_idle_wip2.png`: idle pose, facing up.
- `rifle_squad_shoot_wip2.png`: firing pose with a muzzle flash.
- `rifle_squad_diagonal_wip2.png`: diagonal pose, facing up-left.

## Rifle squad sprites

These files use a 96 × 96 px transparent canvas and a shared palette of at most 24 colors.
The poses come from `rifle_squad_wip.png` and use the existing native-grid conversion.

- `rifle_squad_idle.png`: idle pose, facing up.
- `rifle_squad_shoot_01.png`: firing pose before the muzzle flash.
- `rifle_squad_shoot_02.png`: firing pose with the muzzle flash.
- `rifle_squad_diagonal.png`: diagonal pose, facing up-left.

## Machine gun sprites

ImageGen made the concepts from the approved recruit and rifle squad references.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `machine_gun_idle.png`: idle pose, facing up.
- `machine_gun_shoot_01.png`: firing pose before the muzzle flash.
- `machine_gun_shoot_02.png`: firing pose with the muzzle flash.
- `machine_gun_diagonal.png`: diagonal pose, facing up-left.

## Sniper sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `sniper_idle.png`: idle pose, facing up.
- `sniper_shoot_01.png`: firing pose before the muzzle flash.
- `sniper_shoot_02.png`: firing pose with the muzzle flash.
- `sniper_diagonal.png`: diagonal pose, facing up-left.

## Mortar sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `mortar_idle.png`: idle pose, facing up.
- `mortar_shoot_01.png`: firing pose before the muzzle flash.
- `mortar_shoot_02.png`: firing pose with the muzzle flash.
- `mortar_diagonal.png`: diagonal pose, facing up-left.

## Anti-tank sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `anti_tank_idle.png`: idle pose, facing up.
- `anti_tank_shoot_01.png`: firing pose before the muzzle flash.
- `anti_tank_shoot_02.png`: firing pose with the muzzle flash.
- `anti_tank_diagonal.png`: diagonal pose, facing up-left.

## Air defence sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `air_defence_idle.png`: idle pose, facing up.
- `air_defence_shoot_01.png`: firing pose before the muzzle flash.
- `air_defence_shoot_02.png`: firing pose with the muzzle flash.
- `air_defence_diagonal.png`: diagonal pose, facing up-left.

## FPV operator sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The action frames show the operator using the controller.

- `fpv_operator_idle.png`: idle pose, facing up.
- `fpv_operator_shoot_01.png`: action pose before the controller input.
- `fpv_operator_shoot_02.png`: action pose with controller input.
- `fpv_operator_diagonal.png`: diagonal pose, facing up-left.

## Recon drone sprites

ImageGen made the concepts from the approved recruit reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The action frames show the drone camera and rotors.

- `recon_drone_idle.png`: idle view, facing up.
- `recon_drone_shoot_01.png`: action view before the camera change.
- `recon_drone_shoot_02.png`: action view with the camera change.
- `recon_drone_diagonal.png`: diagonal view, facing up-left.

## Marksman sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `marksman_idle.png`: idle pose, facing up.
- `marksman_shoot_01.png`: firing pose before the muzzle flash.
- `marksman_shoot_02.png`: firing pose with the muzzle flash.
- `marksman_diagonal.png`: diagonal pose, facing up-left.

## Grenadier sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `grenadier_idle.png`: idle pose, facing up.
- `grenadier_shoot_01.png`: firing pose before the muzzle flash.
- `grenadier_shoot_02.png`: firing pose with the muzzle flash.
- `grenadier_diagonal.png`: diagonal pose, facing up-left.

## Igla sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `igla_idle.png`: idle pose, facing up.
- `igla_shoot_01.png`: firing pose before the muzzle flash.
- `igla_shoot_02.png`: firing pose with the muzzle flash.
- `igla_diagonal.png`: diagonal pose, facing up-left.

## Stugna sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 128 × 128 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `stugna_idle.png`: idle pose, facing up.
- `stugna_shoot_01.png`: firing pose before the muzzle flash.
- `stugna_shoot_02.png`: firing pose with the muzzle flash.
- `stugna_diagonal.png`: diagonal pose, facing up-left.

## Bomber operator sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The action frames show the operator using the controller.

- `bomber_operator_idle.png`: idle pose, facing up.
- `bomber_operator_shoot_01.png`: action pose before the controller input.
- `bomber_operator_shoot_02.png`: action pose with controller input.
- `bomber_operator_diagonal.png`: diagonal pose, facing up-left.

## Fibre FPV operator sprites

ImageGen made the concepts from the rifle squad reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The action frames show the operator using the controller.

- `fpv_fibre_operator_idle.png`: idle pose, facing up.
- `fpv_fibre_operator_shoot_01.png`: action pose before the controller input.
- `fpv_fibre_operator_shoot_02.png`: action pose with controller input.
- `fpv_fibre_operator_diagonal.png`: diagonal pose, facing up-left.

## Electronic warfare station sprites

ImageGen made the concepts from the approved recruit reference.
The files use a 96 × 96 px transparent canvas and a shared palette.
The action frames show the station status light.

- `ew_station_idle.png`: idle view, facing up.
- `ew_station_shoot_01.png`: action view before activation.
- `ew_station_shoot_02.png`: action view with the status light.
- `ew_station_diagonal.png`: diagonal view, facing up-left.

## Machine gun ground vehicle sprites

ImageGen made the concepts from the approved recruit reference.
The files use a 128 × 128 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `ugv_mg_idle.png`: idle view, facing up.
- `ugv_mg_shoot_01.png`: firing view before the muzzle flash.
- `ugv_mg_shoot_02.png`: firing view with the muzzle flash.
- `ugv_mg_diagonal.png`: diagonal view, facing up-left.

## Grenade ground vehicle sprites

ImageGen made the concepts from the approved recruit reference.
The files use a 128 × 128 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `ugv_grenade_idle.png`: idle view, facing up.
- `ugv_grenade_shoot_01.png`: firing view before the muzzle flash.
- `ugv_grenade_shoot_02.png`: firing view with the muzzle flash.
- `ugv_grenade_diagonal.png`: diagonal view, facing up-left.

## Howitzer sprites

ImageGen made the concepts from the approved recruit reference.
The files use a 128 × 128 px transparent canvas and a shared palette.
The firing frame uses the muzzle flash from the rifle squad concept.

- `howitzer_idle.png`: idle view, facing up.
- `howitzer_shoot_01.png`: firing view before the muzzle flash.
- `howitzer_shoot_02.png`: firing view with the muzzle flash.
- `howitzer_diagonal.png`: diagonal view, facing up-left.

`review-sheet-2x.png`: all defender sprite views at 2× scale on `#677a4b`.

`palette.hex`: the 24 colors shared by the 72 defender sprite files.
