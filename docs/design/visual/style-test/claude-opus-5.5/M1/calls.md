# Generation log (M1, Claude Opus 5.5)

All calls are PixelLab calls on the subscription (no money). Uploaded inputs are the files named in "Input". Job ids are PixelLab job ids (short form: first 8 characters).

| # | Tool | Input | Seed | Gen | Job id | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | edit_image_pro_flash (text: "add fine detail only") | src/anchor-diagonal-feet74 | 1101 | 5 | d5704f74 | not used |
| 2 | same | src/anchor-straight-snap32 | 1102 | 5 | 4f18326e | **used** → look A straight |
| 3 | edit_image_pro_flash (text: "richer detail, stronger shading") | src/anchor-diagonal-feet74 | 1201 | 5 | d3b637e6 | **used** → look A diagonal |
| 4 | same | src/anchor-straight-snap32 | 1202 | 5 | 203b5e84 | not used (muddy) |
| 5 | inpaint_image_pro_flash, helmet mask, "bare top of a zombie pig head..." | look/diagonal-ready | 2101 | 5 | 7b60e0da | not used (still camo) |
| 6 | same + "small angry white eyes" | look/straight-ready | 2102 | 5 | 21fd3fc2 | not used (green skin, does not match the diagonal) |
| 7 | inpaint_image_pro_flash, helmet mask, "bald pig head seen from above..." | look/diagonal-ready | 2201 | 5 | 53883f50 | **used** → diagonal base without helmet |
| 8 | same | look/straight-ready | 2202 | 5 | c0851a12 | **used** → straight base without helmet |
| 9 | edit_image_pro_flash 48×48, "complete into one whole standalone helmet" | src/helmet-diag-48 | 3101 | 5 | f8636b4a | **used** → look/helmet-loose-upright |
| 10 | edit_image_pro_flash 48×48, "same helmet upside down, inner lining, straps" | src/helmet-diag-48 | 3102 | 5 | d7671407 | **used** → look/helmet-loose-inside |
| 11 | inpaint_image_pro_flash, rifle mask, "no rifle, empty hands" | look/diagonal-body-nohelmet | 4101 | 5 | eec18418 | **used** → diagonal base without rifle |
| 12 | inpaint_image_pro_flash, helmet mask, "top of the head blown open..." | look/diagonal-body-nohelmet-norifle | 5101 | 5 | 8f962ada | not used |
| 13 | same, "destroyed upper head, skull half missing" | same | 5102 | 5 | 01c113fe | **used** → impact body (death frames 1–2) |
| 14 | edit_image_pro_flash 48×48, "complete into standalone rifle" | src/rifle-diag-48 | 6101 | 0 | e553dffa | refused (content filter) |
| 15 | animate_image_pixminimax, 16 frames, "killed by a shot to the head... falls backward" | look/diagonal-headshot-5102 | 7101 | 1 | 125cb0b7 | **used**: frames 2–11 → body fall |
| 16 | same, "jerks backward, collapses backward and to the side" | same | 7102 | 1 | 4279125f | not used (the head grows back) |
| 17 | edit_image_pro_flash 48×48, rifle "clean single item" | src/rifle-diag-48 | 6102 | 0 | 6c40ab44 | refused (content filter) |
| 18 | create_image_pro_flash 64×64, debris sheet, 16-colour palette | — | 8101 | 5 | c0233ccd | **used** → bone / goo / skin chunks |
| 19 | edit_image (Pro), 9 frames in one call, "top half of the head broken open..." | src/fall-clean f02–f11 | 9101 | 10 | 780d016d | **used** → fall frames with the broken head |
| 20 | inpaint_image_pro_flash 48×48, hand pixels on the loose rifle | src/rifle-diag-48 | 6201 | 0 | 4161e088 | refused (content filter); fixed by script (nearest metal colour) |
| 21 | inpaint_image_pro_flash, rifle mask, "no rifle, empty hands" | look/straight-body-nohelmet | 4102 | 5 | edfee60a | **used** → straight base without rifle |
| 22 | edit_image_pro_flash, look B: "half-alive, filthy, white eyes" | look/diagonal-ready | 1301 | 5 | 1f6e7623 | **used** → look B diagonal |
| 23 | same | look/straight-ready | 1302 | 5 | b30bc5fc | **used** → look B straight |

**Total: 97 PixelLab generations** (the limit is 100). The PixelLab content filter refused 3 calls (no charge). No Meshy or fal calls: **$0**.

Note: the PixelLab account is shared. During the run its balance fell by more than 97 because other agents ran jobs at the same time.

Full prompts: the "Tool" column gives a short form. The full text of each prompt is in `prompts.md`.
