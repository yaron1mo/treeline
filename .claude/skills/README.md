# Vendored agent skills (art prompts)

Added by Claude (CTO), 2026-11-30, on Yaroslav's request. Only the Markdown files and the licences are copied (no scripts, no assets).
Astra reads these skills to write the PixelLab plan of an art spec. The operator sends Astra's field values to PixelLab unchanged.

| Folder | Source | Commit | Licence | Use |
| --- | --- | --- | --- | --- |
| `pixellab-pip/` | github.com/Shilo/pixellab-pip (`skills/pixellab-pip`) | 6b6858dc (2026-11-29) | MIT | PixelLab tools, parameters, prompt preparation, asset integrity, poses (`references/weapon-firearms.md`), 8 directions |
| `image-megaprompt/` | github.com/rishabhrkabra/image-megaprompt | 6e2c3cf4 (2026-10-13) | MIT | General image-prompt structure (style freeze, negatives) |
| `image-generation/` | github.com/ahmedraza28/image-generation-skill | 721c3faf (2026-04-27) | MIT | General text-to-image prompting patterns |

Project rules (sizes, angles, palette, A-clean) stay in `docs/design/visual/pixellab-prompting.md` and `docs/design/visual/standard.md`. They override the skills.
