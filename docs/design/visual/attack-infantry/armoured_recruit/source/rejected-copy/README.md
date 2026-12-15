# Armoured recruit

[Compare the 4 units at 4×](compare.png) · [Straight walk](walk/straight.gif) · [Diagonal walk](walk/diagonal.gif) · [Loose helmet](headgear-loose.png)

![Recruit, regular, old armoured recruit and new armoured recruit at 4×](compare.png)

The top row shows the south view. The bottom row shows the southwest view. The new unit uses the olive helmet of the recruit. The common rim makes the camera angle clear. The padded vest, shoulder pads and wide belly identify the heavy unit.

## Camera and head

I measured the [recruit](../recruit/README.md) first. The M4 camera looks down from approximately 40° above the ground. A drawing alone cannot give an exact angle. I used the original head pixels to keep the size and tilt.

The table gives the first and last rows of the helmet at column 43. Row 0 is the top row. The lowest sole touches row 74 in both views.

| View | Original recruit | Old armour | New armour | New helmet depth |
| --- | --- | --- | --- | --- |
| South | 21–44 | 22–39 | 21–44 | 24 px |
| Southwest | 23–47 | 22–40 | 23–47 | 25 px |

The diagonal snout points left and down. The near ear covers part of the shoulder pad. The far ear shows only at the left edge of the helmet.

## M4 sources and steps

1. Enlarge the [diagonal recruit](../recruit/diagonal.png) to 10× without smoothing.
2. Use this image as input 1.
3. Use the [M4 pair](../recruit/source/reference.png) as input 2.
4. Use the [old vest](source/vest.png) as input 3.
5. Make the new pair with the first prompt below.
6. Use the new pair as the only input for the bare bodies.

| Prompt | Original sheet | Output ID |
| --- | --- | --- |
| [New pair](source/olive.txt) | [olive.png](source/olive.png) | `exec-2059a55e-36b2-45ac-a026-e5d485a544fd` |
| [Bare bodies](source/olive-bare.txt) | [olive-bare.png](source/olive-bare.png) | `exec-f7dd138d-0b8e-4b55-9769-cd9111a812ca` |

I used the built-in OpenAI image tool. The tool gives no seed or model version. The extra cost was $0. The art and export took approximately 12 min.

I sampled the vest and sleeves from the bare pair. I used the first sheet to place the hands and the handheld item. I corrected the shoulder pads, pouches, belt and boots by hand. I used the [shared palette](../palette.png) and the original recruit layers for the head. The loose helmet also comes from the recruit.

## Walk and checks

Both walks use 8 frames in 1200 ms. Each boot stays down for 210 ms at the start of its step. The head moves 3 px to each side. The belt follows the shoulders. The [offsets](walk/offsets.json) keep the original times and positions of the 2 upper layers.

Run these commands from the `attack-infantry` folder.

```powershell
python -B check.py
python -B check_walk.py
python -B armoured_recruit/check_head.py
```

The [head check](check_head.py) compares each frame with the recruit after the helmet offset. It checks 767 pixels in the south view and 759 pixels in the southwest view. All 16 frames have 0 different head pixels. The check also compares both helmet layers and the loose helmet.

See the [layer procedure](../STRUCTURE.md#walk-cycles) and the [old drawings and walks](source/old/README.md).
