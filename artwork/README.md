# Artwork

`logo.png` is the square CyberAus badge and the single source for branding.

| Check | Current result |
| --- | --- |
| PNG signature | Valid |
| Dimensions | 1254 × 1254, square |
| Colour type | RGBA. The file carries an alpha channel, so palette work must exclude transparent pixels. |

## Palette workflow for feature 003

1. When the file changes, validate format and dimensions, then exclude
   transparency and exterior white space and group the remaining colours.
2. Derive brand colours, surfaces, text and interaction states at development
   time. Browser start-up must not depend on image analysis.
3. Compare the result with the initial palette in the
   [design](../design/OpenWAF-design.md) and the full mapping in the
   [implementation plan](../design/OpenWAF-implementation-plan.md).
4. Review the rendered portal and guides, then commit the approved theme as
   `OpenWafTheme.cs` under `src/CyberAus.OpenWAF.Web/`.

The final palette is not yet verified against this file. Do not replace the logo
or invent a substitute.
