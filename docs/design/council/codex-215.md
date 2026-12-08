# Council #215: Windows runner consultation

2026-12-08. Codex, technical art consultation. This is a proposal, not production approval.

## Evidence

- The integration branch HEAD was `4b08b8315fa264fdd3554d854c1b094666d6eb23` when checked with `git ls-remote`.
- PR #220, commit `b0e07d473ea2b80e877336b7a705d7d25f9520c6`, reports a scripted model and two stills. It is not merged.
- PR #220 reports 45 min, including setup and 4 model attempts. It reports 1 s for rendering and post-processing, not the full production time.
- PR #220 reports a 60-degree camera above the ground. It reports a mismatch with the approved sprite. Its 35-45-degree estimate is not a measurement.
- This session found Python 3.11.9, Pillow 9.5.0, `uv`, Python 3.13 and Unity 6000.3.28f1. Default Python cannot import `bpy`.
- PR #220 reports that it used a separate Python 3.13 environment with `bpy`. This session did not reproduce that environment or render.
- The current branch has existing atlas and stack scripts. It does not have `tools/art/check_sprites.py`. That check needs implementation before use.

## Method and limits

Use the existing Stage 1 source as the test. Pin the Python and `bpy` versions in an isolated environment. Record the setup commands and licence details. Use scripted geometry, rendering and palette checks. Use no model calls for batch processing.

The 3D source can keep part shapes consistent between angles. It does not guarantee that the approved sprite matches every view. A rigid horizontal stack can turn as a unit. Infantry needs a separate stack for each pose or a method to move part stacks. Both options need measurement.

The Stage 1 report identifies work on the camera, helmet, face, hands, rifle, camouflage and internal edges. A person must review each change at native size. The amount of cleanup is not yet measured. Extra directions and poses also need review and storage; they are not free.

Use the current 2D sprite as the control and fallback. Keep PixelLab for concepts, terrain, decals, effects or local cleanup when approved. Do not depend on it for matching unit angles. Do not buy tools or add an external model without licence and owner review.

## Smallest next test

1. Review the existing Stage 1 comparison in PR #220 at 1x and phone size.
2. Record the camera definition and compare the silhouette, gear, pivot and palette with the approved recruit.
3. Record the time and manual edits for one repeatable correction. Do not present an estimate as a measurement.
4. Ask Yaroslav for the Stage 1 decision before any later stage. A camera change needs his decision when it changes the approved target.

Stop after 2 equivalent failures with unchanged conditions. Change the method or request a decision. Stop for a licence problem or a paid tool. Do not claim phone performance from the editor. Stage 4 needs a real device measurement, with editor values marked as proxies.

The rig, animation, sprite stacks, battle integration and phone performance remain unverified. PR #220 reports stills only. It does not prove production quality or adoption readiness.
