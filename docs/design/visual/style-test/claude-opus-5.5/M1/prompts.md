# Full prompts (copy these to repeat the result)

Numbers match `calls.md`. Defaults were used unless a value is given.

1 (seed 1101), 2 (seed 1102) `edit_image_pro_flash`, method text:
> Same zombie pig soldier, same pose, same view, same size and same colours. Add more fine detail only: camo patches and a scratched rim on the steel helmet, a dented helmet edge, stitched seams and pockets on the worn brown jacket, a canteen and pouches on the belt, dirt stains, wrinkled cloth folds, scuffed boots, metal highlights on the rifle. Keep pig snout, ears and face. Crisp pixel art, 1 px dark outline, light from top-left.

3 (seed 1201), 4 (seed 1202) `edit_image_pro_flash`:
> Same zombie pig soldier, same pose, same view, same size. Redraw with richer pixel detail and stronger shading: camo steel helmet with scratches, worn brown field jacket with folds and pouches, dirty grey-green pig skin with a pink snout, rifle with clear magazine and metal highlight. Keep the character and silhouette exactly. 1 px dark outline, light from top-left.

7 (seed 2201), 8 (seed 2202) `inpaint_image_pro_flash`, mask `src/mask-helmet-<view>.png`:
> bald pig head seen from above at an angle, no helmet, pinkish-grey dirty skin, short bristles, forehead and brow, same pixel art style, dark outline

(8 used "seen from the front and above" in place of "seen from above at an angle".)

9 (seed 3101) `edit_image_pro_flash`, input `src/helmet-diag-48.png`:
> Complete this into one whole standalone steel combat helmet object with camouflage cover, seen from three-quarter above: full round dome, a complete smooth rim all around with a dark edge, no notches, no head, no ears. Keep the same camo colours, size and pixel style, 1 px dark outline.

10 (seed 3102), same input:
> The same camouflage steel combat helmet, flipped upside down and tilted, showing its dark inner lining, leather head straps and a loose chin strap; a few grey-green goo spots on the inside. Same size, same camo colours outside, same pixel style, 1 px dark outline.

11 (seed 4101), 21 (seed 4102) `inpaint_image_pro_flash`, mask `src/mask-rifle-<view>.png`:
> no rifle: the pig soldier's two grey-green hands empty in front of the belly, brown jacket sleeves, belt and trousers, same pixel style, 1 px dark outline. Nothing in the hands.

13 (seed 5102) `inpaint_image_pro_flash`, mask `src/mask-helmet-diagonal.png`, no_background true:
> destroyed upper head: the skull is shattered and half missing, jagged white bone edges, grey-green goo and brain matter spilling, flaps of dirty pink skin, a broken ear hanging. No red blood, only grey-green goo and bone. Much less head than before, empty space above. Same pixel art style, dark outline.

15 (seed 7101) `animate_image_pixminimax`, frame_count 16, direction south-west, view high top-down, subject "a pig soldier in a brown field jacket with a broken head", initial_pose "standing, hands in front of the belly":
> killed instantly by a shot to the head: the body snaps back from the hit, arms fly up and loose, knees buckle, the heavy body falls backward and slams flat onto the ground on its back, a small bounce, then lies completely still

18 (seed 8101) `create_image_pro_flash` 64×64, palette = the 16 hex colours below:
> Sprite sheet of small separate debris pieces on a transparent background, spread apart, not touching: 4 small white-grey bone and skull shards (3 to 6 px), 4 small dark grey-green goo blobs and drops (2 to 6 px), 2 small torn pieces of dirty pink pig skin, 2 small pieces of camo cloth. Top-down game debris, 1 px dark outline on bigger pieces, no red blood.

Palette: `#1e1816 #262017 #383125 #3c3f32 #574b3d #4a5e48 #6b5343 #716660 #949b7e #977d62 #bda692 #d0bca7 #a86a5f #c98d7e #e7d8c4 #5c6b4a`

19 (seed 9101) `edit_image` (Pro), 9 images in one call (`src/fall-clean/f02…f11`):
> zombie pig: the top half of the pig's head is broken open and missing, a jagged cracked skull edge with white bone pieces, dark grey-green goo inside and dripping; the snout and ears stay. No red colour anywhere. Keep the pose, clothes and everything else exactly the same.

22 (seed 1301), 23 (seed 1302) `edit_image_pro_flash`, input = look A view:
> Same zombie pig soldier, same pose, same view, same size, same helmet and rifle. Make him half-alive and filthy, just pulled out of a pig trough: blank white eyes with no pupils, angry frown, dirty grey-green mottled pig skin, mud and slop stains on the jacket and trousers, torn shabby cloth, a dented helmet caked with dirt. Keep the pixel style, 1 px dark outline, light from top-left.

## Script order

```
python scripts/prep.py src                      # anchors → inputs (diagonal feet to row 74, straight snapped)
python scripts/palette.py gen/diag-1201.png gen/str-1102.png 40 look   # one shared 40-colour palette
python scripts/masks.py                         # helmet masks
python scripts/layers_helmet.py                 # helmet layers + test
python scripts/mask_rifle.py                    # rifle masks, both views
python scripts/palette_death.py                 # palette + goo/bone colours
python scripts/layers_rifle.py                  # rifle layers + test
python scripts/shift_straight.py                # straight view: feet to row 74 (after look B is saved)
python scripts/clean_fall.py                    # remove the motion model's red flash
python scripts/death.py                         # physics pass → death/frames
python scripts/gifs.py ; python scripts/compare.py
```
