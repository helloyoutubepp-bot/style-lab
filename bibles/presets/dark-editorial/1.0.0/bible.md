# Dark Editorial

## Identity
- **Philosophy:** A restrained investigative atmosphere: deep charcoal fields, warm serif typography, and selective archival texture create tension while preserving factual clarity.
- **Mood words:** mysterious, serious, cinematic
- **Audience:** Viewers of investigative and crime documentaries who value atmosphere with careful evidence presentation.
- **Status:** draft
- **Version:** 1.0.0

## Color system
- **Palette source:** estimated design choices; not measured from a reference.
- **Roles:** bg #17191C; surface #292C31; text #F7F4EC; primary #E2C27A; accent #F06A5F; shadow #090A0C; highlight #F1D7A1.
- **Usage ratios:** bg 60%, surface 15%, text 15%, primary 5%, accent 5%.
- **Supporting swatches:** #6F7782, #A8A29A, #8E3A3A.
- **Contrast:** estimated text/background contrast is at least 4.5:1 for the defined text pairings; re-check rendered typography and overlays before production.
- **Forbidden pairs:** accent or highlight as small text on surface; low-opacity text on background; any role pairing that fails the contrast check.
- **Role rule:** remap semantic roles to the active channel tokens; never copy a fixed color if the pinned Bible assigns that role differently.

## Typography
- **Heading:** Playfair Display; expressive but controlled display hierarchy.
- **Body:** Source Serif 4; readable, consistent body and utility text.
- **Accent:** Inter; labels, numbers, and annotations.
- **Fallbacks:** Arial, Georgia, sans-serif, serif as appropriate.
- **Licensing:** selected families are intended as open-license Google Fonts families; verify upstream SIL Open Font License terms when bundling or redistributing font files.
- **Scale:** display 64 px; H1 48 px; H2 36 px; body 24 px; caption 16 px. Adjust for 1080p and safe-area needs.
- **Spacing:** body line height 1.35; headings 1.05–1.15; avoid tight tracking on long-form text.

## Composition
- **Grid:** Editorial column grid with deep margins, layered document planes, and deliberate asymmetry.
- **Title card:** headline occupies upper-left or central grid zone; secondary context remains clearly subordinate.
- **Lower third:** name/role or key fact in a stable lower safe zone; avoid covering faces or evidence details.
- **Scene frame:** one focal artifact, supporting annotations, and clear negative-space gutters.
- **Thumbnail:** one dominant idea, concise readable title, strong figure/object separation, and no unsupported claim.
- **16:9 safe area:** keep critical text and focal evidence inside an 8% inset; allow 10% bottom reserve for platform overlays.
- **9:16 safe area:** keep key text inside a 10% horizontal inset and central 70% vertical region; stack side rails below the focal artifact.

## Shot and light language
Low-key directional light, controlled falloff, subtle practical highlights, and visible separation between foreground and background.
Use shot size, angle, and depth to clarify the story; do not imply an unknown camera or archival source.

## Motion and transitions
Slow purposeful reveals, restrained camera drift, soft parallax, and deliberate pauses around evidence.
Maintain readable holds for all factual labels and captions.

## Spectrum scores
Density 5; color count 3; contrast 8; ornament 3; type variety 4; motion energy 4.

## Beat mapping
- **hook:** A restrained question emerges from darkness with a single warm highlight.
- **dialogue:** Serif quote treatment with clear speaker attribution.
- **action:** Silhouette or directional diagram with readable labels.
- **emotional:** Hold on a quiet composition with minimal motion.
- **reveal:** Document emerges in a controlled pool of light with source label.
- **title_card:** Elegant serif title on charcoal with sparse annotation.
- **end_card:** Low-motion closing frame with clear source and next-step hierarchy.

## Do
- Use serif display typography for editorial emphasis and sans-serif for utility.
- Keep text contrast high against charcoal surfaces.
- Use warm highlights to guide attention, not to imply proof.
- Let darkness frame rather than hide evidence.

## Don't
- Do not sacrifice legibility for atmosphere.
- Do not turn reenactment or inference into apparent archival fact.
- Do not overuse red as a danger signal.
